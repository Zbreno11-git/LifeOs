"""O que o painel lê, sem saber de onde vem (D77).

Uma `Fonte` responde cinco perguntas: a agenda do dia, os lembretes abertos, os aparelhos da casa, o
aparelho do estúdio e o estado da voz. Na P1 só existe a de demonstração (`demo.py`); a P2 liga os
dados de verdade (a nuvem, a agenda, o HA, a ponte) atrás deste mesmo `Protocol`.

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


@dataclass(frozen=True)
class Lembrete:
    titulo: str
    prazo: datetime | None  # com fuso; None é uma tarefa (D77: tarefa = lembrete sem prazo)


@dataclass(frozen=True)
class Dispositivo:
    nome: str
    ligado: bool | None  # None: o HA não sabe (o aparelho está indisponível)


@dataclass(frozen=True)
class Aparelho:
    nome: str
    ponte: bool  # a ponte de casa respondeu
    detalhe: str = ""  # uma linha de apoio ("Wi-Fi ok")


class Fonte(Protocol):
    def agenda(self, dia: date) -> list[Compromisso]: ...

    def lembretes(self) -> list[Lembrete]: ...

    def casa(self) -> list[Dispositivo]: ...

    def aparelho(self) -> Aparelho: ...

    def voz(self) -> str: ...
