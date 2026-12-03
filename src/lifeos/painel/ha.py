"""O Home Assistant visto pelo painel: **só leitura, só de uma lista fechada** (D77, P2; D79).

O token é o do usuário do dono no HA e vale como administrador (D79), então a proteção está aqui:
- só `GET`. Este módulo não sabe pedir outra coisa, e uma régua lê o código de `painel/`;
- `estado(id)` só pergunta por um id que está na lista do `painel.json` (ou o interruptor da voz),
  um aparelho por pedido: o painel nunca recebe o estado do resto da casa;
- `disponiveis()` lê a lista inteira **só** no `viking painel --preparar`, no terminal do dono, para
  ele marcar o que entra. O servidor do painel nunca a chama (`tests/test_painel_real.py`).

Um erro vira `HAFora` com um texto fixo: o endereço, o token e o erro cru nunca chegam à tela nem ao
log.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from typing import Any

from lifeos.painel.config import DOMINIOS, MAX_NOME, Entidade, id_valido

PRAZO_S = 3.0
LIGADO, DESLIGADO = "on", "off"

NAO_RESPONDEU = "o Home Assistant não respondeu"
TOKEN_RECUSADO = "o Home Assistant recusou o token do painel"
RESPOSTA_ESTRANHA = "o Home Assistant respondeu algo inesperado"
FORA_DA_LISTA = "aparelho fora da lista do painel"


class HAFora(Exception):
    """O HA não deu a resposta. O texto é um dos fixos acima."""


class HA:
    def __init__(self, url: str, token: str, permitidos: frozenset[str], http: Any):
        self._url = url.rstrip("/")
        self._token = token
        self._permitidos = permitidos
        self._http = http

    def __repr__(self) -> str:
        return f"HA(permitidos={len(self._permitidos)})"

    def _ler(self, caminho: str) -> Any:
        try:
            resposta = self._http.get(
                f"{self._url}{caminho}",
                headers={"Authorization": f"Bearer {self._token}"},
                timeout=PRAZO_S,
                allow_redirects=False,
            )
            codigo = resposta.status_code
        except Exception:  # noqa: BLE001 - o erro cru pode levar o endereço: só o texto fixo sai
            raise HAFora(NAO_RESPONDEU) from None
        if codigo in (401, 403):
            raise HAFora(TOKEN_RECUSADO)
        if codigo == 404:
            return None
        if codigo != 200:
            raise HAFora(RESPOSTA_ESTRANHA)
        try:
            return resposta.json()
        except Exception:  # noqa: BLE001 - idem
            raise HAFora(RESPOSTA_ESTRANHA) from None

    def estado(self, entidade: str) -> bool | None:
        """Ligado, desligado, ou `None`: o HA não sabe (indisponível, desconhecido, ou o aparelho
        não existe mais). `None` é "sem resposta" na tela, nunca "desligado"."""
        if entidade not in self._permitidos or not id_valido(entidade):
            raise HAFora(FORA_DA_LISTA)
        dados = self._ler(f"/api/states/{entidade}")
        if dados is None:
            return None
        if not isinstance(dados, dict):
            raise HAFora(RESPOSTA_ESTRANHA)
        valor = dados.get("state")
        if valor == LIGADO:
            return True
        if valor == DESLIGADO:
            return False
        return None

    def disponiveis(self) -> list[Entidade]:
        """As luzes e tomadas que o HA tem, com o nome que o dono deu. Só para o `--preparar`."""
        dados = self._ler("/api/states")
        if not isinstance(dados, list):
            raise HAFora(RESPOSTA_ESTRANHA)
        achadas: list[Entidade] = []
        for item in dados:
            if not isinstance(item, dict):
                continue
            ident = item.get("entity_id")
            if not id_valido(ident, DOMINIOS):
                continue
            assert isinstance(ident, str)
            atributos = item.get("attributes")
            nome = atributos.get("friendly_name") if isinstance(atributos, dict) else None
            achadas.append(Entidade(ident, (str(nome).strip() if nome else ident)[:MAX_NOME]))
        return sorted(achadas, key=lambda e: (e.nome.casefold(), e.id))
