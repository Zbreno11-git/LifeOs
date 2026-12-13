"""`viking casa`: preparar, conferir e servir a ponte de casa (D70), no laptop de casa.

- `--preparar` gera, **aqui**, o par da conta `viking-casa@` (a privada nunca sai deste laptop; o
  certificado `casa-publica.pem` é o que sobe, pelo `scripts/nuvem.py casa-chave` do VPS), a
  chave e o certificado do HTTPS da rede de casa, e o token do aparelho. Pergunta a conta, a URL do
  motor e o token do HA (o token, sem eco). Imprime só o que é público ou o que vai para o
  `segredos.h` do firmware, que fica fora do git;
- `--chave-id ID` grava o id da chave que o Google deu ao certificado (o `casa-chave` mostra);
- `--conferir` mede tudo sem gastar: a pasta fechada, o HA e o interruptor, o motor (`/voz/saude`)
  e o `aplay`;
- sem opção, serve: HTTPS na porta da configuração, para o aparelho.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import datetime as dt
import getpass
import ipaddress
import json
import logging
import os
import secrets
import shutil
import socket
import sys
from pathlib import Path
from typing import Any

from lifeos import config as vk_config
from lifeos.casa import config, palavra, som

log = logging.getLogger("viking.casa")
VALIDADE_DA_CONTA_DIAS = 365  # a rotação da chave da conta (o Google aceita sem limite aqui)
VALIDADE_DO_TLS_DIAS = 10 * 365  # o certificado fixado no aparelho: trocar = gravar o firmware
AVISAR_DIAS = 30  # o `--conferir` avisa antes de a chave da conta vencer (e a voz parar)


def _nome(cn: str):  # o tipo é do `cryptography`
    from cryptography import x509
    from cryptography.x509.oid import NameOID

    return x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, cn)])


def _certificado(chave, cn: str, dias: int, nomes=()):
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes

    agora = dt.datetime.now(dt.UTC)
    construtor = (
        x509.CertificateBuilder()
        .subject_name(_nome(cn))
        .issuer_name(_nome(cn))
        .public_key(chave.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(agora - dt.timedelta(minutes=5))
        .not_valid_after(agora + dt.timedelta(days=dias))
    )
    if nomes:
        alternativos: list[x509.GeneralName] = []
        for nome in nomes:
            try:
                alternativos.append(x509.IPAddress(ipaddress.ip_address(nome)))
            except ValueError:
                alternativos.append(x509.DNSName(nome))
        construtor = construtor.add_extension(x509.SubjectAlternativeName(alternativos), False)
    return construtor.sign(chave, hashes.SHA256())


def gerar(base: Path, *, nomes: list[str], conta: str, motor_url: str, ha_url: str,
          ha_token: str, interruptor: str, porta: int,
          tocador: str = config.TOCADOR_PADRAO, saida: str = "",
          saida_windows: str = "") -> str:  # fmt: skip
    """Cria a pasta e todos os arquivos (nunca sobrescreve) e devolve o token do aparelho."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec, rsa

    if (base / config.ARQUIVO).exists():
        raise FileExistsError(f"{base} já está preparada: apague a pasta para começar de novo")
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    base.chmod(0o700)
    sem_senha = serialization.NoEncryption()

    conta_chave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    config.gravar_fechado(
        base / config.PRIVADA,
        conta_chave.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, sem_senha
        ),
    )
    publica = _certificado(conta_chave, "viking-casa", VALIDADE_DA_CONTA_DIAS)
    config.gravar_fechado(base / config.PUBLICA, publica.public_bytes(serialization.Encoding.PEM))

    tls_chave = ec.generate_private_key(ec.SECP256R1())
    config.gravar_fechado(
        base / config.TLS_CHAVE,
        tls_chave.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, sem_senha
        ),
    )
    tls = _certificado(tls_chave, nomes[0], VALIDADE_DO_TLS_DIAS, nomes)
    config.gravar_fechado(
        base / config.TLS_CERTIFICADO, tls.public_bytes(serialization.Encoding.PEM)
    )

    token = secrets.token_urlsafe(32)
    dados = {
        "conta": conta,
        "chave_id": "",
        "motor_url": motor_url,
        "ha_url": ha_url,
        "ha_token": ha_token,
        "interruptor": interruptor,
        "aparelho_token": token,
        "porta": porta,
        "tocador": tocador,
        "saida": saida,
        "saida_windows": saida_windows,
    }
    config.gravar_fechado(base / config.ARQUIVO, json.dumps(dados, indent=2).encode())
    return token


