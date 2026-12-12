"""O que o painel faz (D81, a 1ª parte da P4): ligar e desligar um aparelho da lista, e concluir um
lembrete (desde a T1c, D90, pelo Tasker; a limpeza automática dos atrasados saiu).

As réguas:
- o HA só recebe um `POST` de serviço para um id **da lista fechada** (nunca o interruptor da voz),
  conferido antes da rede, sem seguir redirecionamento, e o erro cru nunca vaza;
- as rotas de ação recusam, antes de tudo, um pedido que não veio da página deste painel (a
  `Origin`, o JSON, a ficha do processo), e um `Host` de fora;
- concluir só chega ao Tasker com um UUID, e a recusa dele aparece como ele a escreveu.
"""

from __future__ import annotations

import logging
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from starlette.testclient import TestClient

from lifeos.painel import acoes, config, servidor
from lifeos.painel.acoes import AcaoRecusada, Reais
from lifeos.painel.cache import ComCache
from lifeos.painel.demo import Demo
from lifeos.painel.fonte import Lembrete

SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 2, 14, 26, tzinfo=SP)
MARCA = "marca-falsa-do-ha"
HA_URL = "http://ha.casa-do-dono.exemplo:8123"
UUID = "0f8fad5b-d9cb-469f-a165-70867728950e"
SEGREDOS = (MARCA, "casa-do-dono", "projeto-secreto-123")


def cfg() -> config.Config:
    return config.montar(
        {
            "ha_url": HA_URL + "/",
            "ha_token": MARCA,
            "entidades": [
                {"id": "light.sala", "nome": "Luz da sala"},
                {"id": "input_boolean.viking_voz", "nome": "Viking voz"},
            ],
        },
        Path("/pasta"),
    )


class Resposta:
    def __init__(self, codigo=200):
        self.status_code = codigo


class Http:
    def __init__(self, resposta=None):
        self.pedidos = []
        self.resposta = resposta or Resposta()

    def post(self, url, **kw):
        self.pedidos.append((url, kw))
        if isinstance(self.resposta, Exception):
            raise self.resposta
        return self.resposta


class Registro:
    def __init__(self):
        self.linhas = []

    @contextmanager
    def __call__(self, operacao, parametros):
        linha = [operacao, parametros, "iniciada"]
        self.linhas.append(linha)
        try:
            yield
        except BaseException as exc:
            linha[2] = "incerta" if getattr(exc, "incerta", False) else "falhou"
            raise
        linha[2] = "feita"


class TaskerFalso:
    """A fachada `lifeos.tasker.ferramentas.Tasker`: anota a chamada e devolve o resultado dado."""

    def __init__(self, resultado=None):
        self.chamadas = []
        self.resultado = resultado or {"ok": True, "dados": "Concluído."}

    def executar(self, nome, argumentos):
        self.chamadas.append((nome, argumentos))
        return self.resultado


def reais(http=None, *, tasker=None, carregar=cfg, registro=None) -> Reais:
    return Reais(
        carregar=carregar,
        http=http or Http(),
        tasker=tasker or TaskerFalso(),
        registrar=registro or Registro(),
    )


# --- ligar e desligar ------------------------------------------------------------------------------


@pytest.mark.parametrize(("ligar", "servico"), [(True, "turn_on"), (False, "turn_off")])
def test_acionar_manda_um_post_do_servico_so_para_o_id_da_lista(ligar, servico):
    http, registro = Http(), Registro()
    reais(http, registro=registro).acionar("light.sala", ligar)
    ((url, kw),) = http.pedidos
    assert url == f"{HA_URL}/api/services/homeassistant/{servico}"
    assert kw == {
        "headers": {"Authorization": f"Bearer {MARCA}"},
        "json": {"entity_id": "light.sala"},
        "timeout": acoes.PRAZO_S,
        "allow_redirects": False,
    }
    assert registro.linhas == [
        ["casa.acionar", {"aparelho": "light.sala", "ligar": ligar}, "feita"]
    ]


@pytest.mark.parametrize(
    "ident",
    [
        "light.cozinha",  # existe no HA, não está na lista
        "input_boolean.viking_voz",  # o interruptor da voz, mesmo marcado na lista
        "lock.porta",
        "light.sala/../../config",
        "",
        None,
        7,
    ],
)
def test_acionar_fora_da_lista_e_recusado_antes_da_rede(ident):
    http, registro = Http(), Registro()
    with pytest.raises(AcaoRecusada, match=acoes.FORA_DA_LISTA):
        reais(http, registro=registro).acionar(ident, True)
    assert http.pedidos == [] and registro.linhas == []


