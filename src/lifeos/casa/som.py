"""O alto-falante da ponte de casa (D70; no PC desde a W2, D78).

O áudio do motor chega em pedaços (PCM 24 kHz, mono, 16 bits) e vai direto ao tocador, sem passar
por disco. O tocador sai de uma **lista fechada** (`COMANDOS`), escolhido pelo nome no `casa.json`:
o `aplay` (ALSA, o do laptop) ou o `paplay` (o PulseAudio; no WSL do PC, o do WSLg, que entrega o
som ao Windows). Nunca um comando livre da configuração. Um áudio por vez; um teto de tempo mata o
tocador se ele travar (uma placa de som ocupada, um pedaço que nunca chega).

**Antes de tocar, a saída é conferida** (`conferir_saida`). Medido em 2026-12-03: sem alto-falante,
o PulseAudio cria uma saída vazia (`auto_null`), o tocador toca nela e sai com 0, e a ponte diria
"ok" sem ninguém ouvir. Como a janela da aprovação pela voz abre depois do fim do tocador, uma
saída vazia, uma saída diferente da configurada ou um `pactl` que não responde é `ErroDoSom`.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import subprocess
import threading
from collections.abc import Callable, Iterable, Sequence

COMANDOS: dict[str, tuple[str, ...]] = {
    "aplay": ("aplay", "-q", "-t", "raw", "-f", "S16_LE", "-r", "24000", "-c", "1", "-"),
    "paplay": ("paplay", "--raw", "--format=s16le", "--rate=24000", "--channels=1"),
}
COMANDO = COMANDOS["aplay"]
MAX_S = 180  # a fala mais longa (12 frases) com folga
SAIDA_VAZIA = "auto_null"  # a saída que o PulseAudio inventa quando não há nenhuma de verdade
PERGUNTA = ("pactl", "get-default-sink")
PERGUNTA_MAX_S = 5


class ErroDoSom(RuntimeError):
    """O som não tocou até o fim num alto-falante de verdade (o tocador morreu, travou e o teto o
    matou, saiu com erro, ou a saída não é a esperada)."""


def comando(nome: str) -> tuple[str, ...]:
    """O comando do tocador pelo nome. Só os da lista: a configuração nunca escolhe o que roda."""
    if nome not in COMANDOS:
        raise ErroDoSom(f"tocador fora da lista ({', '.join(sorted(COMANDOS))})")
    return COMANDOS[nome]


def saida_padrao() -> str:
    """O nome da saída de som padrão, perguntado ao PulseAudio. Sem resposta é `ErroDoSom`."""
    try:
        resposta = subprocess.run(  # o comando é fixo, sem shell
            PERGUNTA, capture_output=True, text=True, check=False, timeout=PERGUNTA_MAX_S
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ErroDoSom("o pactl não respondeu: não sei se há alto-falante") from exc
    if resposta.returncode != 0:
        raise ErroDoSom(f"o pactl saiu com {resposta.returncode}: não sei se há alto-falante")
    return resposta.stdout.strip()


def conferir_saida(esperada: str = "", perguntar: Callable[[], str] | None = None) -> str:
    """A saída padrão é de verdade? Vazia (`auto_null`), sem nome ou diferente da `esperada` (quando
    a configuração diz qual é) → `ErroDoSom`. Devolve o nome que achou."""
    achada = (perguntar or saida_padrao)()
    if not achada or achada == SAIDA_VAZIA:
        raise ErroDoSom("não há alto-falante: a saída de som está vazia")
    if esperada and achada != esperada:
        raise ErroDoSom("a saída de som não é a configurada")
    return achada


class Tocador:
    def __init__(
        self,
        comando: Sequence[str] = COMANDO,
        max_s: float = MAX_S,
        conferir: Callable[[], object] | None = None,
    ):
        self.comando = list(comando)
        self.max_s = max_s
        self.conferir = conferir
        self._um_por_vez = threading.Lock()

    def tocar(self, pedacos: Iterable[bytes]) -> int:
        """Toca até o fim e devolve quantos bytes foram ao alto-falante. O tocador que não chega
        ao fim (morreu, o teto o matou, saiu com erro) é `ErroDoSom`, e a saída que não é a de
        verdade também, **antes** de tocar: quem chama precisa saber que o dono não ouviu tudo. Um
        erro do lado de quem manda os pedaços para o áudio e sobe."""
        with self._um_por_vez:
            if self.conferir is not None:
                self.conferir()
            processo = subprocess.Popen(  # o comando é fixo, sem shell
                self.comando, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL
            )
            relogio = threading.Timer(self.max_s, processo.kill)
            relogio.start()
            enviados = 0
            try:
                assert processo.stdin is not None
                for pedaco in pedacos:
                    processo.stdin.write(pedaco)
                    enviados += len(pedaco)
                processo.stdin.close()
                processo.wait()
            except BrokenPipeError as exc:
                raise ErroDoSom("o tocador parou antes do fim (o teto, ou a placa de som)") from exc
            finally:
                relogio.cancel()
                if processo.poll() is None:
                    processo.kill()
                    processo.wait()
            if processo.returncode != 0:
                raise ErroDoSom(f"o tocador saiu com {processo.returncode}")
            return enviados


def da_configuracao(nome: str, saida: str) -> Tocador:
    """O tocador da ponte: o comando da lista e a conferência da saída **sempre** ligada."""
    return Tocador(comando(nome), conferir=lambda: conferir_saida(saida))
