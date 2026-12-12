"""A fonte de verdade do painel (D77, P2): os dados do dono, **só lidos**.

- **A agenda:** `calendar.service.por_data(dia, sem_login=True)`, com o token da agenda deste PC. O
  painel nunca abre o login do Google (um pedido da página ficaria pendurado).
- **Os lembretes (desde a T1c, D90):** o Hoje do Tasker do dono, pelo `hoje` do perfil `viking`
  (`lifeos.tasker.hoje`), direto deste PC. Antes, o `GET /lembretes` do motor.
- **A casa:** o HA, só os aparelhos da lista fechada do `painel.json` (`ha.py`).
- **O aparelho:** a ponte de casa responde (`GET /saude` **sem token**: qualquer resposta HTTP, o 401
  inclusive, prova que ela está de pé; o painel não guarda o token do aparelho) e o interruptor da
  voz no HA.
- **Os pedidos (D83):** as propostas abertas do MCP (`confirmacao.abertas` de cada tipo que só se
  aprova fora do chat), no `viking.db` deste PC. O código da proposta **não sai daqui**: o `Pedido`
  leva o id, o título e os horários, e `acoes.py` relê o código na hora de executar.
- **A voz:** até a P3 não há estado de verdade. "pronto" com a ponte de pé e o interruptor ligado,
  "desligado" quando não, e nunca "ouvindo", "pensando" ou "falando" (`voz_de`).

Cada falha vira `FonteFora` com um **texto fixo** daqui: o endereço, o token e o erro cru nunca vão
à tela nem ao log. Nada aqui escreve: `tests/test_painel_real.py` lê o código de `painel/`.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import date, datetime, tzinfo
from typing import Any

from lifeos.painel import config as pasta_do_painel
from lifeos.painel.config import Config
from lifeos.painel.fonte import (
    VOZ_DESLIGADA,
    VOZ_LIGADA,
    VOZ_SEM_RESPOSTA,
    Aparelho,
    Compromisso,
    Dispositivo,
    FonteFora,
    Lembrete,
    Pedido,
)
from lifeos.painel.ha import HA, HAFora

log = logging.getLogger("viking.painel")

PRAZO_DA_PONTE_S = 3.0
NOME_DO_APARELHO = "Estúdio"

AGENDA_SEM_LOGIN = "falta o login da agenda neste PC"
AGENDA_FORA = "a agenda não respondeu"
AGENDA_ESTRANHA = "a agenda respondeu num formato inesperado"
TASKER_AUSENTE = "o Tasker não está neste computador"
TASKER_FORA = "o Tasker não respondeu"
TASKER_ESTRANHO = "o Tasker respondeu num formato inesperado"
FALTA_PREPARAR = "falta configurar: viking painel --preparar"
PASTA_RECUSADA = "a pasta do painel foi recusada: viking painel --conferir"
FALTA_A_PONTE = "falta o endereço da ponte: viking painel --preparar"
VOZ_SEM_SINAL = "sem resposta do interruptor da voz"
PEDIDOS_FORA = "os pedidos de aprovação não abriram"
PEDIDO_ESTRANHO = "um pedido de aprovação veio num formato inesperado"


def voz_de(aparelho: Aparelho) -> str:
    """O estado da esfera antes da P3, a partir do aparelho lido. Só "pronto" ou "desligado"."""
    if not aparelho.ponte or aparelho.interruptor == VOZ_DESLIGADA:
        return "desligado"
    if aparelho.interruptor != VOZ_LIGADA:
        raise FonteFora(VOZ_SEM_SINAL)
    return "pronto"


def _instante(texto: Any, fuso: tzinfo) -> datetime:
    momento = datetime.fromisoformat(texto)  # TypeError/ValueError: quem chama trata
    return momento if momento.tzinfo is not None else momento.replace(tzinfo=fuso)


def compromisso(evento: Any, fuso: tzinfo) -> Compromisso:
    """Um `calendar.service.Evento` no formato do painel. Um evento que não dá para ler derruba a
    seção (alto), em vez de sumir da lista."""
    try:
        if evento.dia_inteiro:
            dia = date.fromisoformat(evento.inicio)
            return Compromisso(
                str(evento.titulo),
                datetime(dia.year, dia.month, dia.day, tzinfo=fuso),
                dia_inteiro=True,
            )
        return Compromisso(
            str(evento.titulo),
            _instante(evento.inicio, fuso),
            _instante(evento.fim, fuso) if evento.fim else None,
        )
    except (TypeError, ValueError, AttributeError):
        raise FonteFora(AGENDA_ESTRANHA) from None


def _escrito(texto: Any, fuso: tzinfo) -> str:
    """Um horário de um pedido como a tela o escreve: "5/12 às 10:00", ou "5/12 (dia todo)" para um
    evento de dia inteiro (a agenda o guarda como `AAAA-MM-DD`)."""
    if isinstance(texto, str) and len(texto) == 10:
        dia = date.fromisoformat(texto)
        return f"{dia.day}/{dia.month} (dia todo)"
    momento = _instante(texto, fuso).astimezone(fuso)
    return f"{momento.day}/{momento.month} às {momento:%H:%M}"


def pedido(proposta: Any, fuso: tzinfo) -> Pedido:
    """Uma proposta aberta do MCP no formato do painel, **sem o código**. Uma que não dá para ler
    derruba a seção (alto), em vez de sumir: um pedido escondido não se aprova nem se recusa."""
    from lifeos.browser._redacao import limpar_controles
    from lifeos.painel.fonte import PEDIDO_APAGAR, PEDIDO_REAGENDAR

    try:
        dados = proposta.dados
        acao = proposta.acao
        if acao not in (PEDIDO_APAGAR, PEDIDO_REAGENDAR):
            raise ValueError(acao)
        titulo = limpar_controles(str(dados["titulo"]))
        quando = _escrito(dados["inicio"], fuso)
        para = _escrito(dados["novo_inicio"], fuso) if acao == PEDIDO_REAGENDAR else ""
        expira = proposta.expira
        if not isinstance(expira, datetime) or expira.tzinfo is None:
            raise ValueError("expira")
        return Pedido(str(proposta.id), acao, titulo, quando, para, expira)
    except (TypeError, ValueError, KeyError, AttributeError):
        raise FonteFora(PEDIDO_ESTRANHO) from None


class Real:
    def __init__(
        self,
        *,
        fuso: tzinfo,
        eventos_do_dia: Callable[[str], list[Any]],
        hoje: Callable[[], list[Any]] | None,
        carregar: Callable[[], Config],
        http: Any,
        pedidos_abertos: Callable[[], list[Any]] = list,
    ):
        self._fuso = fuso
        self._eventos_do_dia = eventos_do_dia
        self._hoje = hoje  # None: não há Tasker neste PC
        self._carregar = carregar
        self._http = http
        self._pedidos_abertos = pedidos_abertos

    # --- a agenda --------------------------------------------------------------------------------

    def agenda(self, dia: date) -> list[Compromisso]:
        from lifeos.calendar.service import SemLogin

        try:
            eventos = self._eventos_do_dia(dia.isoformat())
        except SemLogin:
            raise FonteFora(AGENDA_SEM_LOGIN) from None
        except Exception as exc:  # noqa: BLE001 - o erro cru do Google traz o projeto: só a classe
            log.error("painel: a agenda falhou: %s", type(exc).__name__)
            raise FonteFora(AGENDA_FORA) from None
        return [compromisso(evento, self._fuso) for evento in eventos]

    # --- os lembretes ----------------------------------------------------------------------------

    def lembretes(self) -> list[Lembrete]:
        from lifeos.browser._redacao import limpar_controles
        from lifeos.tasker.hoje import FormatoEstranho

        if self._hoje is None:
            raise FonteFora(TASKER_AUSENTE)
        try:
            itens = self._hoje()
        except FormatoEstranho as exc:  # o texto diz só a linha (o número), nunca o conteúdo
            log.error("painel: o Hoje do Tasker veio estranho: %s", exc)
            raise FonteFora(TASKER_ESTRANHO) from None
        except Exception as exc:  # noqa: BLE001 - o processo, o interop: só a classe vai ao log
            log.error("painel: o Hoje do Tasker falhou: %s", type(exc).__name__)
            raise FonteFora(TASKER_FORA) from None
        return [
            Lembrete(limpar_controles(i.titulo), i.secao, limpar_controles(i.quando), id=i.id)
            for i in itens
        ]

    # --- a casa e o aparelho ---------------------------------------------------------------------

    def _config(self) -> Config:
        try:
            return self._carregar()
        except pasta_do_painel.SemConfig:
            raise FonteFora(FALTA_PREPARAR) from None
        except pasta_do_painel.ConfigInsegura:
            raise FonteFora(PASTA_RECUSADA) from None

    def _ha(self, cfg: Config) -> HA:
        permitidos = frozenset({e.id for e in cfg.entidades} | {cfg.interruptor})
        return HA(cfg.ha_url, cfg.ha_token, permitidos, self._http)

    def casa(self) -> list[Dispositivo]:
        cfg = self._config()
        ha = self._ha(cfg)
        try:
            # O interruptor da voz é do resumo Aparelho: marcado na lista, não aparece duas vezes.
            return [
                Dispositivo(e.nome, ha.estado(e.id), id=e.id)
                for e in cfg.entidades
                if e.id != cfg.interruptor
            ]
        except HAFora as exc:
            raise FonteFora(str(exc)) from None

    def _ponte_responde(self, cfg: Config) -> bool:
        try:
            self._http.get(
                f"{cfg.ponte_url}/saude",
                timeout=PRAZO_DA_PONTE_S,
                verify=cfg.ponte_certificado or True,
                allow_redirects=False,
            )
        except Exception:  # noqa: BLE001 - fora do ar, ou o certificado não é o dela
            return False
        return True

    def aparelho(self) -> Aparelho:
        cfg = self._config()
        if not cfg.ponte_url:
            raise FonteFora(FALTA_A_PONTE)
        try:
            ligado = self._ha(cfg).estado(cfg.interruptor)
        except HAFora:
            ligado = None
        interruptor = (
            VOZ_LIGADA if ligado else (VOZ_DESLIGADA if ligado is False else VOZ_SEM_RESPOSTA)
        )
        return Aparelho(NOME_DO_APARELHO, ponte=self._ponte_responde(cfg), interruptor=interruptor)

    def voz(self) -> str:
        return voz_de(self.aparelho())

    # --- os pedidos de aprovação (D83) -----------------------------------------------------------

    def pedidos(self) -> list[Pedido]:
        try:
            abertas = self._pedidos_abertos()
        except Exception as exc:  # noqa: BLE001 - só a classe vai ao log, nunca a proposta
            log.error("painel: os pedidos falharam: %s", type(exc).__name__)
            raise FonteFora(PEDIDOS_FORA) from None
        return [pedido(proposta, self._fuso) for proposta in abertas]


def pedidos_do_mcp() -> list[Any]:
    """As propostas abertas que só se aprovam fora do chat (os pedidos do MCP, D36), da mais antiga
    à mais nova. As mesmas que o `viking aprovar` mostra."""
    from lifeos import aprovacoes, confirmacao

    return [
        proposta
        for tipo in aprovacoes.TIPOS
        if not tipo.no_chat
        for proposta in confirmacao.abertas(tipo.acao)
    ]


def sessao_do_tasker() -> Any:
    """A sessão com o Tasker deste PC (aberta na primeira leitura), ou None se ele não está aqui. Uma
    só por processo: a leitura (`Real`) e o concluir (`acoes.py`) a dividem."""
    from lifeos.tasker.sessao import Sessao, python_do_tasker

    python = python_do_tasker()
    return Sessao(python) if python is not None else None


def de_verdade(fuso: tzinfo, sessao: Any) -> Real:
    """A fonte ligada às coisas de verdade deste PC. Importa aqui o que o `--demo` não precisa."""
    import requests

    from lifeos.calendar import service as agenda
    from lifeos.tasker import hoje

    return Real(
        fuso=fuso,
        eventos_do_dia=lambda dia: agenda.por_data(dia, sem_login=True),
        hoje=(lambda: hoje.do_tasker(sessao)) if sessao is not None else None,
        carregar=pasta_do_painel.carregar,
        http=requests,
        pedidos_abertos=pedidos_do_mcp,
    )