@pytest.mark.parametrize(
    ("resposta", "motivo", "estado"),
    [
        (ConnectionError(f"{HA_URL} recusou {MARCA}"), acoes.HA_NAO_RESPONDEU, "incerta"),
        (Resposta(401), acoes.HA_RECUSOU, "falhou"),
        (Resposta(403), acoes.HA_RECUSOU, "falhou"),
        (Resposta(302), acoes.HA_NAO_FEZ, "falhou"),
        (Resposta(500), acoes.HA_NAO_FEZ, "falhou"),
    ],
)
def test_acionar_com_o_ha_fora_diz_o_motivo_fixo_e_nao_vaza(resposta, motivo, estado, caplog):
    registro = Registro()
    with caplog.at_level(logging.DEBUG), pytest.raises(AcaoRecusada) as erro:
        reais(Http(resposta), registro=registro).acionar("light.sala", True)
    assert str(erro.value) == motivo and registro.linhas[0][2] == estado
    # o erro cru (com o endereço) não viaja junto: nem como causa, nem como contexto à mostra
    assert erro.value.__cause__ is None
    assert erro.value.__context__ is None or erro.value.__suppress_context__
    for segredo in SEGREDOS:
        assert segredo not in str(erro.value) + caplog.text


@pytest.mark.parametrize("falha", [config.SemConfig("x"), config.ConfigInsegura("x")])
def test_acionar_sem_a_pasta_do_painel_diz_o_comando(falha):
    def carregar():
        raise falha

    http = Http()
    with pytest.raises(AcaoRecusada, match="viking painel --preparar"):
        reais(http, carregar=carregar).acionar("light.sala", True)
    assert http.pedidos == []


# --- concluir --------------------------------------------------------------------------------------


def test_concluir_chama_o_tasker_com_o_id():
    tasker = TaskerFalso()
    reais(tasker=tasker).concluir(UUID)
    assert tasker.chamadas == [("concluir_lembrete", {"cartao_id": UUID})]


@pytest.mark.parametrize("ident", ["", "1", "demo-1", UUID + "0", UUID.upper(), f"{UUID}/x", None])
def test_concluir_com_id_que_nao_e_uuid_nao_chega_ao_tasker(ident):
    tasker = TaskerFalso()
    with pytest.raises(AcaoRecusada, match=acoes.LEMBRETE_ESTRANHO):
        reais(tasker=tasker).concluir(ident)
    assert tasker.chamadas == []


def test_a_recusa_do_tasker_aparece_como_ele_a_escreveu():
    recusa = "'Entregar MVP' é um cartão do projeto Awen; quem mexe nele é o dono."
    with pytest.raises(AcaoRecusada) as erro:
        reais(tasker=TaskerFalso({"erro": recusa})).concluir(UUID)
    assert str(erro.value) == recusa and not erro.value.incerta


def test_o_tasker_que_caiu_no_meio_e_incerto():
    caiu = {"erro": "o Tasker não respondeu", "incerta": True, "diga": "x"}
    with pytest.raises(AcaoRecusada) as erro:
        reais(tasker=TaskerFalso(caiu)).concluir(UUID)
    assert str(erro.value) == acoes.TASKER_INCERTO and erro.value.incerta


class Anota:
    """Um `Acoes` que anota: a guarda das rotas não deixa nada chegar aqui."""

    def __init__(self, falha=None):
        self.concluidos = []
        self.falha = falha or {}

    def acionar(self, ident, ligar):
        raise AssertionError("acionou um aparelho que a guarda devia ter barrado")

    def concluir(self, ident):
        self.concluidos.append(ident)
        if ident in self.falha:
            raise AcaoRecusada(self.falha[ident])

    def aprovar(self, ident):
        raise AssertionError("aprovou um pedido que a guarda devia ter barrado")

    def recusar(self, ident):
        raise AssertionError("recusou um pedido que a guarda devia ter barrado")


# --- as rotas de ação: a guarda ----------------------------------------------------------------------

HOST = "127.0.0.1:8770"


