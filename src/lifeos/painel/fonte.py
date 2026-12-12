"""O que o painel lê, sem saber de onde vem (D77).

Uma `Fonte` responde seis perguntas: a agenda do dia, os lembretes abertos, os aparelhos da casa, o
aparelho do estúdio, o estado da voz e, desde a D83, os pedidos de aprovação que esperam o dono. Há duas: a de demonstração (`demo.py`, a P1) e a de verdade
(`real.py`, a P2: a agenda, o HA e a ponte; os lembretes, desde a T1c, do Tasker), atrás deste mesmo `Protocol`.

Uma fonte que não consegue responder levanta `FonteFora` com um motivo curto para o dono; o painel
mostra a seção como "fora do ar", alto, e nunca como uma lista vazia (`estado.ler`).

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

# Os estados da esfera, na ordem da marca (`docs/painel/marca.md`).
ESTADOS_DA_VOZ = ("pronto", "ouvindo", "pensando", "falando", "erro", "desligado")


class FonteFora(Exception):
    """A fonte não respondeu. O texto é o motivo, curto e sem dado sensível ("a agenda não
    respondeu"), e aparece na tela."""


@dataclass(frozen=True)
class Compromisso:
    titulo: str
    inicio: datetime  # com fuso
    fim: datetime | None = None
    dia_inteiro: bool = False


# As seções do Hoje do Tasker, na ordem dele (T1c, D90; `lifeos.tasker.hoje.SECOES`).
SECOES_DO_HOJE = ("atrasado", "hoje", "hoje_sem_hora", "proximos_7_dias", "este_mes")


@dataclass(frozen=True)
class Lembrete:
    """Um item do Hoje do Tasker (desde a T1c, D90; antes, um lembrete do motor com prazo)."""

    titulo: str
    secao: str  # uma de SECOES_DO_HOJE
    quando: str = ""  # como o Tasker escreveu ("hoje 23h · Rotina")
    id: str = ""  # o id do cartão, para o botão de concluir (D81); vazio: sem botão


@dataclass(frozen=True)
class Dispositivo:
    nome: str
    ligado: bool | None  # None: o HA não sabe (o aparelho está indisponível)
    id: str = ""  # o id do aparelho, para o interruptor agir (D81); vazio: só mostra


# O interruptor da voz no HA (`input_boolean.viking_voz`), como o painel o leu.
VOZ_LIGADA, VOZ_DESLIGADA, VOZ_SEM_RESPOSTA = "ligada", "desligada", "sem resposta"


@dataclass(frozen=True)
class Aparelho:
    nome: str
    ponte: bool  # a ponte de casa respondeu
    detalhe: str = ""  # uma linha de apoio ("Wi-Fi ok")
    # "" (a fonte não lê o interruptor), ou um dos três acima
    interruptor: str = ""


# As duas ações que um pedido do MCP pode pedir (`aprovacoes.CALENDARIO_*`, D36).
PEDIDO_APAGAR, PEDIDO_REAGENDAR = "calendario.apagar", "calendario.reagendar"


@dataclass(frozen=True)
class Pedido:
    """Um pedido de outra app esperando o dono aprovar ou recusar (D83). **Sem o código de
    aprovação:** ele nunca sai do processo do painel (`acoes.py` o lê na hora de executar)."""

    id: str  # o id da proposta (`confirmacao`), o que a página devolve no clique
    acao: str  # PEDIDO_APAGAR ou PEDIDO_REAGENDAR
    titulo: str  # o título do evento, como estava no pedido
    quando: str  # o horário de agora do evento, já escrito para a tela ("5/12 às 10:00")
    para: str  # só no reagendar: o horário novo, escrito igual; "" no apagar
    expira: datetime  # com fuso


class Fonte(Protocol):
    def agenda(self, dia: date) -> list[Compromisso]: ...

    def lembretes(self) -> list[Lembrete]: ...

    def casa(self) -> list[Dispositivo]: ...

    def aparelho(self) -> Aparelho: ...

    def voz(self) -> str: ...

    def pedidos(self) -> list[Pedido]: ...