def _limpo(texto: str) -> str:
    """Sem espaço e sem as aspas que vêm de uma linha copiada do `.env`."""
    return texto.strip().strip("\"'").strip()


def _perguntar(texto: str, padrao: str = "") -> str:
    resposta = _limpo(input(f"{texto}{f' [{padrao}]' if padrao else ''}: "))
    return resposta or padrao


TENTATIVAS = 3


def _perguntar_ate(texto: str, padrao: str, problema) -> str | None:
    """Pergunta de novo até a resposta passar (`problema` devolve "" quando passa)."""
    for _ in range(TENTATIVAS):
        resposta = _perguntar(texto, padrao)
        motivo = problema(resposta)
        if not motivo:
            return resposta
        print(f"❌ {motivo}; de novo")
    return None


def _problema_da_conta(conta: str) -> str:
    if not (conta.startswith("viking-casa@") and conta.endswith(".iam.gserviceaccount.com")):
        return "a conta é viking-casa@<projeto>.iam.gserviceaccount.com"
    return ""


def _problema_da_url(url: str) -> str:
    return "" if url.startswith("https://") else "a URL do motor começa com https://"


def _problema_do_token(ha_url: str, token: str, interruptor: str, http=None) -> str:
    """O token conferido no HA na hora: só o código da resposta, nunca o token."""
    if not token:
        return "o token chegou vazio (a colagem não entrou no campo sem eco?)"
    from lifeos.casa.ha import HA

    if http is None:
        import requests

        http = requests
    estado = HA(ha_url, token, interruptor, http).ligado()
    # Só passa o que prova que o HA leu o token: o estado lido (ligado ou desligado), ou o 404
    # do interruptor (o HA só responde 404 a quem já entrou). O 401 e o resto, não.
    if estado.ligado or "desligado" in estado.motivo or "não existe" in estado.motivo:
        print(f"✅ o HA aceitou o token ({estado.motivo or 'o interruptor está ligado'})")
        return ""
    if "HTTP 401" in estado.motivo:
        return "o HA recusou o token (HTTP 401)"
    return f"{estado.motivo} em {ha_url}"