def painel(fonte=None, feitas=None):
    fonte = fonte or Demo(lambda: AGORA)
    aplicacao = servidor.app(fonte, lambda: AGORA, demo=True, acoes=feitas or fonte)
    return TestClient(aplicacao, base_url=f"http://{HOST}"), aplicacao.state.ficha


def cabecalhos(ficha, **mudar):
    base = {"origin": f"http://{HOST}", "content-type": "application/json", "x-viking-ficha": ficha}
    base.update(mudar)
    return {nome: valor for nome, valor in base.items() if valor is not None}


def test_o_clique_da_pagina_liga_o_aparelho_e_a_faixa_seguinte_mostra():
    c, ficha = painel()
    assert 'data-id="light.sala">OFF' in c.get("/faixa").text
    r = c.post("/acao/casa", json={"id": "light.sala", "ligar": True}, headers=cabecalhos(ficha))
    assert (r.status_code, r.json()) == (200, {"ok": True})
    assert r.headers["cache-control"] == "no-store"
    assert 'data-id="light.sala">ON' in c.get("/faixa").text


def test_o_clique_da_pagina_conclui_o_lembrete():
    c, ficha = painel()
    assert "Comprar pilhas" in c.get("/faixa").text
    r = c.post("/acao/lembrete", json={"id": "demo-2"}, headers=cabecalhos(ficha))
    assert (r.status_code, r.json()) == (200, {"ok": True})
    assert "Comprar pilhas" not in c.get("/faixa").text


def test_a_ficha_esta_na_pagina_e_muda_a_cada_partida():
    c1, ficha1 = painel()
    _, ficha2 = painel()
    assert ficha1 != ficha2 and len(ficha1) >= 40
    assert f'<meta name="viking-ficha" content="{ficha1}">' in c1.get("/").text
    assert ficha1 not in c1.get("/faixa").text + c1.get("/agora").text


@pytest.mark.parametrize(
    "mudar",
    [
        {"origin": None},  # nem o navegador mandaria um POST sem ela
        {"origin": "http://painel.exemplo"},  # outra página
        {"origin": "http://127.0.0.1:9999"},  # outra porta deste PC
        {"origin": f"https://{HOST}"},
        {"origin": "null"},
        {"sec-fetch-site": "cross-site"},
        {"sec-fetch-site": "same-site"},
        {"content-type": "text/plain"},  # o que um formulário de outro site consegue mandar
        {"content-type": "application/x-www-form-urlencoded"},
        {"x-viking-ficha": None},
        {"x-viking-ficha": "errada"},
        {"x-viking-ficha": ""},
    ],
)
@pytest.mark.parametrize("rota", ["/acao/casa", "/acao/lembrete", "/acao/pedido"])
def test_um_pedido_que_nao_veio_da_pagina_do_painel_e_recusado_e_nada_acontece(rota, mudar):
    feitas = Anota()
    c, ficha = painel(feitas=feitas)
    corpo = b'{"id": "light.sala", "ligar": true}'
    r = c.post(rota, content=corpo, headers=cabecalhos(ficha, **mudar))
    assert r.status_code == 403 and r.json()["ok"] is False
    assert feitas.concluidos == []  # e o `acionar` do Anota levantaria


@pytest.mark.parametrize("rota", ["/acao/casa", "/acao/lembrete", "/acao/pedido"])
def test_um_host_de_fora_nao_chega_as_acoes(rota):
    feitas = Anota()
    fonte = Demo(lambda: AGORA)
    aplicacao = servidor.app(fonte, lambda: AGORA, demo=True, acoes=feitas)
    c = TestClient(aplicacao, base_url="http://painel.exemplo")
    ficha = aplicacao.state.ficha
    r = c.post(
        rota,
        json={"id": "light.sala", "ligar": True},
        headers=cabecalhos(ficha, origin="http://painel.exemplo"),
    )
    assert r.status_code == 403 and feitas.concluidos == []


@pytest.mark.parametrize(
    "corpo",
    [
        b"",
        b"nao e json",
        b"[]",
        b'"light.sala"',
        b'{"ligar": true}',
        b'{"id": 7, "ligar": true}',
        b'{"id": "light.sala", "ligar": "sim"}',
        b'{"id": "light.sala", "ligar": 1}',
        b'{"id": "light.sala", "ligar": true, "x": "' + b"a" * 600 + b'"}',
    ],
)
def test_corpo_torto_e_recusado_sem_agir(corpo):
    c, ficha = painel()
    antes = c.get("/faixa").text
    r = c.post("/acao/casa", content=corpo, headers=cabecalhos(ficha))
    assert r.status_code in (400, 409) and r.json()["ok"] is False
    assert c.get("/faixa").text == antes


