"""O Home Assistant visto pelo painel (D77, P2; D79): só `GET`, só da lista fechada.

O HTTP é um dublê que **grava** cada pedido (o método, o endereço, os cabeçalhos): as réguas são
lidas do que saiu, não do que o código diz que faz.
"""

from __future__ import annotations

import logging

import pytest

from lifeos.painel import ha as modulo
from lifeos.painel.config import Entidade
from lifeos.painel.ha import HA, HAFora

URL = "http://ha.casa-do-dono.exemplo:8123"
MARCA = "marca-falsa-do-ha"
LISTA = frozenset({"light.sala", "switch.aquecedor", "input_boolean.viking_voz"})


class Resposta:
    def __init__(self, codigo=200, corpo=None, quebrado=False):
        self.status_code = codigo
        self._corpo = corpo
        self._quebrado = quebrado

    def json(self):
        if self._quebrado:
            raise ValueError(f"não é JSON, veio de {URL} com {MARCA}")
        return self._corpo


class Http:
    """Só tem `get`: um `post` do código seria `AttributeError`, e o teste cairia."""

    def __init__(self, responder):
        self.pedidos: list[tuple[str, dict]] = []
        self._responder = responder

    def get(self, url, **kw):
        self.pedidos.append((url, kw))
        resposta = self._responder(url)
        if isinstance(resposta, Exception):
            raise resposta
        return resposta


def ha_com(responder, lista=LISTA):
    http = Http(responder)
    return HA(URL + "/", MARCA, lista, http), http


@pytest.mark.parametrize(
    ("estado", "esperado"),
    [("on", True), ("off", False), ("unavailable", None), ("unknown", None), ("", None), (3, None)],
)
def test_estado_ligado_desligado_ou_sem_resposta(estado, esperado):
    ha, http = ha_com(lambda url: Resposta(corpo={"state": estado}))
    assert ha.estado("light.sala") is esperado
    ((url, kw),) = http.pedidos
    assert url == f"{URL}/api/states/light.sala"
    assert kw["headers"] == {"Authorization": f"Bearer {MARCA}"}
    assert kw["timeout"] == modulo.PRAZO_S
    assert kw["allow_redirects"] is False  # um redirecionamento levaria o token a outro endereço


def test_aparelho_que_sumiu_do_ha_e_sem_resposta_nunca_desligado():
    ha, _ = ha_com(lambda url: Resposta(404))
    assert ha.estado("light.sala") is None


@pytest.mark.parametrize(
    "fora",
    [
        "light.cozinha",  # existe no HA, mas o dono não pôs na lista
        "lock.porta",
        "light.sala/../../config",
        "",
    ],
)
def test_id_fora_da_lista_e_recusado_antes_da_rede(fora):
    ha, http = ha_com(lambda url: Resposta(corpo={"state": "on"}))
    with pytest.raises(HAFora) as erro:
        ha.estado(fora)
    assert str(erro.value) == modulo.FORA_DA_LISTA
    assert http.pedidos == []


def test_id_na_lista_mas_fora_do_formato_tambem_nao_sai():
    """A lista vem do `painel.json`, já conferida; se um dia não vier, o formato ainda segura."""
    ha, http = ha_com(lambda url: Resposta(), lista=frozenset({"light.sala/../x"}))
    with pytest.raises(HAFora):
        ha.estado("light.sala/../x")
    assert http.pedidos == []


@pytest.mark.parametrize(
    ("resposta", "motivo"),
    [
        (ConnectionError(f"recusado por {URL} com {MARCA}"), modulo.NAO_RESPONDEU),
        (TimeoutError(f"{URL} demorou"), modulo.NAO_RESPONDEU),
        (Resposta(401), modulo.TOKEN_RECUSADO),
        (Resposta(403), modulo.TOKEN_RECUSADO),
        (Resposta(500), modulo.RESPOSTA_ESTRANHA),
        (Resposta(302), modulo.RESPOSTA_ESTRANHA),
        (Resposta(200, quebrado=True), modulo.RESPOSTA_ESTRANHA),
        (Resposta(200, corpo=["nao", "e", "um", "estado"]), modulo.RESPOSTA_ESTRANHA),
    ],
)
def test_falha_vira_um_texto_fixo_sem_endereco_nem_token(resposta, motivo, caplog):
    ha, _ = ha_com(lambda url: resposta)
    with caplog.at_level(logging.DEBUG), pytest.raises(HAFora) as erro:
        ha.estado("light.sala")
    assert str(erro.value) == motivo
    # O erro original (que leva o endereço e o token) não viaja junto, nem como causa.
    assert erro.value.__cause__ is None
    assert erro.value.__context__ is None or erro.value.__suppress_context__ is True
    for texto in (str(erro.value), caplog.text, repr(ha)):
        assert MARCA not in texto and "casa-do-dono" not in texto


def test_disponiveis_so_traz_luzes_e_tomadas_pelo_nome():
    corpo = [
        {"entity_id": "switch.aquecedor", "attributes": {"friendly_name": "Tomada do aquecedor"}},
        {"entity_id": "light.sala", "attributes": {"friendly_name": "luz da sala"}},
        {"entity_id": "input_boolean.viking_voz", "attributes": {}},
        {"entity_id": "lock.porta", "attributes": {"friendly_name": "Porta"}},
        {"entity_id": "sensor.temperatura", "state": "21"},
        {"entity_id": "person.dono", "attributes": {"friendly_name": "Dono"}},
        {"entity_id": "light.Estranha/..", "attributes": {}},
        "lixo",
        {"sem": "id"},
    ]
    ha, http = ha_com(lambda url: Resposta(corpo=corpo))
    assert ha.disponiveis() == [
        Entidade("input_boolean.viking_voz", "input_boolean.viking_voz"),
        Entidade("light.sala", "luz da sala"),
        Entidade("switch.aquecedor", "Tomada do aquecedor"),
    ]
    assert [url for url, _ in http.pedidos] == [f"{URL}/api/states"]


def test_disponiveis_com_resposta_que_nao_e_lista_falha_alto():
    ha, _ = ha_com(lambda url: Resposta(corpo={"message": "x"}))
    with pytest.raises(HAFora):
        ha.disponiveis()
