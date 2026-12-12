"""A fonte de demonstração (P1): dados inventados, montados em volta da hora de agora para a tela
sempre parecer um dia de verdade. A página diz "demonstração" enquanto é esta a fonte.

Desde a D81 a demonstração também **age**, só na memória dela: um interruptor clicado troca, e um
lembrete concluído some até o painel reiniciar. Desde a D83 ela tem dois pedidos de aprovação
inventados, que se aprovam ou recusam do mesmo jeito. Nada sai deste processo.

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
    Pedido,
)

PASSO_DA_VOZ_S = 8.0
# Como o Hoje do Tasker (T1c, D90): o título, a seção e o resto da linha dele.
_LEMBRETES = {
    "demo-1": ("Pagar o condomínio", "atrasado", "ontem 9h · Rotina"),
    "demo-2": ("Comprar pilhas", "hoje", "hoje 18h · Rotina"),
    "demo-4": ("Trocar o filtro da água", "hoje_sem_hora", "hoje · Rotina"),
    "demo-3": ("Levar o casaco à costureira", "proximos_7_dias", "seg 14/12 10h · Rotina"),
    "demo-5": ("Ler o manual da Scarlett", "este_mes", "dia 28 · Rotina"),
}
_NOMES = {
    "light.natal": "Luzes de Natal",
    "light.sala": "Luz da sala",
    "light.estudio": "Luz do estúdio",
    "switch.aquecedor": "Tomada do aquecedor",
}


class Demo:
    def __init__(
        self,
        relogio: Callable[[], datetime],
        segundos: Callable[[], float] = time.monotonic,
    ):
        self._relogio = relogio
        self._segundos = segundos
        self._casa: dict[str, bool | None] = {
            "light.natal": True,
            "light.sala": False,
            "light.estudio": True,
            "switch.aquecedor": None,
        }
        self._concluidos: set[str] = set()
        self._decididos: set[str] = set()

    # --- as ações (o protocolo `acoes.Acoes`), só na memória -------------------------------------

    def acionar(self, ident: str, ligar: bool) -> None:
        from lifeos.painel.acoes import FORA_DA_LISTA, AcaoRecusada

        if self._casa.get(ident) is None:
            raise AcaoRecusada(FORA_DA_LISTA)
        self._casa[ident] = ligar is True

    def concluir(self, ident: str) -> None:
        from lifeos.painel.acoes import LEMBRETE_ESTRANHO, AcaoRecusada

        if ident not in _LEMBRETES:
            raise AcaoRecusada(LEMBRETE_ESTRANHO)
        self._concluidos.add(ident)

    def aprovar(self, ident: str) -> None:
        self._decidir(ident)

    def recusar(self, ident: str) -> None:
        self._decidir(ident)

    def _decidir(self, ident: str) -> None:
        from lifeos.painel.acoes import PEDIDO_FECHADO, AcaoRecusada

        if ident not in {p.id for p in self.pedidos()}:
            raise AcaoRecusada(PEDIDO_FECHADO)
        self._decididos.add(ident)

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
        return [
            Lembrete(titulo, secao, quando, id=ident)
            for ident, (titulo, secao, quando) in _LEMBRETES.items()
            if ident not in self._concluidos
        ]

    def casa(self) -> list[Dispositivo]:
        return [
            Dispositivo(_NOMES[ident], ligado, id=ident) for ident, ligado in self._casa.items()
        ]

    def aparelho(self) -> Aparelho:
        return Aparelho("Estúdio", ponte=True, detalhe="Wi-Fi ok")

    def pedidos(self) -> list[Pedido]:
        from lifeos.painel.fonte import PEDIDO_APAGAR, PEDIDO_REAGENDAR

        agora = self._relogio()
        amanha = agora + timedelta(days=1)
        dia = f"{amanha.day}/{amanha.month}"
        todos = [
            Pedido(
                "901",
                PEDIDO_REAGENDAR,
                "Dentista",
                f"{dia} às 10:00",
                f"{dia} às 15:00",
                agora + timedelta(minutes=42),
            ),
            Pedido(
                "902",
                PEDIDO_APAGAR,
                "Reunião do condomínio",
                f"{dia} às 19:30",
                "",
                agora + timedelta(minutes=55),
            ),
        ]
        return [p for p in todos if p.id not in self._decididos]

    def voz(self) -> str:
        passo = int(self._segundos() // PASSO_DA_VOZ_S)
        return ESTADOS_DA_VOZ[passo % len(ESTADOS_DA_VOZ)]
