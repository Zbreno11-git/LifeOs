"""A fonte de demonstração (P1): dados inventados, montados em volta da hora de agora para a tela
sempre parecer um dia de verdade. A página diz "demonstração" enquanto é esta a fonte.

A voz passa pelos 6 estados, um a cada `PASSO_DA_VOZ_S`, para o dono ver a esfera inteira.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from datetime import date, datetime, timedelta

from lifeos.painel.fonte import (
    ESTADOS_DA_VOZ,
    Aparelho,
    Compromisso,
    Dispositivo,
    Lembrete,
)

PASSO_DA_VOZ_S = 8.0


class Demo:
    def __init__(
        self,
        relogio: Callable[[], datetime],
        segundos: Callable[[], float] = time.monotonic,
    ):
        self._relogio = relogio
        self._segundos = segundos

    def agenda(self, dia: date) -> list[Compromisso]:
        agora = self._relogio()
        fuso = agora.tzinfo
        meia_noite = datetime(dia.year, dia.month, dia.day, tzinfo=fuso)
        hora = agora.replace(minute=0, second=0, microsecond=0)
        return [
            Compromisso("Aniversário da Ana", meia_noite, dia_inteiro=True),
            Compromisso("Treino", hora - timedelta(hours=3), hora - timedelta(hours=2)),
            Compromisso(
                "Dentista",
                hora + timedelta(hours=2, minutes=30),
                hora + timedelta(hours=3, minutes=30),
            ),
            Compromisso("Ligar para a oficina", hora + timedelta(hours=4)),
        ]

    def lembretes(self) -> list[Lembrete]:
        agora = self._relogio()
        hora = agora.replace(minute=0, second=0, microsecond=0)
        return [
            Lembrete("Pagar o condomínio", hora - timedelta(hours=1)),
            Lembrete("Comprar pilhas", hora + timedelta(hours=5)),
            Lembrete("Levar o casaco à costureira", hora + timedelta(days=2)),
            Lembrete("Trocar o filtro da água", None),
            Lembrete("Ler o manual da Scarlett", None),
        ]

    def casa(self) -> list[Dispositivo]:
        return [
            Dispositivo("Luzes de Natal", True),
            Dispositivo("Luz da sala", False),
            Dispositivo("Luz do estúdio", True),
            Dispositivo("Tomada do aquecedor", None),
        ]

    def aparelho(self) -> Aparelho:
        return Aparelho("Estúdio", ponte=True, detalhe="Wi-Fi ok")

    def voz(self) -> str:
        passo = int(self._segundos() // PASSO_DA_VOZ_S)
        return ESTADOS_DA_VOZ[passo % len(ESTADOS_DA_VOZ)]