def preparar(nomes_extra: list[str]) -> int:
    base = config.pasta()
    maquina = socket.gethostname()
    nomes = [f"{maquina}.local", maquina, *nomes_extra]
    print("Preparando a ponte de casa em", base)
    projeto = vk_config.NUVEM_PROJETO
    conta = _perguntar_ate(
        "O e-mail da conta da casa (viking-casa@<projeto>.iam.gserviceaccount.com)",
        f"viking-casa@{projeto}.iam.gserviceaccount.com" if projeto else "",
        _problema_da_conta,
    )
    if conta is None:
        return 1
    motor_url = _perguntar_ate(
        "A URL do motor (a VIKING_NUVEM_URL do .env)", vk_config.NUVEM_URL, _problema_da_url
    )
    if motor_url is None:
        return 1
    ha_padrao = config.HA_TUNEL_DO_PC if som.em_wsl() else config.HA_PADRAO
    ha_url = _perguntar("A URL do Home Assistant", ha_padrao)
    interruptor = _perguntar("O interruptor da voz no HA", config.INTERRUPTOR_PADRAO)
    ha_token = ""
    for _ in range(TENTATIVAS):
        ha_token = getpass.getpass("O token de longa duração do Home Assistant (não aparece): ")
        ha_token = _limpo(ha_token)
        motivo = _problema_do_token(ha_url, ha_token, interruptor)
        if not motivo:
            break
        print(f"❌ {motivo}; de novo")
    else:
        return 1
    tocador = _perguntar(
        f"O tocador ({' ou '.join(sorted(som.COMANDOS))})",
        "paplay" if shutil.which("paplay") else config.TOCADOR_PADRAO,
    )
    if tocador not in som.COMANDOS:
        print(f"❌ o tocador tem de ser um de: {', '.join(sorted(som.COMANDOS))}")
        return 1
    try:
        saida_de_agora = som.conferir_saida()
    except som.ErroDoSom as exc:
        print(f"⚠️ som: {exc}. Ligue o alto-falante antes de servir.")
        saida_de_agora = ""
    saida = _perguntar("A saída de som (a de agora; a ponte recusa outra)", saida_de_agora)
    saida_windows = ""
    if som.em_wsl():
        saida_windows = _perguntar(
            "A saída do Windows que você ouve (o nome, ou parte dele; a ponte recusa outra)",
            _saida_windows_de_agora(),
        )
        if not saida_windows:
            print("❌ no WSL o som sai pelo Windows: a saída do Windows não pode ficar vazia")
            return 1
    try:
        token = gerar(
            base,
            nomes=nomes,
            conta=conta,
            motor_url=motor_url,
            ha_url=ha_url,
            ha_token=ha_token,
            interruptor=interruptor,
            porta=config.PORTA_PADRAO,
            tocador=tocador,
            saida=saida,
            saida_windows=saida_windows,
        )
    except FileExistsError as exc:
        print(f"❌ {exc}")
        return 1
    tls = (base / config.TLS_CERTIFICADO).read_text()
    # O ESP32 nem sempre resolve um nome `.local` (o mDNS do firmware não está ligado): com um
    # `--nome` (o IP fixo do laptop, reservado no roteador), é ele que vai ao firmware.
    host = nomes_extra[0] if nomes_extra else nomes[0]
    aviso_do_host = (
        ""
        if nomes_extra
        else (
            "   (se o aparelho não achar o laptop por esse nome: --preparar de novo, numa pasta\n"
            "    nova, com --nome <o IP fixo do laptop>, e use o IP aqui)\n"
        )
    )
    print(
        f"\n✅ pronto. Próximos passos:\n"
        f"1. Copie para o Mac (ou o VPS) o certificado público da conta (só ele; a privada fica):\n"
        f"   {base / config.PUBLICA}\n"
        f"   e lá: python scripts/nuvem.py casa-chave casa-publica.pem --executar\n"
        f"2. Depois: viking casa --chave-id <o id que o casa-chave mostrar>\n"
        f"3. No src/segredos.h do firmware (fora do git), além da sua Wi-Fi:\n"
        f'   #define PONTE_HOST "{host}"\n'
        f"{aviso_do_host}"
        f"   #define PONTE_PORTA {config.PORTA_PADRAO}\n"
        f'   #define APARELHO_TOKEN "{token}"\n'
        f'   static const char PONTE_CERTIFICADO[] = R"PEM(\n{tls})PEM";\n'
    )
    return 0


def gravar_chave_id(chave_id: str) -> int:
    base = config.pasta()
    cfg = config.carregar(base)
    if not chave_id.isalnum() or len(chave_id) < 16:
        print("❌ o id da chave é o hexadecimal comprido que o casa-chave mostra")
        return 1
    arquivo = cfg.caminho(config.ARQUIVO)
    dados = json.loads(arquivo.read_text()) | {"chave_id": chave_id}
    novo = arquivo.with_suffix(".novo")
    novo.unlink(missing_ok=True)  # o de uma tentativa que caiu no meio
    config.gravar_fechado(novo, json.dumps(dados, indent=2).encode())
    novo.replace(arquivo)
    print("✅ o id da chave gravado")
    return 0


def dias_da_chave(certificado: Path, agora: dt.datetime | None = None) -> int:
    """Quantos dias faltam para o certificado da conta vencer (o Google recusa a chave depois)."""
    from cryptography import x509

    validade = x509.load_pem_x509_certificate(certificado.read_bytes()).not_valid_after_utc
    return (validade - (agora or dt.datetime.now(dt.UTC))).days


