"""A memória curta entre o painel e as fontes de verdade (D77, P2).

A página pergunta a faixa a cada 30 s e a esfera a cada segundo. Sem isto, cada pergunta iria ao
Google, ao motor, ao HA e à ponte. Cada seção tem o seu prazo (`PRAZOS_S`); dentro dele a resposta
guardada serve. **Uma falha também é guardada**, por `PRAZO_DA_FALHA_S`: uma fonte fora do ar
(3 s de espera cada) não segura todo pedido, e volta a ser tentada logo.

Uma trava por seção: dois pedidos ao mesmo tempo fazem **uma** leitura, e o segundo espera a do
primeiro. A voz não tem leitura própria: sai do aparelho já lido (`voz_de`).

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from datetime import date
from typing import Any

from lifeos.painel.fonte import Aparelho, Compromisso, Dispositivo, Fonte, Lembrete, Pedido

# Os pedidos (D83): leitura do `viking.db` local; a página relê a faixa a cada 30 s, e um pedido
# vale 1 h. Acima da falha (15 s), como todos: uma falha nunca fica mais que um sucesso.
PRAZOS_S = {"agenda": 300.0, "lembretes": 120.0, "casa": 30.0, "aparelho": 30.0, "pedidos": 20.0}
PRAZO_DA_FALHA_S = 15.0


class _Guardado:
    def __init__(self, ate: float, valor: Any = None, erro: Exception | None = None):
        self.ate = ate
        self.valor = valor
        self.erro = erro


class ComCache:
    """Uma `Fonte` que guarda o que a de dentro respondeu."""

    def __init__(
        self,
        fonte: Fonte,
        voz_de: Callable[[Aparelho], str],
        segundos: Callable[[], float] = time.monotonic,
    ):
        self._fonte = fonte
        self._voz_de = voz_de
        self._segundos = segundos
        self._guardados: dict[tuple[str, Any], _Guardado] = {}
        self._travas = {nome: threading.Lock() for nome in PRAZOS_S}

    def _ler(self, secao: str, chave: Any, pergunta: Callable[[], Any]) -> Any:
        with self._travas[secao]:
            guardado = self._guardados.get((secao, chave))
            if guardado is None or self._segundos() >= guardado.ate:
                # Só a chave de agora fica: a agenda de ontem não se acumula.
                for velha in [k for k in self._guardados if k[0] == secao]:
                    del self._guardados[velha]
                try:
                    guardado = _Guardado(self._segundos() + PRAZOS_S[secao], valor=pergunta())
                except Exception as exc:  # noqa: BLE001 - guardada e levantada de novo, igual
                    guardado = _Guardado(self._segundos() + PRAZO_DA_FALHA_S, erro=exc)
                self._guardados[(secao, chave)] = guardado
            if guardado.erro is not None:
                raise guardado.erro
            return guardado.valor

    def esquecer(self, secao: str) -> None:
        """Depois de uma ação (D81): a próxima pergunta dessa seção vai à fonte de novo."""
        trava = self._travas[secao]
        with trava:
            for chave in [k for k in self._guardados if k[0] == secao]:
                del self._guardados[chave]

    def agenda(self, dia: date) -> list[Compromisso]:
        return list(self._ler("agenda", dia, lambda: self._fonte.agenda(dia)))

    def lembretes(self) -> list[Lembrete]:
        return list(self._ler("lembretes", None, self._fonte.lembretes))

    def casa(self) -> list[Dispositivo]:
        return list(self._ler("casa", None, self._fonte.casa))

    def aparelho(self) -> Aparelho:
        aparelho: Aparelho = self._ler("aparelho", None, self._fonte.aparelho)
        return aparelho

    def voz(self) -> str:
        return self._voz_de(self.aparelho())

    def pedidos(self) -> list[Pedido]:
        return list(self._ler("pedidos", None, self._fonte.pedidos))
