"""O que a palavra de ativação traz à ponte (V3, D89): o bipe de "ouvi" e o log das ativações.

Quando o "Hey Viking" acorda a placa, ela avisa a ponte (`POST /acordou`) e já começa a gravar. A ponte
confere o interruptor do HA e toca o **bipe** (um tom curto gerado aqui, no mesmo PCM de 24 kHz da fala),
e cada ativação vira uma linha do **log das ativações**: a hora, a probabilidade que a placa mandou, as
horas que ela passou ouvindo, o desfecho e os milissegundos. **Nunca o áudio nem o texto**: as chaves e
os valores são de uma lista fechada, conferida antes de gravar. É o denominador das ativações falsas
(H2m3): quantas vezes acordou, em quantas horas, e quantas viraram fala.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import json
import math
import os
import struct
import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TAXA = 24_000  # o PCM da fala (`som.BYTES_POR_S`, `som_windows.TAXA`)
BIPE_S = 0.15
BIPE_HZ = 880
BIPE_VOLUME = 0.3
BIPE_RAMPA_S = 0.01  # sem a rampa, o começo e o fim estalam

MAX_AVISO = 256  # o corpo do `/acordou`: dois números
MAX_PROB = 1000  # a probabilidade em milésimos, como o limiar da placa (`escuta.h`)
MAX_OUVINDO_S = 10**8

DESFECHOS = ("ouvindo", "desligado", "ocupado", "erro")
ESTADOS_DA_FALA = ("ok", "aguardando", "vazio", "erro", "desligado", "nada", "falhou")
_ETAPA = "abcdefghijklmnopqrstuvwxyz_"


def bipe() -> bytes:
    """O bipe de "ouvi": PCM de 16 bits, mono, 24 kHz, com rampa na entrada e na saída."""
    total = round(TAXA * BIPE_S)
    rampa = round(TAXA * BIPE_RAMPA_S)
    amostras = []
    for i in range(total):
        envelope = min(1.0, i / rampa, (total - 1 - i) / rampa)
        valor = BIPE_VOLUME * envelope * math.sin(2 * math.pi * BIPE_HZ * i / TAXA)
        amostras.append(round(valor * 32767))
    return struct.pack(f"<{total}h", *amostras)


@dataclass(frozen=True)
class Aviso:
    """O que a placa manda no `/acordou`; o que não é um número dentro da régua vira `None`."""

    prob: int | None = None
    ouvindo_s: int | None = None


def _inteiro(valor: Any, teto: int) -> int | None:
    if isinstance(valor, bool) or not isinstance(valor, int):
        return None
    return valor if 0 <= valor <= teto else None


def ler_aviso(corpo: bytes) -> Aviso:
    """O corpo do `/acordou` (JSON com `prob` e `ouvindo_s`). Um corpo vazio, grande, quebrado ou com
    outra coisa vira um aviso sem números: a ativação ainda conta."""
    if not corpo or len(corpo) > MAX_AVISO:
        return Aviso()
    try:
        dados = json.loads(corpo)
    except (ValueError, UnicodeDecodeError):
        return Aviso()
    if not isinstance(dados, dict):
        return Aviso()
    return Aviso(
        _inteiro(dados.get("prob"), MAX_PROB), _inteiro(dados.get("ouvindo_s"), MAX_OUVINDO_S)
    )


def _agora() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


class Ativacoes:
    """O log das ativações: uma linha JSON por evento, num arquivo 600. Só aceita a lista fechada."""

    def __init__(self, caminho: Path, agora: Callable[[], str] = _agora):
        self.caminho = caminho
        self._agora = agora
        self._trava = threading.Lock()

    @classmethod
    def padrao(cls) -> Ativacoes:
        base = Path(os.getenv("XDG_STATE_HOME", "~/.local/state")).expanduser()
        return cls(base / "viking-casa" / "ativacoes.jsonl")

    def acordou(self, aviso: Aviso, desfecho: str, ms: int | None) -> None:
        if desfecho not in DESFECHOS:
            raise ValueError("desfecho fora da lista")
        self._gravar(
            {
                "tipo": "acordou",
                "desfecho": desfecho,
                "prob": aviso.prob,
                "ouvindo_s": aviso.ouvindo_s,
                "ms": ms,
            }
        )

    def falou(self, estado: str, tempos: dict[str, int]) -> None:
        """A fala que a palavra abriu: o estado e os milissegundos de cada etapa."""
        if estado not in ESTADOS_DA_FALA:
            raise ValueError("estado fora da lista")
        etapas = {}
        for nome, ms in tempos.items():
            if not nome or set(nome) - set(_ETAPA) or not isinstance(ms, int):
                raise ValueError("etapa fora da régua")
            etapas[nome] = ms
        self._gravar({"tipo": "fala", "estado": estado, "tempos": etapas})

    def _gravar(self, linha: dict[str, Any]) -> None:
        texto = json.dumps({"hora": self._agora(), **linha}, ensure_ascii=True) + "\n"
        with self._trava:
            self.caminho.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            descritor = os.open(self.caminho, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            try:
                os.fchmod(descritor, 0o600)
                os.write(descritor, texto.encode("ascii"))
            finally:
                os.close(descritor)
