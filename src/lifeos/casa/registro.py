"""O registro das quase-ativações (H2r, D72, D93): os clipes do que quase acordou a placa, e as horas
ouvindo.

Cada vez que a média do modelo passa do `T_registro` (0,5), a placa manda à ponte um clipe de 3 s (2 s
antes do cruzamento e 1 s depois) com o pico, se ativou e o desfecho (`POST /quase`). A ponte guarda o
clipe em `~/viking-wakeword/quase/AAAA-MM-DD/` (o dia do dono) e escreve uma linha no `quase.jsonl`
(a hora, o pico, se ativou, o desfecho; **nunca texto**: as chaves e os valores são de uma lista
fechada). É o negativo de verdade que o v2 do modelo precisa (D91), e fica até o dono apagar
(`viking casa --apagar-registro`).

A placa manda também, a cada 60 s, quanto tempo ouviu desde o boot (`POST /ouvindo`); a ponte soma o
que andou por boot num arquivo de estado, e as horas somam entre boots (num reinício da placa, perde-se
no máximo o último minuto).

**O mesmo interruptor "Viking voz"** (D93 (5)): desligado, ou com o HA fora, nenhum clipe, nenhuma
linha, e as horas não contam (o acumulado da placa anda, e a ponte só move a marca: erra para o lado
pessimista). No máximo `TETO_POR_DIA` clipes por dia do dono; o resto vai ao log sem o áudio.

Nada daqui toma a vez da ponte (`_uma_por_vez`): um clipe nunca atrasa nem recusa uma fala.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import tempfile
import threading
import wave
import zipfile
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta, tzinfo
from pathlib import Path
from typing import Any, Protocol

TAXA = 16_000  # o I2S da placa (`TAXA` do `main.cpp`)
MIN_CLIPE_S = 0.5  # logo depois do boot o anel ainda não tem os 2 s de antes
MAX_CLIPE_S = (
    3.5  # o clipe é de 3 s (94 blocos de 32 ms); a folga é do cabeçalho e do arredondamento
)
CABECALHO_WAV = 44
MAX_CLIPE = int(MAX_CLIPE_S * TAXA) * 2 + CABECALHO_WAV  # o teto do corpo do `/quase`, em bytes
MAX_OUVINDO = 256  # o corpo do `/ouvindo`: dois números
TETO_POR_DIA = 200  # D93 (4)
BOOTS_GUARDADOS = 10  # um boot que some daqui e volta contaria de novo desde o zero

MAX_PICO = 1000  # em milésimos, como o limiar da placa (`escuta.h`)
MAX_IDADE_MS = 24 * 3600 * 1000  # um clipe preso na fila da placa mais de um dia é recusado
MAX_BOOT = 2**32 - 1  # o `esp_random()`
MAX_PERDIDOS = 10**6
MAX_OUVINDO_S = 10**8  # o mesmo teto do `palavra.MAX_OUVINDO_S`

# O desfecho do clipe: `nenhum` quando não ativou; quando ativou, o que a palavra virou (o aviso da
# ponte ou o fim da gravação, `atenderPalavra` no `main.cpp`).
DESFECHOS = (
    "nenhum",
    "silencio",
    "ninguem",
    "teto",
    "desligado",
    "ocupado",
    "erro",
    "i2s",
    "ignorada",
)
GUARDADO, SEM_CLIPE, DESLIGADO = "guardado", "sem_clipe", "desligado"
CONTADO = "contado"
LOG = "quase.jsonl"
_NUMERO = re.compile(r"[0-9]{1,10}")  # só ASCII: o `str.isdigit` aceita "²" e outros


class ClipeInvalido(ValueError):
    """O pedido da placa fora da régua (o WAV, um número, o desfecho): nada se escreve."""


class EstadoInvalido(Exception):
    """O arquivo das horas ouvindo não é o que a ponte escreveu: erra alto, nunca recomeça do zero."""


class _HA(Protocol):
    def ligado(self) -> Any: ...


@dataclass(frozen=True)
class Quase:
    """O que a placa manda com o clipe (a query do `/quase`)."""

    pico: int
    ativou: bool
    desfecho: str
    idade_ms: int
    boot: int
    perdidos: int


def _numero(params: Mapping[str, str], nome: str, teto: int) -> int:
    texto = params.get(nome, "")
    if not _NUMERO.fullmatch(texto):
        raise ClipeInvalido(f"{nome} fora da régua")
    valor = int(texto)
    if valor > teto:
        raise ClipeInvalido(f"{nome} fora da régua")
    return valor


def ler_quase(params: Mapping[str, str]) -> Quase:
    """A query do `/quase`, conferida: só os seis nomes, cada um na régua; `ClipeInvalido` senão."""
    nomes = {"pico", "ativou", "desfecho", "idade_ms", "boot", "perdidos"}
    if set(params.keys()) != nomes:
        raise ClipeInvalido("parâmetros fora da lista")
    ativou = _numero(params, "ativou", 1)
    desfecho = params.get("desfecho", "")
    if desfecho not in DESFECHOS or (desfecho == "nenhum") == bool(ativou):
        raise ClipeInvalido("desfecho fora da lista")
    return Quase(
        pico=_numero(params, "pico", MAX_PICO),
        ativou=bool(ativou),
        desfecho=desfecho,
        idade_ms=_numero(params, "idade_ms", MAX_IDADE_MS),
        boot=_numero(params, "boot", MAX_BOOT),
        perdidos=_numero(params, "perdidos", MAX_PERDIDOS),
    )


def ler_ouvindo(corpo: bytes) -> tuple[int, int]:
    """O corpo do `/ouvindo` (`{"boot": id, "s": segundos}`); `ClipeInvalido` em qualquer outra coisa."""
    if not corpo or len(corpo) > MAX_OUVINDO:
        raise ClipeInvalido("corpo fora da régua")
    try:
        dados = json.loads(corpo)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ClipeInvalido("corpo não é JSON") from exc
    if not isinstance(dados, dict) or set(dados) != {"boot", "s"}:
        raise ClipeInvalido("corpo fora da lista")
    boot, s = dados["boot"], dados["s"]
    for valor, teto in ((boot, MAX_BOOT), (s, MAX_OUVINDO_S)):
        if isinstance(valor, bool) or not isinstance(valor, int) or not 0 <= valor <= teto:
            raise ClipeInvalido("número fora da régua")
    return boot, s


def conferir_wav(wav: bytes) -> float:
    """A duração de um WAV PCM de 16 kHz, mono e 16 bits, entre `MIN_CLIPE_S` e `MAX_CLIPE_S`, com
    o tamanho que o cabeçalho diz; `ClipeInvalido` em qualquer outra coisa."""
    if len(wav) > MAX_CLIPE:
        raise ClipeInvalido("o clipe passa do teto")
    try:
        with wave.open(io.BytesIO(wav), "rb") as arquivo:
            formato = (
                arquivo.getnchannels(),
                arquivo.getsampwidth(),
                arquivo.getframerate(),
                arquivo.getcomptype(),
            )
            quadros = arquivo.getnframes()
            lidos = arquivo.readframes(quadros)
    except (wave.Error, EOFError) as exc:
        raise ClipeInvalido("o corpo não é um WAV PCM") from exc
    if formato != (1, 2, TAXA, "NONE"):
        raise ClipeInvalido(f"o clipe tem de ser PCM de {TAXA} Hz, mono, 16 bits")
    if len(lidos) != quadros * 2 or len(wav) != CABECALHO_WAV + quadros * 2:
        raise ClipeInvalido("o WAV diz um tamanho e traz outro")
    segundos = quadros / TAXA
    if not MIN_CLIPE_S <= segundos <= MAX_CLIPE_S:
        raise ClipeInvalido("o clipe tem a duração errada")
    return segundos


def _escrever_novo(caminho: Path, dados: bytes) -> Path:
    """Cria o arquivo (600) sem sobrescrever: um nome que já existe ganha `_2`, `_3`…"""
    base, sufixo = caminho.stem, caminho.suffix
    for n in range(1, 100):
        alvo = caminho if n == 1 else caminho.with_name(f"{base}_{n}{sufixo}")
        try:
            descritor = os.open(alvo, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            continue
        try:
            os.fchmod(descritor, 0o600)
            os.write(descritor, dados)
        finally:
            os.close(descritor)
        return alvo
    raise OSError("nomes demais no mesmo segundo")


def _pasta(caminho: Path) -> None:
    caminho.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(caminho, 0o700)


@dataclass
class Dia:
    quase: int = 0
    ativou: int = 0
    clipes: int = 0
    sem_clipe: int = 0


@dataclass
class Resumo:
    total_s: int
    dias: dict[str, Dia] = field(default_factory=dict)
    clipes: int = 0
    bytes: int = 0
    perdidos: int = 0
    ativacoes: dict[str, int] = field(default_factory=dict)  # o `ativacoes.jsonl`, por dia do dono


def _agora() -> datetime:
    return datetime.now(UTC)


class Registro:
    """Os clipes e o log em `pasta` (a `quase/`), e as horas ouvindo em `estado` (um JSON)."""

    def __init__(
        self,
        pasta: Path,
        estado: Path,
        ha: _HA,
        fuso: tzinfo,
        agora: Callable[[], datetime] = _agora,
    ):
        self.pasta = pasta
        self.estado = estado
        self.ha = ha
        self.fuso = fuso
        self._agora = agora
        self._trava = threading.Lock()

    @classmethod
    def padrao(cls, ha: _HA) -> Registro:
        from lifeos.config import TIMEZONE

        return cls(pasta_padrao(), estado_padrao(), ha, TIMEZONE)

    def _ligado(self) -> bool:
        try:
            return bool(self.ha.ligado().ligado)
        except Exception:  # noqa: BLE001 - o HA que falha é o HA fora: fechado
            return False

    # --- os clipes ---------------------------------------------------------------------------

    def agora(self) -> datetime:
        """O relógio do registro: a rota o lê quando o pedido chega, antes de ler o corpo."""
        return self._agora()

    def quase(self, meta: Quase, wav: bytes, chegou: datetime | None = None) -> str:
        """Guarda o clipe e a linha: `guardado`, `sem_clipe` (o teto do dia: só a linha) ou
        `desligado` (nada escrito). `ClipeInvalido` antes de qualquer coisa se o WAV não serve.

        A hora do cruzamento é `chegou` (a chegada do pedido) menos o `idade_ms` que a placa mediu
        ao montá-lo: tomada depois de ler o corpo, ela atrasaria o tempo do envio (medido no C3 da
        H2r: 1 a 4 s)."""
        conferir_wav(wav)
        if not self._ligado():
            return DESLIGADO
        hora = (chegou or self._agora()) - timedelta(milliseconds=meta.idade_ms)
        dia = hora.astimezone(self.fuso).date().isoformat()
        with self._trava:
            pasta_do_dia = self.pasta / dia
            _pasta(self.pasta)
            _pasta(pasta_do_dia)
            if len(list(pasta_do_dia.glob("*.wav"))) >= TETO_POR_DIA:
                clipe, resultado = None, SEM_CLIPE
            else:
                nome = f"{hora:%H%M%S}Z_p{meta.pico:03d}_a{int(meta.ativou)}.wav"
                salvo = _escrever_novo(pasta_do_dia / nome, wav)
                clipe, resultado = f"{dia}/{salvo.name}", GUARDADO
            self._linha(
                {
                    "hora": hora.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
                    "dia": dia,
                    "pico": meta.pico,
                    "ativou": int(meta.ativou),
                    "desfecho": meta.desfecho,
                    "boot": meta.boot,
                    "perdidos": meta.perdidos,
                    "clipe": clipe,
                    "motivo": None if clipe else "teto",
                }
            )
        return resultado

    def _linha(self, linha: dict[str, Any]) -> None:
        texto = json.dumps(linha, ensure_ascii=True) + "\n"
        descritor = os.open(self.pasta / LOG, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.fchmod(descritor, 0o600)
            os.write(descritor, texto.encode("ascii"))
        finally:
            os.close(descritor)

    # --- as horas ouvindo --------------------------------------------------------------------

    def _ler_estado(self) -> dict[str, Any]:
        try:
            dados = json.loads(self.estado.read_text(encoding="ascii"))
        except FileNotFoundError:
            return {"total_s": 0, "boots": {}}
        except (ValueError, UnicodeDecodeError) as exc:
            raise EstadoInvalido(f"{self.estado} não é o JSON das horas") from exc
        boots = dados.get("boots") if isinstance(dados, dict) else None
        total = dados.get("total_s") if isinstance(dados, dict) else None
        if (
            not isinstance(total, int)
            or isinstance(total, bool)
            or total < 0
            or not isinstance(boots, dict)
            or not all(
                isinstance(v, int) and not isinstance(v, bool) and v >= 0 for v in boots.values()
            )
        ):
            raise EstadoInvalido(f"{self.estado} não é o JSON das horas")
        return {"total_s": total, "boots": boots}

    def _gravar_estado(self, dados: dict[str, Any]) -> None:
        _pasta(self.estado.parent)
        descritor, temporario = tempfile.mkstemp(dir=self.estado.parent, prefix=".ouvindo-")
        try:
            os.fchmod(descritor, 0o600)
            os.write(descritor, json.dumps(dados, ensure_ascii=True).encode("ascii"))
            os.fsync(descritor)
        finally:
            os.close(descritor)
        try:
            os.replace(temporario, self.estado)
        except OSError:
            os.unlink(temporario)
            raise

    def ouvindo(self, boot: int, s: int) -> str:
        """O acumulado da placa desde o boot. Ligado: soma o que andou (`contado`); desligado ou o
        HA fora: só move a marca do boot (`desligado`). Um `s` menor que a marca não soma nada.

        Limite declarado (a revisão da H2r): com a ponte fora do ar, o atraso entra de uma vez no
        primeiro envio da volta, conforme o interruptor **naquela hora**; se ele esteve desligado em
        parte da queda, essas horas contam (ou o contrário). Para a taxa de disparos falsos, o erro
        é pequeno e só existe quando a ponte cai."""
        ligado = self._ligado()
        with self._trava:
            dados = self._ler_estado()
            boots: dict[str, int] = dados["boots"]
            chave = str(boot)
            anterior = boots.pop(chave, 0)  # reinserido no fim: os mais novos ficam
            if ligado:
                dados["total_s"] += max(0, s - anterior)
            boots[chave] = max(anterior, s)
            while len(boots) > BOOTS_GUARDADOS:
                del boots[next(iter(boots))]
            self._gravar_estado(dados)
        return CONTADO if ligado else DESLIGADO

    # --- o dono ------------------------------------------------------------------------------

    def resumo(self, ativacoes: Path | None = None, dias: int = 7) -> Resumo:
        """As horas, e os últimos `dias` do dono: quase-ativações, ativações, clipes e os sem clipe."""
        resumo = Resumo(total_s=self._ler_estado()["total_s"])
        hoje = self._agora().astimezone(self.fuso).date()
        janela = [(hoje - timedelta(days=n)).isoformat() for n in range(dias - 1, -1, -1)]
        resumo.dias = {d: Dia() for d in janela}
        resumo.ativacoes = dict.fromkeys(janela, 0)
        for linha in self._linhas(self.pasta / LOG):
            resumo.perdidos += int(linha.get("perdidos") or 0)
            dia = resumo.dias.get(str(linha.get("dia")))
            if dia is None:
                continue
            dia.quase += 1
            dia.ativou += int(bool(linha.get("ativou")))
            if linha.get("clipe"):
                dia.clipes += 1
            else:
                dia.sem_clipe += 1
        for wav in self.pasta.glob("*/*.wav") if self.pasta.is_dir() else ():
            if wav.is_file() and not wav.is_symlink():
                resumo.clipes += 1
                resumo.bytes += wav.stat().st_size
        if ativacoes is not None:
            for linha in self._linhas(ativacoes):
                if linha.get("tipo") != "acordou":
                    continue
                dia_do_dono = self._dia_de(linha.get("hora"))
                if dia_do_dono in resumo.ativacoes:
                    resumo.ativacoes[dia_do_dono] += 1
        return resumo

    def _dia_de(self, hora: Any) -> str | None:
        try:
            instante = datetime.strptime(str(hora), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
        except ValueError:
            return None
        return instante.astimezone(self.fuso).date().isoformat()

    @staticmethod
    def _linhas(caminho: Path) -> list[dict[str, Any]]:
        try:
            texto = caminho.read_text(encoding="ascii")
        except FileNotFoundError:
            return []
        linhas = []
        for bruta in texto.splitlines():
            try:
                linha = json.loads(bruta)
            except ValueError:
                continue
            if isinstance(linha, dict):
                linhas.append(linha)
        return linhas

    def pacote(self, destino: Path) -> Path:
        """Um `.zip` com os clipes e o `quase.jsonl` (só arquivos de dentro da `quase/`, nenhum
        link), em `destino` (700), num arquivo 600 que não sobrescreve outro."""
        _pasta(destino)
        nome = f"quase-{self._agora():%Y%m%dT%H%M%SZ}.zip"
        caminho = destino / nome
        descritor = os.open(caminho, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descritor, "wb") as saida, zipfile.ZipFile(saida, "w") as zipado:
            for arquivo in sorted(self._arquivos_da_pasta()):
                zipado.write(arquivo, arquivo.relative_to(self.pasta).as_posix())
        return caminho

    def _arquivos_da_pasta(self) -> list[Path]:
        if not self.pasta.is_dir():
            return []
        dentro = self.pasta.resolve()
        achados = []
        for arquivo in [self.pasta / LOG, *self.pasta.glob("*/*.wav")]:
            if arquivo.is_symlink() or not arquivo.is_file():
                continue
            if not arquivo.resolve().is_relative_to(dentro):
                continue
            achados.append(arquivo)
        return achados

    def contar(self) -> tuple[int, int]:
        """Quantos clipes e quantos bytes a `quase/` tem (o que o `--apagar-registro` mostra)."""
        clipes = [a for a in self._arquivos_da_pasta() if a.suffix == ".wav"]
        return len(clipes), sum(a.stat().st_size for a in clipes)

    def apagar(self) -> None:
        """Apaga a `quase/` inteira (os clipes e o log). As horas ouvindo e o `ativacoes.jsonl`
        ficam: não têm voz e são o denominador. Recusa uma pasta que não se chama `quase`."""
        if self.pasta.name != "quase" or self.pasta.is_symlink():
            raise ValueError(f"recuso apagar {self.pasta}: não é a pasta quase/")
        with self._trava:
            if self.pasta.exists():
                shutil.rmtree(self.pasta)


def pasta_padrao() -> Path:
    """A `quase/` do dono (D93), ou a de `VIKING_QUASE_DIR` (expandida antes de qualquer junção)."""
    texto = os.getenv("VIKING_QUASE_DIR", "").strip()
    if texto:
        return Path(texto).expanduser().absolute()
    return Path("~/viking-wakeword/quase").expanduser()


def estado_padrao() -> Path:
    base = Path(os.getenv("XDG_STATE_HOME", "~/.local/state")).expanduser()
    return base / "viking-casa" / "ouvindo.json"