def _montar(cfg: config.Config):  # a ponte, com as dependências de verdade
    import requests

    from lifeos.casa import remoto
    from lifeos.casa.ha import HA
    from lifeos.casa.ponte import Ponte

    motor = remoto.Motor(cfg.motor_url, remoto.sessao(cfg.credencial(), cfg.motor_url))
    ha = HA(cfg.ha_url, cfg.ha_token, cfg.interruptor, requests.Session())
    tocador = som.da_configuracao(cfg.tocador, cfg.saida, cfg.saida_windows)
    if os.getenv("VIKING_CASA_CEREBRO", "pc") == "nuvem":  # o caminho de antes da V2
        return motor, ha, Ponte(motor, ha, tocador.tocar, ativacoes=palavra.Ativacoes.padrao())
    return motor, ha, _ponte_do_pc(cfg, ha, tocador.tocar)


def eventos_falados(eventos: Any, fuso: Any) -> list[dict[str, str]]:
    """Os eventos do dia como o cérebro os recebe: o título (limpo) e as horas no fuso do dono."""
    from datetime import datetime

    from lifeos.browser._redacao import limpar_controles

    def hora(texto: Any) -> str:
        if not isinstance(texto, str) or not texto:
            return ""
        if len(texto) == 10:
            return "dia todo"
        return datetime.fromisoformat(texto).astimezone(fuso).strftime("%H:%M")

    return [
        {
            "titulo": limpar_controles(str(e.titulo))[:200],
            "inicio": "dia todo" if e.dia_inteiro else hora(e.inicio),
            "fim": "" if e.dia_inteiro else hora(e.fim),
        }
        for e in eventos
    ]


def _tasker(registrar: Any) -> Any:
    """Os lembretes no Tasker do dono (T1, D90), direto deste PC. A sessão abre já, numa thread: a
    primeira fala não paga a subida (~1-2 s) nem as tentativas do interop. Sem o Tasker neste PC, as
    ferramentas dizem isso ao modelo, nunca caladas."""
    import atexit
    import threading

    from lifeos.tasker.ferramentas import Tasker
    from lifeos.tasker.sessao import Sessao, TaskerFora, python_do_tasker

    python = python_do_tasker()
    if python is None:
        log.warning("tasker: não achei o Tasker neste PC; os lembretes ficam fora")
        return Tasker(None, registrar)
    sessao = Sessao(python)

    def abrir() -> None:
        try:
            sessao.abrir()
        except TaskerFora as exc:  # a próxima chamada tenta de novo
            log.error("tasker: não abriu na partida: %s", exc)

    threading.Thread(target=abrir, name="tasker-abrir", daemon=True).start()
    atexit.register(sessao.fechar)
    return Tasker(sessao, registrar)


def _ponte_do_pc(cfg: config.Config, ha: Any, tocar: Any):
    """A V2 (D85, D88): o Whisper, o Haiku e o TTS em fluxo, todos daqui."""
    import anthropic
    from google import genai

    from lifeos import config as viking
    from lifeos import registro
    from lifeos.assistant.turno import VERSAO_DA_API
    from lifeos.calendar import service as agenda
    from lifeos.casa import aparelhos, som_windows
    from lifeos.casa.cerebro import Cerebro
    from lifeos.casa.fala import Fala
    from lifeos.casa.ouvir import Ouvido
    from lifeos.casa.ponte import PonteDoPC

    def registrar(operacao: str, parametros: dict[str, Any]) -> Any:
        registro.ORIGEM.set("voz")
        return registro.acao(operacao, parametros)

    casa = aparelhos.Casa(ha, aparelhos.carregar(cfg.base, cfg.interruptor), registrar)
    cerebro = Cerebro(
        anthropic.Anthropic(),
        casa,
        lambda dia: eventos_falados(
            agenda.por_data(dia.isoformat(), sem_login=True), viking.TIMEZONE
        ),
        tasker=_tasker(registrar),
    )
    gemini = genai.Client(
        api_key=viking.GEMINI_API_KEY,
        http_options=genai.types.HttpOptions(api_version=VERSAO_DA_API),
    )
    if som_windows.disponivel(som.em_wsl, shutil.which):
        # no WSL o som do WSLg quebra a fala (medido com o dono em 2026-12-12): sai pelo Windows
        tocador = som_windows.TocadorDoWindows()
        tocador.abrir()
        tocar = tocador.tocar
    return PonteDoPC(
        Ouvido(), cerebro, Fala(gemini), ha, tocar, ativacoes=palavra.Ativacoes.padrao()
    )