@pytest.mark.parametrize("metodo", ["get", "put", "patch", "delete"])
@pytest.mark.parametrize("rota", ["/acao/casa", "/acao/lembrete", "/acao/pedido"])
def test_as_rotas_de_acao_so_aceitam_post(metodo, rota):
    c, ficha = painel()
    assert getattr(c, metodo)(rota, headers=cabecalhos(ficha)).status_code == 405


def test_a_recusa_da_acao_volta_com_o_motivo_fixo_e_o_cache_da_secao_e_esquecido():
    class Conta(Demo):
        lidas = 0

        def casa(self):
            Conta.lidas += 1
            return super().casa()

    demo = Conta(lambda: AGORA)
    fonte = ComCache(demo, lambda a: "pronto")
    aplicacao = servidor.app(fonte, lambda: AGORA, demo=True, acoes=demo)
    c = TestClient(aplicacao, base_url=f"http://{HOST}")
    h = cabecalhos(aplicacao.state.ficha)
    c.get("/faixa"), c.get("/faixa")
    assert Conta.lidas == 1  # o cache segurou
    r = c.post("/acao/casa", json={"id": "light.nao-existe", "ligar": True}, headers=h)
    assert (r.status_code, r.json()) == (409, {"ok": False, "motivo": acoes.FORA_DA_LISTA})
    c.get("/faixa")
    assert Conta.lidas == 2  # recusada ou não, a leitura seguinte foi à fonte
    c.post("/acao/casa", json={"id": "light.sala", "ligar": True}, headers=h)
    assert 'data-id="light.sala">ON' in c.get("/faixa").text and Conta.lidas == 3


def test_sem_acoes_ligadas_a_rota_recusa():
    aplicacao = servidor.app(Demo(lambda: AGORA), lambda: AGORA, demo=True)
    c = TestClient(aplicacao, base_url=f"http://{HOST}")
    r = c.post("/acao/lembrete", json={"id": "demo-1"}, headers=cabecalhos(aplicacao.state.ficha))
    assert r.status_code == 400


def test_o_id_de_uma_fonte_vai_escapado_para_o_botao():
    from lifeos.painel import estado, tela

    injecao = '"><script>alert(1)</script>'

    class Maliciosa(Demo):
        def lembretes(self):
            return [Lembrete("x", "hoje", id=injecao)]

    html = tela.faixa(estado.resumir(estado.ler(Maliciosa(lambda: AGORA), AGORA.date()), AGORA))
    assert "<script>" not in html and "&quot;&gt;&lt;script&gt;" in html


class SessaoFalsa:
    def __init__(self):
        self.chamadas = []

    def chamar(self, nome, argumentos):
        from lifeos.tasker.sessao import Resposta

        self.chamadas.append((nome, argumentos))
        return Resposta("Concluído: Ligar pro contador (ação a1)", False)


def test_de_verdade_liga_o_concluir_do_tasker_e_o_registro_com_a_origem_painel(monkeypatch):
    from lifeos import registro

    monkeypatch.setattr(config, "carregar", cfg)
    http = Http()
    monkeypatch.setattr("requests.post", http.post)
    sessao = SessaoFalsa()
    reais_ = acoes.de_verdade(sessao)
    reais_.concluir(UUID)
    reais_.acionar("light.sala", False)
    assert sessao.chamadas == [("concluir_lembrete", {"cartao_id": UUID})]
    assert len(http.pedidos) == 1
    acionou, concluiu = registro.recentes()
    assert (concluiu.operacao, concluiu.origem, concluiu.estado) == (
        "tasker.concluir_lembrete",
        "painel",
        registro.FEITA,
    )
    assert (acionou.operacao, acionou.origem, acionou.estado) == (
        "casa.acionar",
        "painel",
        registro.FEITA,
    )
    assert MARCA not in acionou.parametros


def test_de_verdade_sem_tasker_neste_pc_diz_isso():
    from lifeos.tasker.ferramentas import SEM_TASKER

    with pytest.raises(AcaoRecusada, match=SEM_TASKER):
        acoes.de_verdade(None).concluir(UUID)
