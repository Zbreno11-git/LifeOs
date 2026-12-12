"""O Hoje do Tasker para o painel (T1c, D90): o texto do `hoje` lido em seções e itens.

O `hoje` do Tasker é texto para gente (o mesmo que o modelo lê): uma linha "Hoje é …", depois uma linha
de título por seção (ATRASADO, HOJE, HOJE, SEM HORA, PRÓXIMOS 7 DIAS, ESTE MÊS, ENTREGUE ESTA SEMANA) e os
itens dela, cada um `- título · quando · repetição · projeto · #tags [id]`. Lido do `mcp/server.py` do
Tasker e medido com um banco de teste em 2026-12-12; `tests/test_tasker_real.py` lê a saída de verdade.

Uma linha que não se reconhece é **erro alto** (`FormatoEstranho`): o painel mostra "o Tasker respondeu
num formato inesperado", nunca uma lista com um item a menos. O que foi entregue na semana não entra:
já está feito.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

from lifeos.tasker.sessao import TaskerFora

log = logging.getLogger("viking.tasker")

SECOES = {
    "ATRASADO": "atrasado",
    "HOJE": "hoje",
    "HOJE, SEM HORA": "hoje_sem_hora",
    "PRÓXIMOS 7 DIAS": "proximos_7_dias",
    "ESTE MÊS": "este_mes",
}
ENTREGUE = "ENTREGUE ESTA SEMANA"
NADA = "Nada com data para hoje nem para os próximos 7 dias."
_CABECALHO = re.compile(r"Hoje é [a-zçáéíóúâêôãõ-]+, \d{1,2}/\d{1,2}/\d{4}\.")
_ITEM = re.compile(
    r"- (?P<corpo>.+) \[(?P<id>[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\]"
)


class FormatoEstranho(ValueError):
    """O texto do `hoje` não é o que este leitor conhece: o Tasker mudou."""


@dataclass(frozen=True)
class Item:
    titulo: str
    secao: str  # um dos valores de SECOES
    quando: str  # o resto da linha, como o Tasker escreveu ("hoje 23h · Rotina")
    id: str


def ler(texto: str) -> list[Item]:
    """Os itens abertos do Hoje, na ordem do Tasker. `FormatoEstranho` se uma linha não se reconhece."""
    # Só o \n: o `splitlines` quebra também em U+2028, U+0085 e \x0c, e um título de cartão com um
    # deles derrubaria a seção inteira do painel (a revisão do C4).
    linhas = [linha.removesuffix("\r") for linha in texto.split("\n") if linha.strip()]
    if not linhas or not _CABECALHO.fullmatch(linhas[0]):
        raise FormatoEstranho("o cabeçalho")
    itens: list[Item] = []
    secao: str | None = None
    entregue = False
    for numero, linha in enumerate(linhas[1:], start=2):
        if linha in SECOES:
            secao, entregue = SECOES[linha], False
            continue
        if linha == ENTREGUE:
            secao, entregue = None, True
            continue
        if linha == NADA and numero == 2 and len(linhas) == 2:
            return []
        achado = _ITEM.fullmatch(linha)
        if achado is None or (secao is None and not entregue):
            raise FormatoEstranho(f"a linha {numero}")  # o número, nunca o texto (é do dono)
        if entregue:
            continue
        titulo, _, quando = achado["corpo"].partition(" · ")
        itens.append(Item(titulo, secao or "", quando, achado["id"]))
    return itens


def do_tasker(sessao: Any) -> list[Item]:
    """Pede o `hoje` à sessão e o lê. Caiu no meio, tenta mais uma vez (ler não muda nada).
    `TaskerFora` se não veio; `FormatoEstranho` se veio diferente."""
    try:
        resposta = sessao.chamar("hoje", {})
    except TaskerFora as exc:
        if not exc.incerta:
            raise
        resposta = sessao.chamar("hoje", {})
    if resposta.erro:
        log.error("tasker: o hoje voltou com erro")
        raise TaskerFora("o Tasker recusou o hoje")
    return ler(resposta.texto)
