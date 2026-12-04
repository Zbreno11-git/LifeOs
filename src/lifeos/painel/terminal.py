"""O `viking painel --preparar` e o `--conferir` (D77, P2): o terminal do dono.

`preparar` pergunta o endereço do Home Assistant, o token (sem eco, nunca no argv), mostra as luzes
e tomadas que o HA tem para o dono marcar as que entram, e grava `painel.json` (pasta 700, arquivo
600). É o **único** lugar que lê a lista inteira do HA, e só mostra aqui, no terminal. Se o HA não
responde, nada é gravado.

`conferir` pergunta a cada fonte uma vez e diz "ok" ou o motivo, só com contagens: nenhum título,
nome, endereço ou token sai.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import date
from pathlib import Path
from typing import Any

from lifeos.painel import config
from lifeos.painel.config import Entidade
from lifeos.painel.fonte import Fonte, FonteFora
from lifeos.painel.ha import HA, HAFora

HA_PELO_SSH = "http://127.0.0.1:8124"
SEM_PONTE = "-"  # a resposta que tira o endereço guardado da ponte (o Enter o mantém)
DICA_DO_SSH = (
    "O Home Assistant mora no laptop de casa. O caminho recomendado é um encaminhamento SSH, para\n"
    "o token não viajar aberto pela Wi-Fi. Num outro terminal, deixe rodando:\n"
    "  ssh -N -L 127.0.0.1:8124:127.0.0.1:8123 home-server\n"
    f"e use aqui o endereço {HA_PELO_SSH}"
)


def _atual(base: Path) -> config.Config | None:
    try:
        return config.carregar(base)
    except config.ConfigInsegura:
        return None


def escolhidas(resposta: str, disponiveis: list[Entidade]) -> list[Entidade] | None:
    """Os números que o dono digitou ("1, 3,4"), na ordem dele e sem repetir. `None`: algo não é
    um número da lista."""
    marcadas: list[Entidade] = []
    for pedaco in resposta.replace(";", ",").replace(" ", ",").split(","):
        if not pedaco:
            continue
        if not pedaco.isdigit() or not 1 <= int(pedaco) <= len(disponiveis):
            return None
        entidade = disponiveis[int(pedaco) - 1]
        if entidade not in marcadas:
            marcadas.append(entidade)
    return marcadas


def preparar(
    *,
    perguntar: Callable[[str], str],
    segredo: Callable[[str], str],
    dizer: Callable[[str], None],
    http: Any,
    base: Path | None = None,
) -> int:
    base = base or config.pasta()
    atual = _atual(base)
    if (base / config.ARQUIVO).exists():
        if atual is None:
            dizer(f"O {base / config.ARQUIVO} existe mas foi recusado; vou refazê-lo do zero.")
        if perguntar("Já existe uma configuração. Refazer? [s/N] ").strip().lower() != "s":
            dizer("Nada mudou.")
            return 0

    dizer(DICA_DO_SSH)
    padrao = atual.ha_url if atual else HA_PELO_SSH
    ha_url = perguntar(f"Endereço do Home Assistant [{padrao}]: ").strip() or padrao
    dizer(
        "O token: no HA, o seu perfil > Segurança > Tokens de acesso de longa duração > Criar.\n"
        "Ele não aparece enquanto você cola."
        + (" Enter mantém o que já está guardado." if atual else "")
    )
    token = segredo("Token do Home Assistant: ").strip() or (atual.ha_token if atual else "")
    if not token:
        dizer("Sem token, nada foi gravado.")
        return 2

    try:
        molde = config.montar({"ha_url": ha_url, "ha_token": token}, base)
        # O interruptor da voz não é oferecido: quem o mostra é o resumo Aparelho.
        disponiveis = [
            e
            for e in HA(molde.ha_url, token, frozenset(), http).disponiveis()
            if e.id != (atual.interruptor if atual else molde.interruptor)
        ]
    except config.ConfigInsegura as exc:
        dizer(f"Nada foi gravado: {exc}")
        return 2
    except HAFora as exc:
        dizer(f"Nada foi gravado: {exc}.")
        return 1
    if not disponiveis:
        dizer("O Home Assistant respondeu, mas não tem luz nem tomada. Nada foi gravado.")
        return 1

    dizer("\nAs luzes e tomadas do seu Home Assistant:")
    for numero, entidade in enumerate(disponiveis, 1):
        dizer(f"  {numero:>2}. {entidade.nome}  ({entidade.id})")
    while True:
        resposta = perguntar(
            f"Quais entram no painel? Os números, separados por vírgula (até "
            f"{config.MAX_ENTIDADES}): "
        )
        marcadas = escolhidas(resposta, disponiveis)
        if marcadas and len(marcadas) <= config.MAX_ENTIDADES:
            break
        dizer("Não entendi: digite números da lista, por exemplo 1, 3, 4.")

    dizer(
        "\nA ponte de casa (a voz) não é o Home Assistant: é o `viking casa`, na porta 8765, por\n"
        "exemplo https://NOME-OU-IP:8765. "
        + (
            "Enter mantém o endereço guardado; um - (hífen) tira a ponte."
            if atual and atual.ponte_url
            else "Enter deixa sem (o resumo Aparelho dirá que falta)."
        )
    )
    ponte_padrao = atual.ponte_url if atual else ""
    ponte_url = perguntar(f"Endereço da ponte [{ponte_padrao}]: ").strip() or ponte_padrao
    if ponte_url == SEM_PONTE:
        ponte_url = ""
    certificado = ""
    if ponte_url.startswith("https://"):
        cert_padrao = atual.ponte_certificado if atual else ""
        dizer(
            "O certificado público da ponte (o `tls-certificado.pem` da pasta dela), copiado para "
            "este PC.\nEnter usa os certificados do sistema."
        )
        certificado = perguntar(f"Caminho do certificado [{cert_padrao}]: ").strip() or cert_padrao

    dados = {
        "ha_url": ha_url,
        "ha_token": token,
        "entidades": [{"id": e.id, "nome": e.nome} for e in marcadas],
        "interruptor": atual.interruptor if atual else config.INTERRUPTOR_PADRAO,
        "ponte_url": ponte_url,
        "ponte_certificado": certificado,
    }
    try:
        arquivo = config.gravar(dados, base)
    except config.ConfigInsegura as exc:
        dizer(f"Nada foi gravado: {exc}")
        return 2
    dizer(f"\nGravado em {arquivo} (só você lê). Agora: viking painel --conferir")
    return 0


def _aparelho(fonte: Fonte) -> str:
    aparelho = fonte.aparelho()
    if not aparelho.ponte:
        raise FonteFora("a ponte de casa não respondeu")
    return f"a ponte respondeu; o interruptor da voz: {aparelho.interruptor or 'não lido'}"


def conferir(fonte: Fonte, hoje: date, dizer: Callable[[str], None]) -> int:
    """Uma linha por fonte. Sai 1 se alguma não respondeu."""
    perguntas: list[tuple[str, Callable[[], str]]] = [
        ("agenda", lambda: f"{len(fonte.agenda(hoje))} hoje"),
        ("lembretes", lambda: f"{len(fonte.lembretes())} abertos"),
        ("casa", lambda: f"{len(fonte.casa())} na lista"),
        ("aparelho", lambda: _aparelho(fonte)),
        ("pedidos", lambda: f"{len(fonte.pedidos())} esperando aprovação"),
    ]
    falhas = 0
    for nome, pergunta in perguntas:
        try:
            dizer(f"{nome}: ok ({pergunta()})")
        except FonteFora as exc:
            falhas += 1
            dizer(f"{nome}: FORA ({exc})")
        except Exception as exc:  # noqa: BLE001 - o erro cru pode levar endereço: só a classe
            falhas += 1
            dizer(f"{nome}: FORA (erro inesperado: {type(exc).__name__})")
    return 1 if falhas else 0
