"""O que a tela mostra, a partir do que as fontes responderam (D77). Puro, menos o `ler`.

`ler` pergunta à fonte, uma seção por vez: uma seção que falha vira `Fora` com o motivo, e as outras
seguem. `resumir` monta o `Painel` (a hora, a esfera, os 4 resumos e, desde a D83, a faixa dos pedidos de
aprovação) para um instante; não lê relógio,
rede nem disco, e é o que os testes cobrem por tabela.

As regras de texto seguem `docs/painel/marca.md`: português curto; uma seção sem dado ou fora do ar
aparece **alto** (`alerta`), nunca como lista vazia; a esfera nunca recebe um estado que não conhece.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, datetime

from lifeos.painel.fonte import (
    ESTADOS_DA_VOZ,
    VOZ_DESLIGADA,
    VOZ_SEM_RESPOSTA,
    Aparelho,
    Compromisso,
    Dispositivo,
    Fonte,
    FonteFora,
    Lembrete,
    Pedido,
)

log = logging.getLogger("viking.painel")

PALAVRA = {
    "pronto": "Pronto",
    "ouvindo": "Ouvindo",
    "pensando": "Pensando",
    "falando": "Falando",
    "erro": "Erro",
    "desligado": "Desligado",
}
SEM_SINAL = "Sem sinal da voz"
_DIAS = ("segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo")
_MESES = (
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
)


@dataclass(frozen=True)
class Fora:
    motivo: str


@dataclass(frozen=True)
class Leitura:
    agenda: list[Compromisso] | Fora
    lembretes: list[Lembrete] | Fora
    casa: list[Dispositivo] | Fora
    aparelho: Aparelho | Fora
    voz: str | Fora
    pedidos: list[Pedido] | Fora = field(default_factory=list)


@dataclass(frozen=True)
class Item:
    texto: str
    apoio: str = ""
    ligado: bool | None = None  # só na casa: o interruptor
    alerta: bool = False
    id: str = ""  # com id, o item age (D81): o interruptor liga e desliga, o lembrete se conclui


@dataclass(frozen=True)
class Resumo:
    chave: str  # agenda, lembretes, casa, aparelho
    rotulo: str
    linha: str
    apoio: str
    alerta: bool = False
    itens: tuple[Item, ...] = ()
    vazio: str = ""  # o que o detalhe diz quando não há itens


@dataclass(frozen=True)
class Pedidos:
    """A faixa dos pedidos de aprovação (D83). Sem itens e sem `fora`, a tela não a mostra: nada a
    aprovar não ocupa lugar. A leitura que falhou aparece alta (`fora`), nunca como "nada"."""

    itens: tuple[Item, ...] = ()
    fora: str = ""


@dataclass(frozen=True)
class Painel:
    hora: str
    data: str
    voz: str  # um de ESTADOS_DA_VOZ
    palavra: str
    resumos: tuple[Resumo, ...]
    pedidos: Pedidos = Pedidos()


def _secao[T](nome: str, pergunta: Callable[[], T]) -> T | Fora:
    try:
        return pergunta()
    except FonteFora as exc:
        return Fora(str(exc) or f"{nome}: sem resposta")
    except Exception as exc:  # noqa: BLE001 - uma seção quebrada não derruba as outras; o log diz
        log.error("painel: a seção %s falhou: %s", nome, type(exc).__name__)
        return Fora("erro inesperado (ver o log do painel)")


def ler(fonte: Fonte, hoje: date) -> Leitura:
    return Leitura(
        agenda=_secao("agenda", lambda: fonte.agenda(hoje)),
        lembretes=_secao("lembretes", fonte.lembretes),
        casa=_secao("casa", fonte.casa),
        aparelho=_secao("aparelho", fonte.aparelho),
        voz=_secao("voz", fonte.voz),
        pedidos=_secao("pedidos", fonte.pedidos),
    )


def ler_voz(fonte: Fonte) -> str | Fora:
    """Só a voz: o que a página pergunta a cada segundo."""
    return _secao("voz", fonte.voz)


def esfera(voz: str | Fora) -> tuple[str, str]:
    """O estado da esfera e a palavra embaixo dela. Um estado desconhecido é "sem sinal", nunca um
    estado inventado."""
    if isinstance(voz, Fora) or voz not in ESTADOS_DA_VOZ:
        return "desligado", SEM_SINAL
    return voz, PALAVRA[voz]


def _plural(n: int, um: str, varios: str) -> str:
    return f"{n} {um if n == 1 else varios}"


def _hhmm(instante: datetime) -> str:
    return instante.strftime("%H:%M")


def _daqui(agora: datetime, instante: datetime) -> str:
    minutos = int((instante - agora).total_seconds() // 60)
    if minutos < 1:
        return "agora"
    if minutos < 60:
        return f"daqui a {minutos} min"
    horas, resto = divmod(minutos, 60)
    return f"daqui a {horas} h" if resto == 0 else f"daqui a {horas} h {resto:02d}"


def data(agora: datetime) -> str:
    return f"{_DIAS[agora.weekday()]}, {agora.day} de {_MESES[agora.month - 1]}"


def _fora(chave: str, rotulo: str, fora: Fora) -> Resumo:
    return Resumo(chave, rotulo, "Fora do ar", fora.motivo, alerta=True, vazio=fora.motivo)


def _agenda(agenda: list[Compromisso] | Fora, agora: datetime) -> Resumo:
    if isinstance(agenda, Fora):
        return _fora("agenda", "Agenda", agenda)
    fuso = agora.tzinfo
    todos = sorted(agenda, key=lambda c: (not c.dia_inteiro, c.inicio))
    itens = tuple(
        Item(c.titulo, "dia todo" if c.dia_inteiro else _hhmm(c.inicio.astimezone(fuso)))
        for c in todos
    )
    com_hora = [c for c in todos if not c.dia_inteiro]
    em_curso = [
        c
        for c in com_hora
        if c.inicio.astimezone(fuso) <= agora
        and c.fim is not None
        and c.fim.astimezone(fuso) > agora
    ]
    proximos = [c for c in com_hora if c.inicio.astimezone(fuso) > agora]
    if em_curso:
        c = em_curso[0]
        fim = c.fim.astimezone(fuso) if c.fim is not None else agora
        return Resumo("agenda", "Agora", c.titulo, f"até {_hhmm(fim)}", itens=itens)
    if proximos:
        c = proximos[0]
        inicio = c.inicio.astimezone(fuso)
        return Resumo(
            "agenda", "Próximo", f"{_hhmm(inicio)} {c.titulo}", _daqui(agora, inicio), itens=itens
        )
    dia_todo = [c for c in todos if c.dia_inteiro]
    if dia_todo:
        return Resumo("agenda", "Hoje", dia_todo[0].titulo, "dia todo", itens=itens)
    if not todos:
        return Resumo(
            "agenda", "Hoje", "Agenda livre", "nada marcado hoje", vazio="Nada na agenda hoje."
        )
    return Resumo(
        "agenda",
        "Hoje",
        "Nada mais hoje",
        _plural(len(todos), "evento hoje", "eventos hoje"),
        itens=itens,
    )


def _lembretes(lembretes: list[Lembrete] | Fora, agora: datetime) -> Resumo:
    if isinstance(lembretes, Fora):
        return _fora("lembretes", "Lembretes", lembretes)
    fuso = agora.tzinfo
    com_prazo = sorted(
        ((lem, lem.prazo.astimezone(fuso)) for lem in lembretes if lem.prazo is not None),
        key=lambda par: par[1],
    )
    tarefas = [lem for lem in lembretes if lem.prazo is None]
    atrasados = [p for _, p in com_prazo if p < agora]
    hoje = [p for _, p in com_prazo if p.date() == agora.date() and p >= agora]
    linha = f"{len(hoje)} hoje · {_plural(len(tarefas), 'tarefa', 'tarefas')}"
    if atrasados:
        apoio = _plural(len(atrasados), "atrasado", "atrasados")
    elif hoje:
        apoio = f"o próximo vence às {_hhmm(hoje[0])}"
    else:
        apoio = "nada vence hoje"
    itens: list[Item] = []
    for lem, prazo in com_prazo:
        if prazo < agora:
            itens.append(
                Item(lem.titulo, f"atrasado, era {_quando(prazo, agora)}", alerta=True, id=lem.id)
            )
        else:
            itens.append(Item(lem.titulo, _quando(prazo, agora), id=lem.id))
    itens.extend(Item(t.titulo, "tarefa", id=t.id) for t in tarefas)
    return Resumo(
        "lembretes",
        "Lembretes",
        linha,
        apoio,
        alerta=bool(atrasados),
        itens=tuple(itens),
        vazio="Nenhum lembrete aberto.",
    )


def _quando(instante: datetime, agora: datetime) -> str:
    if instante.date() == agora.date():
        return f"hoje às {_hhmm(instante)}"
    return f"{instante.day}/{instante.month} às {_hhmm(instante)}"


def _casa(casa: list[Dispositivo] | Fora) -> Resumo:
    if isinstance(casa, Fora):
        return _fora("casa", "Casa", casa)
    itens = tuple(
        Item(
            d.nome,
            "ligado" if d.ligado else ("desligado" if d.ligado is False else "sem resposta"),
            ligado=d.ligado,
            alerta=d.ligado is None,
            id=d.id,
        )
        for d in casa
    )
    if not casa:
        return Resumo(
            "casa",
            "Casa",
            "Sem aparelhos",
            "a lista da casa está vazia",
            alerta=True,
            vazio="Nenhum aparelho na lista.",
        )
    ligados = [d.nome for d in casa if d.ligado]
    mudos = [d for d in casa if d.ligado is None]
    linha = (
        "Tudo desligado"
        if not ligados
        else _plural(len(ligados), "aparelho ligado", "aparelhos ligados")
    )
    if mudos:
        apoio = _plural(len(mudos), "sem resposta", "sem resposta")
    elif ligados:
        apoio = ligados[0] if len(ligados) == 1 else f"{ligados[0]} e mais {len(ligados) - 1}"
    else:
        apoio = _plural(len(casa), "aparelho na lista", "aparelhos na lista")
    return Resumo("casa", "Casa", linha, apoio, alerta=bool(mudos), itens=itens)


def _aparelho(aparelho: Aparelho | Fora) -> Resumo:
    if isinstance(aparelho, Fora):
        return _fora("aparelho", "Aparelho", aparelho)
    itens = [
        Item("Ponte de casa", "respondeu")
        if aparelho.ponte
        else Item("Ponte de casa", "não respondeu", alerta=True)
    ]
    if aparelho.interruptor:
        itens.append(
            Item(
                "Interruptor da voz",
                aparelho.interruptor,
                alerta=aparelho.interruptor == VOZ_SEM_RESPOSTA,
            )
        )
    if not aparelho.ponte:
        return Resumo(
            "aparelho",
            "Aparelho",
            f"{aparelho.nome} sem resposta",
            "a ponte de casa não respondeu",
            alerta=True,
            itens=tuple(itens),
        )
    if aparelho.interruptor == VOZ_DESLIGADA:
        return Resumo(
            "aparelho",
            "Aparelho",
            "Voz desligada",
            "o interruptor da voz está desligado",
            itens=tuple(itens),
        )
    if aparelho.interruptor == VOZ_SEM_RESPOSTA:
        return Resumo(
            "aparelho",
            "Aparelho",
            f"{aparelho.nome} ligado",
            "sem resposta do interruptor da voz",
            alerta=True,
            itens=tuple(itens),
        )
    return Resumo(
        "aparelho",
        "Aparelho",
        f"{aparelho.nome} ligado",
        aparelho.detalhe or "a ponte respondeu",
        itens=tuple(itens),
    )


def _pedidos(pedidos: list[Pedido] | Fora, agora: datetime) -> Pedidos:
    """Cada pedido vira uma linha: o que muda e até quando vale. O id vai no `Item` para os botões;
    o código de aprovação nunca esteve no `Pedido`."""
    from lifeos.painel.fonte import PEDIDO_APAGAR

    if isinstance(pedidos, Fora):
        return Pedidos(fora=pedidos.motivo)
    itens = []
    for p in sorted(pedidos, key=lambda p: p.expira):
        if p.acao == PEDIDO_APAGAR:
            texto = f"Apagar o evento “{p.titulo}” ({p.quando})"
        else:
            texto = f"Mudar o evento “{p.titulo}” de {p.quando} para {p.para}"
        vale = _hhmm(p.expira.astimezone(agora.tzinfo))
        itens.append(Item(texto, f"pedido de outra app · vale até {vale}", id=p.id))
    return Pedidos(itens=tuple(itens))


def resumir(leitura: Leitura, agora: datetime) -> Painel:
    if agora.tzinfo is None:
        raise ValueError("o instante do painel precisa de fuso")
    voz, palavra = esfera(leitura.voz)
    return Painel(
        hora=_hhmm(agora),
        data=data(agora),
        voz=voz,
        palavra=palavra,
        resumos=(
            _agenda(leitura.agenda, agora),
            _lembretes(leitura.lembretes, agora),
            _casa(leitura.casa),
            _aparelho(leitura.aparelho),
        ),
        pedidos=_pedidos(leitura.pedidos, agora),
    )
