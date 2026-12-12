"""A casa que o Viking enxerga: a lista fechada de aparelhos, os estados e o único lugar que age (D85).

- **A lista** mora em `aparelhos.json`, na pasta da ponte (600; não é segredo, mas é dado do dono e não
  vai ao repo): para cada aparelho, o id do HA, o nome falado, outros nomes, o cômodo e se pede
  confirmação. Só `light.*` e `switch.*`; o interruptor da voz nunca entra (ele é o corte do dono).
- **Os estados** são lidos um aparelho por pedido (`GET /api/states/<id>`), só os da lista, em paralelo.
- **Agir** é `light.turn_on|turn_off` (com o brilho, nas luzes) ou `switch.turn_on|turn_off`, **só** sobre
  um id da lista, conferido antes da rede, e dentro de `registro.acao` (origem "voz"). Este é o único
  módulo de `casa/` que chama `/api/services` (`tests/test_casa_aparelhos.py` lê o código).

O token do HA vale como administrador (D79): a lista fechada é a proteção, e o modelo nunca escolhe a
URL, o serviço nem o domínio.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lifeos.casa.ha import HA, PRAZO_S

ARQUIVO = "aparelhos.json"
_ID = re.compile(r"^(light|switch)\.[a-z0-9_]{1,64}$")
LIGAR, DESLIGAR = "ligar", "desligar"


class ListaInvalida(ValueError):
    """O `aparelhos.json` não é a lista esperada."""


class AcaoRecusada(RuntimeError):
    """A ação não saiu. `incerta`: o pedido pode ter chegado ao HA (o registro diz "não sei se")."""

    def __init__(self, motivo: str, *, incerta: bool = False):
        super().__init__(motivo)
        self.incerta = incerta


@dataclass(frozen=True)
class Aparelho:
    id: str
    nome: str
    comodo: str = ""
    apelidos: tuple[str, ...] = ()
    confirmar: bool = False

    @property
    def luz(self) -> bool:
        return self.id.startswith("light.")

    def nomes(self) -> tuple[str, ...]:
        return (self.nome, *self.apelidos)


@dataclass(frozen=True)
class Estado:
    aparelho: Aparelho
    ligado: bool | None  # None: o HA não disse (fora do ar, ou o aparelho sumiu)
    brilho: int | None = None  # 0 a 100, só numa luz ligada que informa


def ler_lista(dados: Any, interruptor: str) -> tuple[Aparelho, ...]:
    """A lista conferida; recusa inteira o que não for exatamente o esperado."""
    if not isinstance(dados, list):
        raise ListaInvalida("a lista de aparelhos tem de ser uma lista")
    vistos: set[str] = set()
    lista = []
    for item in dados:
        if not isinstance(item, dict):
            raise ListaInvalida("cada aparelho é um objeto")
        ident, nome = item.get("id"), item.get("nome")
        if not isinstance(ident, str) or not _ID.fullmatch(ident):
            raise ListaInvalida(f"id fora do formato (só light.* e switch.*): {ident!r}")
        if ident == interruptor:
            raise ListaInvalida("o interruptor da voz não entra na lista")
        if ident in vistos:
            raise ListaInvalida(f"id repetido: {ident}")
        if not isinstance(nome, str) or not nome.strip():
            raise ListaInvalida(f"{ident} sem nome")
        apelidos = item.get("apelidos") or []
        comodo = item.get("comodo") or ""
        confirmar = item.get("confirmar", False)
        if not isinstance(apelidos, list) or not all(isinstance(a, str) for a in apelidos):
            raise ListaInvalida(f"{ident}: apelidos é uma lista de textos")
        if not isinstance(comodo, str) or not isinstance(confirmar, bool):
            raise ListaInvalida(f"{ident}: cômodo é texto e confirmar é true/false")
        vistos.add(ident)
        lista.append(
            Aparelho(
                id=ident,
                nome=nome.strip(),
                comodo=comodo.strip(),
                apelidos=tuple(a.strip() for a in apelidos if a.strip()),
                confirmar=confirmar,
            )
        )
    return tuple(lista)


def carregar(base: Path, interruptor: str) -> tuple[Aparelho, ...]:
    """A lista da pasta da ponte; sem o arquivo, nenhuma (o Viking diz que não vê aparelho)."""
    arquivo = base / ARQUIVO
    if not arquivo.exists():
        return ()
    try:
        dados = json.loads(arquivo.read_text())
    except ValueError as exc:
        raise ListaInvalida(f"{arquivo} não é JSON") from exc
    return ler_lista(dados, interruptor)


class Casa:
    def __init__(
        self,
        ha: HA,
        lista: tuple[Aparelho, ...],
        registrar: Callable[[str, dict[str, Any]], AbstractContextManager[Any]],
    ):
        self.ha = ha
        self.lista = lista
        self._por_id = {a.id: a for a in lista}
        self._registrar = registrar

    def aparelho(self, ident: str) -> Aparelho | None:
        return self._por_id.get(ident) if isinstance(ident, str) else None

    def _estado(self, aparelho: Aparelho) -> Estado:
        try:
            resposta = self.ha.http.get(
                f"{self.ha.url}/api/states/{aparelho.id}",
                headers=self.ha._cabecalhos(),
                timeout=PRAZO_S,
                allow_redirects=False,
            )
            dados = resposta.json() if resposta.status_code == 200 else None
        except Exception:  # noqa: BLE001 - o erro cru pode levar o endereço: só "não sei"
            return Estado(aparelho, None)
        if not isinstance(dados, dict) or dados.get("state") not in ("on", "off"):
            return Estado(aparelho, None)
        ligado = dados["state"] == "on"
        brilho = None
        atributos = dados.get("attributes")
        if ligado and aparelho.luz and isinstance(atributos, dict):
            bruto = atributos.get("brightness")
            if isinstance(bruto, int | float) and 0 <= bruto <= 255:
                brilho = round(bruto * 100 / 255)
        return Estado(aparelho, ligado, brilho)

    def estados(self) -> list[Estado]:
        """O estado de cada aparelho da lista, na ordem dela."""
        if not self.lista:
            return []
        with ThreadPoolExecutor(max_workers=min(8, len(self.lista))) as grupo:
            return list(grupo.map(self._estado, self.lista))

    def agir(self, ident: str, acao: str, brilho: int | None = None) -> Aparelho:
        """Liga, desliga ou ajusta o brilho de um aparelho da lista. Recusa antes da rede o que não
        for exatamente isso; o "confirmar antes" é de quem chama (`cerebro`)."""
        aparelho = self.aparelho(ident)
        if aparelho is None:
            raise AcaoRecusada("esse aparelho não está na lista do Viking")
        if acao not in (LIGAR, DESLIGAR):
            raise AcaoRecusada("só sei ligar e desligar")
        corpo: dict[str, Any] = {"entity_id": aparelho.id}
        if brilho is not None:
            if not aparelho.luz or acao != LIGAR:
                raise AcaoRecusada("brilho só numa luz que vai ligar")
            if isinstance(brilho, bool) or not isinstance(brilho, int) or not 1 <= brilho <= 100:
                raise AcaoRecusada("o brilho vai de 1 a 100")
            corpo["brightness_pct"] = brilho
        dominio = "light" if aparelho.luz else "switch"
        servico = "turn_on" if acao == LIGAR else "turn_off"
        parametros = {"aparelho": aparelho.id, "acao": acao, "brilho": brilho}
        with self._registrar("casa.agir", parametros):
            try:
                resposta = self.ha.http.post(
                    f"{self.ha.url}/api/services/{dominio}/{servico}",
                    headers=self.ha._cabecalhos(),
                    json=corpo,
                    timeout=PRAZO_S,
                    allow_redirects=False,
                )
                codigo = resposta.status_code
            except Exception:  # noqa: BLE001 - o pedido pode ter chegado: "não sei se"
                raise AcaoRecusada("o Home Assistant não respondeu", incerta=True) from None
            if codigo in (401, 403):
                raise AcaoRecusada("o Home Assistant recusou o token")
            if codigo != 200:
                raise AcaoRecusada(f"o Home Assistant não fez (HTTP {codigo})")
        return aparelho
