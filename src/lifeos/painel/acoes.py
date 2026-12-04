"""O que o painel **faz** (D81, a 1ª parte da P4): o único módulo de `painel/` que escreve.

Três ações, todas do dono:
- **ligar ou desligar um aparelho da Casa:** `POST /api/services/homeassistant/turn_on|turn_off` no
  HA, **só** para um id da lista fechada do `painel.json` (nunca o interruptor da voz, que é do
  Aparelho), um por pedido, sem seguir redirecionamento. O token é o do dono (D79) e vale como
  administrador: a lista fechada é a proteção, e ela é conferida **antes** da rede;
- **concluir um lembrete:** o `POST /lembretes/concluir` do motor, o mesmo do `viking lembretes`;
- **a limpeza:** um lembrete atrasado há mais de `DIAS_DA_LIMPEZA` dias é concluído sozinho
  (`ComLimpeza`, entre a fonte e o cache). Uma tarefa (sem prazo) nunca; no máximo
  `MAX_POR_LIMPEZA` por leitura; o que falhar continua na lista.

Quem chama é só o servidor do painel, num pedido que passou pela guarda dele (o clique do dono na
página local), e a limpeza. **O modelo não alcança nada daqui:** não é tool, e nenhum texto de fonte
decide uma ação (o id vem da página, e é conferido contra a lista ou o formato).

Cada falha vira `AcaoRecusada` com um **texto fixo**: o endereço, o token e o erro cru nunca vão à
tela nem ao log. Ligar e desligar passam pelo registro de ações (`registro.acao`); concluir é
registrado pelo motor.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import logging
import re
from collections.abc import Callable
from contextlib import AbstractContextManager
from datetime import date, datetime, timedelta
from typing import Any, Protocol

from lifeos.painel import config as pasta_do_painel
from lifeos.painel.config import Config, id_valido
from lifeos.painel.fonte import Aparelho, Compromisso, Dispositivo, Fonte, Lembrete, Pedido

log = logging.getLogger("viking.painel")

PRAZO_S = 5.0
DIAS_DA_LIMPEZA = 7
MAX_POR_LIMPEZA = 20
_UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")

FORA_DA_LISTA = "esse aparelho não está na lista do painel"
FALTA_PREPARAR = "falta configurar: viking painel --preparar"
HA_NAO_RESPONDEU = "o Home Assistant não respondeu; não sei se o aparelho mudou"
HA_RECUSOU = "o Home Assistant recusou o token do painel"
HA_NAO_FEZ = "o Home Assistant não aceitou o comando"
LEMBRETE_ESTRANHO = "não reconheci esse lembrete"
LEMBRETE_JA_FECHADO = "esse lembrete já não estava aberto"
NUVEM_FORA = "a nuvem não respondeu; o lembrete continua aberto"


class AcaoRecusada(Exception):
    """A ação não foi feita. O texto é um dos fixos acima, e aparece na tela. `incerta`: o pedido
    saiu e a resposta não veio, então o registro de ações diz "não sei se"."""

    def __init__(self, motivo: str, *, incerta: bool = False):
        super().__init__(motivo)
        self.incerta = incerta


class Acoes(Protocol):
    def acionar(self, ident: str, ligar: bool) -> None: ...

    def concluir(self, ident: str) -> None: ...


class Reais:
    def __init__(
        self,
        *,
        carregar: Callable[[], Config],
        http: Any,
        concluir_na_nuvem: Callable[[str], Any],
        registrar: Callable[[str, dict[str, Any]], AbstractContextManager[Any]],
    ):
        self._carregar = carregar
        self._http = http
        self._concluir_na_nuvem = concluir_na_nuvem
        self._registrar = registrar

    def acionar(self, ident: str, ligar: bool) -> None:
        try:
            cfg = self._carregar()
        except (pasta_do_painel.SemConfig, pasta_do_painel.ConfigInsegura):
            raise AcaoRecusada(FALTA_PREPARAR) from None
        da_lista = {e.id for e in cfg.entidades} - {cfg.interruptor}
        if not isinstance(ident, str) or ident not in da_lista or not id_valido(ident):
            raise AcaoRecusada(FORA_DA_LISTA)
        servico = "turn_on" if ligar is True else "turn_off"
        with self._registrar("casa.acionar", {"aparelho": ident, "ligar": ligar is True}):
            try:
                resposta = self._http.post(
                    f"{cfg.ha_url.rstrip('/')}/api/services/homeassistant/{servico}",
                    headers={"Authorization": f"Bearer {cfg.ha_token}"},
                    json={"entity_id": ident},
                    timeout=PRAZO_S,
                    allow_redirects=False,
                )
                codigo = resposta.status_code
            except Exception:  # noqa: BLE001 - o erro cru pode levar o endereço: só o texto fixo
                raise AcaoRecusada(HA_NAO_RESPONDEU, incerta=True) from None
            if codigo in (401, 403):
                raise AcaoRecusada(HA_RECUSOU)
            if codigo != 200:
                raise AcaoRecusada(HA_NAO_FEZ)

    def concluir(self, ident: str) -> None:
        if not isinstance(ident, str) or not _UUID.fullmatch(ident):
            raise AcaoRecusada(LEMBRETE_ESTRANHO)
        try:
            feito = self._concluir_na_nuvem(ident)
        except Exception as exc:  # noqa: BLE001 - o erro cru da nuvem traz o projeto: só a classe
            log.error("painel: concluir o lembrete falhou: %s", type(exc).__name__)
            raise AcaoRecusada(NUVEM_FORA) from None
        if feito is None:
            raise AcaoRecusada(LEMBRETE_JA_FECHADO)


class ComLimpeza:
    """Uma `Fonte` que, ao ler os lembretes, conclui os atrasados há mais de `DIAS_DA_LIMPEZA`
    dias e não os mostra. Fica **dentro** do cache: roda no máximo uma vez por prazo dos lembretes."""

    def __init__(self, fonte: Fonte, acoes: Acoes, relogio: Callable[[], datetime]):
        self._fonte = fonte
        self._acoes = acoes
        self._relogio = relogio

    def agenda(self, dia: date) -> list[Compromisso]:
        return self._fonte.agenda(dia)

    def casa(self) -> list[Dispositivo]:
        return self._fonte.casa()

    def aparelho(self) -> Aparelho:
        return self._fonte.aparelho()

    def voz(self) -> str:
        return self._fonte.voz()

    def pedidos(self) -> list[Pedido]:
        return self._fonte.pedidos()

    def lembretes(self) -> list[Lembrete]:
        abertos = self._fonte.lembretes()
        corte = self._relogio() - timedelta(days=DIAS_DA_LIMPEZA)
        velhos = [lem for lem in abertos if lem.id and lem.prazo is not None and lem.prazo < corte]
        saiu: set[str] = set()
        for lem in velhos[:MAX_POR_LIMPEZA]:
            try:
                self._acoes.concluir(lem.id)
            except AcaoRecusada as exc:
                if str(exc) != LEMBRETE_JA_FECHADO:
                    continue  # segue na lista, e a próxima leitura tenta de novo
            saiu.add(lem.id)
        if saiu:
            log.warning("painel: a limpeza concluiu %d lembrete(s) atrasado(s)", len(saiu))
        return [lem for lem in abertos if lem.id not in saiu]


def de_verdade() -> Reais:
    """As ações ligadas às coisas de verdade deste PC."""
    import requests

    from lifeos import registro
    from lifeos.nuvem import cliente

    def registrar(operacao: str, parametros: dict[str, Any]) -> AbstractContextManager[Any]:
        registro.ORIGEM.set("painel")
        return registro.acao(operacao, parametros)

    return Reais(
        carregar=pasta_do_painel.carregar,
        http=requests,
        concluir_na_nuvem=cliente.concluir_lembrete,
        registrar=registrar,
    )