def conferir() -> int:
    """Mede sem gastar: nenhum áudio vai ao modelo."""
    try:
        cfg = config.carregar()
    except (config.ConfigInsegura, OSError, ValueError) as exc:
        print(f"❌ configuração: {exc}")
        return 1
    print("✅ a pasta e os arquivos fechados (700/600)")
    falhas = 0 if cfg.chave_id else 1
    print("✅ o id da chave gravado" if cfg.chave_id else "❌ falta `viking casa --chave-id ID`")
    dias = dias_da_chave(cfg.caminho(config.PUBLICA))
    if dias < 0:
        print("❌ a chave da conta venceu: gere outra (--preparar numa pasta nova) e suba")
        falhas += 1
    elif dias < AVISAR_DIAS:
        print(f"⚠️ a chave da conta vence em {dias} dias: gere outra e suba antes")
    else:
        print(f"✅ a chave da conta vale por mais {dias} dias")
    motor, ha, _ponte = _montar(cfg)
    interruptor = ha.ligado()
    print(
        "✅ o interruptor da voz está ligado"
        if interruptor.ligado
        else f"⬜ interruptor: {interruptor.motivo}"
    )
    try:
        saude = motor.saude()
        print(f"✅ o motor aceita a casa (commit {saude.get('commit', '?')})")
    except Exception as exc:  # noqa: BLE001 - o que deu errado, sem segredo
        print(f"❌ motor: {exc}")
        falhas += 1
    falhas += conferir_som(cfg.tocador, cfg.saida, cfg.saida_windows)
    return 1 if falhas else 0


def _saida_windows_de_agora() -> str:
    """O nome da saída padrão do Windows agora, lido pela vigia (vazio se ela não leu)."""
    vigia = som.VigiaDoWindows("?")
    try:
        vigia.abrir()
    except som.ErroDoSom:
        pass  # "?" nunca casa: a 1ª leitura vira erro, mas ela já foi lida
    finally:
        vigia.parar()
    return vigia.ultima().saida if vigia.ultima() else ""


def conferir_som(tocador: str, saida: str, saida_windows: str = "") -> int:
    """O tocador existe e a saída de som é de verdade (a mesma conferência de antes de cada fala;
    no WSL, também a do Windows, pela vigia). Devolve quantas falhas. Não toca nada: quem prova que
    o dono ouve é o dono."""
    falhas = 0
    programa = som.comando(tocador)[0]
    if shutil.which(programa) is None:
        print(f"❌ falta o {programa} (alsa-utils para o aplay, pulseaudio-utils para o paplay)")
        falhas += 1
    try:
        som.conferir_saida(saida)
    except som.ErroDoSom as exc:
        print(f"❌ som: {exc}")
        return falhas + 1
    print("✅ a saída de som é a configurada" if saida else "✅ há uma saída de som de verdade")
    if not saida_windows:
        if som.em_wsl():
            print(
                "❌ no WSL o som sai pelo Windows: falta a saida_windows (viking casa --preparar)"
            )
            return falhas + 1
        return falhas
    vigia = som.VigiaDoWindows(saida_windows)
    try:
        vigia.abrir()
    except som.ErroDoSom as exc:
        print(f"❌ som do Windows: {exc}")
        return falhas + 1
    finally:
        vigia.parar()
    print("✅ a saída do Windows é a configurada, sem mudo e com volume")
    return falhas


class _SemInterruptor:
    """O `--registro` e o `--apagar-registro` não guardam clipe: o interruptor fica fechado."""

    def ligado(self) -> Any:
        from lifeos.casa.ha import Interruptor

        return Interruptor(False, "fora da ponte")


def _mb(n: int) -> str:
    return f"{n / 1_000_000:.1f} MB".replace(".", ",")


def _horas(segundos: int) -> str:
    return f"{segundos // 3600} h {segundos % 3600 // 60:02d} min"


def mostrar_registro(pacote: bool = False, reg: Any = None) -> int:
    """`viking casa --registro` (H2r, D93): as horas ouvindo, os últimos 7 dias do dono e os clipes;
    com `--pacote`, um `.zip` para o dono levar ao Colab. Só lê (e o pacote só cria o `.zip`)."""
    from lifeos.casa import palavra, registro

    reg = reg or registro.Registro.padrao(_SemInterruptor())
    try:
        resumo = reg.resumo(palavra.Ativacoes.padrao().caminho)
    except registro.EstadoInvalido as exc:
        print(f"❌ as horas ouvindo: {exc}", file=sys.stderr)
        return 1
    print(f'Horas ouvindo (com o "Viking voz" ligado): {_horas(resumo.total_s)}')
    print(f"Clipes guardados: {resumo.clipes} ({_mb(resumo.bytes)}) em {reg.pasta}")
    print(f"Perdidos na fila da placa: {resumo.perdidos}")
    print()
    # "cruzamentos" conta toda passagem do limiar do registro, as ativações inclusive
    print("dia          cruzamentos  ativou  clipes  sem clipe  ativações (log)")
    for dia, conta in resumo.dias.items():
        print(
            f"{dia}  {conta.quase:>11}  {conta.ativou:>6}  {conta.clipes:>6}  "
            f"{conta.sem_clipe:>9}  {resumo.ativacoes.get(dia, 0):>15}"
        )
    if pacote:
        if not resumo.clipes:
            print("\nNenhum clipe ainda: nada a empacotar.")
            return 0
        caminho = reg.pacote(reg.pasta.parent / "pacotes")
        print(f"\n📦 {caminho} ({_mb(caminho.stat().st_size)}): suba ao Drive para o Colab.")
    return 0


def apagar_registro(
    reg: Any = None,
    interativo: Any = None,
    perguntar: Any = input,
) -> int:
    """`viking casa --apagar-registro` (D93 (3)): só num terminal, com `apagar` digitado. Apaga a
    `quase/` inteira (os clipes e o log); as horas ouvindo e o `ativacoes.jsonl` ficam. O agente
    nunca roda isto sem o dono pedir."""
    from lifeos.casa import registro

    interativo = interativo or (lambda: sys.stdin.isatty() and sys.stdout.isatty())
    if not interativo():
        print("❌ só num terminal interativo: quem apaga é o dono", file=sys.stderr)
        return 1
    reg = reg or registro.Registro.padrao(_SemInterruptor())
    if not reg.pasta.exists():
        print("Nada a apagar: a pasta dos clipes não existe.")
        return 0
    clipes, tamanho = reg.contar()
    print(f"Vai apagar {reg.pasta}: {clipes} clipes ({_mb(tamanho)}) e o quase.jsonl.")
    print("As horas ouvindo e o log das ativações ficam. Não tem volta.")
    if perguntar('Digite "apagar" para confirmar: ').strip() != "apagar":
        print("Nada apagado.")
        return 1
    reg.apagar()
    print("✅ apagado.")
    return 0


def servir() -> int:
    import logging

    import uvicorn

    from lifeos.casa import registro, servidor

    try:
        cfg = config.carregar()
    except (config.ConfigInsegura, OSError, ValueError) as exc:
        print(f"❌ configuração: {exc}", file=sys.stderr)
        return 1
    if not cfg.chave_id:
        print("❌ falta `viking casa --chave-id ID` (depois do casa-chave no VPS)", file=sys.stderr)
        return 1
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    _motor, ha, ponte = _montar(cfg)
    uvicorn.run(
        servidor.app(ponte, cfg.aparelho_token, registro.Registro.padrao(ha)),
        host="0.0.0.0",  # a rede de casa; nada é encaminhado para fora
        port=cfg.porta,
        ssl_keyfile=str(cfg.caminho(config.TLS_CHAVE)),
        ssl_certfile=str(cfg.caminho(config.TLS_CERTIFICADO)),
        access_log=False,
        log_level="warning",
    )
    return 0
