"""Aprovar pela tela os pedidos do MCP (D83, a 2ª parte da P4).

O ataque e as perguntas: o painel mostra um pedido que outra app fez pelo MCP. O código de aprovação
chega à página, ao JSON, ao log? Um pedido que não dá para ler some calado? O título de um evento
(texto de terceiro) vira HTML?

Os pedidos aqui são de verdade: `calendar.service.pedir_mudanca` grava a proposta no `viking.db` do
teste (o `conftest` troca o `banco.CAMINHO`), com o Google de dublê. O código é um sentinela fixo.
"""

from __future__ import annotations

import logging
import re
from datetime import UTC, date, datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest
from starlette.testclient import TestClient
from tests.sentinela import aparece

from lifeos import confirmacao
from lifeos.calendar import service as calendario_service
from lifeos.painel import config as pasta_do_painel
from lifeos.painel import estado, real, servidor, tela
from lifeos.painel.fonte import PEDIDO_APAGAR, PEDIDO_REAGENDAR, FonteFora, Pedido

SENTINELA = "4821"
FUSO = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 4, 13, 0, tzinfo=FUSO)
INJECAO = '<script>alert("x")</script> & "aspas"'


@pytest.fixture()
def pedidos(calendario, monkeypatch):
    sorteios = iter([int(SENTINELA), *range(1000, 1100)])
    monkeypatch.setattr(confirmacao.secrets, "randbelow", lambda _n: next(sorteios))
    return calendario


def _pedir_reagendar():
    return calendario_service.pedir_mudanca(
        PEDIDO_REAGENDAR, "abc", "Dentista", "2026-10-02T10:00", "2026-10-02T11:00"
    )


def _pedir_apagar():
    return calendario_service.pedir_mudanca(PEDIDO_APAGAR, "abc", "Dentista")


def _proposta(acao, dados):
    return SimpleNamespace(id=1, acao=acao, codigo=SENTINELA, expira=AGORA, dados=dados)


def _sem_config():
    raise pasta_do_painel.SemConfig("x")


def _fonte(**kw):
    """A fonte de verdade com os pedidos do `viking.db` do teste e o resto parado."""
    padrao = {
        "fuso": FUSO,
        "eventos_do_dia": lambda dia: [],
        "hoje": None,
        "carregar": _sem_config,
        "http": None,
        "pedidos_abertos": real.pedidos_do_mcp,
    }
    return real.Real(**{**padrao, **kw})


# --- ler ------------------------------------------------------------------------------------------


def test_le_os_pedidos_do_mcp_sem_o_codigo(pedidos):
    _pedir_reagendar()
    pedidos["evento"] = {"summary": "Reunião", "start": {"dateTime": "2026-12-05T19:30:00-03:00"}}
    calendario_service.pedir_mudanca(PEDIDO_APAGAR, "def", "Reunião")
    lidos = _fonte().pedidos()
    assert [(p.acao, p.titulo, p.quando, p.para) for p in lidos] == [  # a ordem de `TIPOS`
        (PEDIDO_APAGAR, "Reunião", "5/12 às 19:30", ""),
        (PEDIDO_REAGENDAR, "Dentista", "1/10 (dia todo)", "2/10 às 10:00"),
    ]
    assert all(p.id.isdigit() for p in lidos)
    assert not aparece(SENTINELA, lidos)
    assert {f for f in Pedido.__dataclass_fields__} == {
        "id",
        "acao",
        "titulo",
        "quando",
        "para",
        "expira",
    }  # um campo novo no `Pedido` passa por aqui: o código não entra


def test_um_pedido_vencido_ou_ja_decidido_nao_aparece(pedidos):
    _pedir_apagar()
    (aberto,) = real.pedidos_do_mcp()
    confirmacao.consumir(PEDIDO_APAGAR, aberto.codigo)
    assert _fonte().pedidos() == []
    _pedir_apagar()
    depois = datetime.now(UTC) + timedelta(hours=2)
    assert confirmacao.abertas(PEDIDO_APAGAR, agora=depois) == []


def test_uma_proposta_do_chat_nao_e_pedido_do_painel(pedidos):
    """O painel aprova só o que se aprova fora do chat (D36): a limpeza do Gmail e o clique do
    navegador têm o seu próprio lugar."""
    confirmacao.propor("gmail.arquivar", {"remetentes": ["x@exemplo"]})
    confirmacao.propor("navegador.clique", {"url": "https://exemplo"})
    assert _fonte().pedidos() == []


@pytest.mark.parametrize(
    "dados",
    [
        {"inicio": "2026-12-05"},
        {"titulo": "X"},
        {"titulo": "X", "inicio": "amanhã"},
        {"titulo": "X", "inicio": 5},
    ],
)
def test_um_pedido_que_nao_da_para_ler_derruba_a_faixa_alto(dados):
    with pytest.raises(FonteFora, match="formato inesperado"):
        _fonte(pedidos_abertos=lambda: [_proposta(PEDIDO_APAGAR, dados)]).pedidos()


def test_o_reagendar_sem_o_horario_novo_e_estranho():
    proposta = _proposta(PEDIDO_REAGENDAR, {"titulo": "X", "inicio": "2026-12-05"})
    with pytest.raises(FonteFora, match="formato inesperado"):
        _fonte(pedidos_abertos=lambda: [proposta]).pedidos()


def test_o_banco_que_falha_aparece_alto_e_o_log_so_leva_a_classe(caplog):
    def quebra():
        raise RuntimeError(f"o banco caiu com o código {SENTINELA}")

    with caplog.at_level(logging.ERROR), pytest.raises(FonteFora, match="não abriram"):
        _fonte(pedidos_abertos=quebra).pedidos()
    assert "RuntimeError" in caplog.text and not aparece(SENTINELA, caplog.text)


def test_o_titulo_sai_sem_controle_de_terminal():
    """O serviço da agenda já limpa o título ao ler; o painel limpa de novo o que está gravado (uma
    proposta antiga, ou de outro caminho)."""

    titulo = f"Dentista{chr(0x202E)}x{chr(0x9B)}"
    proposta = _proposta(PEDIDO_APAGAR, {"titulo": titulo, "inicio": "2026-12-05"})
    (lido,) = _fonte(pedidos_abertos=lambda: [proposta]).pedidos()
    assert lido.titulo == "Dentistax"


# --- mostrar --------------------------------------------------------------------------------------


def _pedido(ident="7", acao=PEDIDO_APAGAR, titulo="Dentista", para=""):
    return Pedido(ident, acao, titulo, "5/12 às 10:00", para, AGORA + timedelta(minutes=40))


def _faixa(pedidos):
    leitura = estado.Leitura(
        agenda=[], lembretes=[], casa=[], aparelho=estado.Fora("x"), voz="pronto", pedidos=pedidos
    )
    return estado.resumir(leitura, AGORA)


def test_sem_pedido_a_faixa_nao_aparece():
    assert "pedidos" not in tela.faixa(_faixa([]))


def test_a_falha_aparece_alta_nunca_como_nada():
    html = tela.faixa(_faixa(estado.Fora("os pedidos de aprovação não abriram")))
    assert 'class="pedidos"' in html and "data-alerta" in html
    assert "Fora do ar: os pedidos de aprovação não abriram" in html
    assert "Aprovar" not in html


def test_cada_pedido_diz_o_que_muda_e_ate_quando_vale():
    painel = _faixa(
        [
            _pedido("8", PEDIDO_REAGENDAR, "Treino", para="5/12 às 15:00"),
            _pedido("7", PEDIDO_APAGAR, "Dentista"),
        ]
    )
    assert [(i.id, i.texto, i.apoio) for i in painel.pedidos.itens] == [
        (
            "8",
            "Mudar o evento “Treino” de 5/12 às 10:00 para 5/12 às 15:00",
            "pedido de outra app · vale até 13:40",
        ),
        ("7", "Apagar o evento “Dentista” (5/12 às 10:00)", "pedido de outra app · vale até 13:40"),
    ]
    html = tela.faixa(painel)
    assert html.index('class="pedidos"') < html.index('class="resumo"')  # em cima dos resumos
    assert 'data-acao="aprovar" data-id="7"' in html and 'data-acao="recusar" data-id="7"' in html


def test_o_que_vence_antes_vem_primeiro():
    cedo = Pedido("1", PEDIDO_APAGAR, "A", "x", "", AGORA + timedelta(minutes=5))
    tarde = Pedido("2", PEDIDO_APAGAR, "B", "x", "", AGORA + timedelta(minutes=50))
    assert [i.id for i in _faixa([tarde, cedo]).pedidos.itens] == ["1", "2"]


def test_o_titulo_do_evento_e_o_id_saem_escapados():
    html = tela.faixa(_faixa([_pedido(ident='7" onclick="x', titulo=INJECAO)]))
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert 'onclick="x' not in html


# --- o código nunca sai do processo --------------------------------------------------------------


def test_o_codigo_nao_aparece_na_pagina_na_faixa_no_agora_nem_no_log(pedidos, caplog, capsys):
    _pedir_reagendar()
    _pedir_apagar()
    app = servidor.app(_fonte(), lambda: AGORA, demo=False)
    with caplog.at_level(logging.DEBUG):
        cliente = TestClient(app, base_url="http://127.0.0.1:8770")
        pagina = cliente.get("/").text.replace(app.state.ficha, "")
        respostas = [pagina, cliente.get("/faixa").text, cliente.get("/agora").text]
    assert pagina.count('data-acao="aprovar"') == 2
    for texto in [*respostas, caplog.text, *capsys.readouterr()]:
        assert not aparece(SENTINELA, texto)


def test_conferir_conta_os_pedidos_sem_mostrar_nada(pedidos):
    from lifeos.painel import terminal

    _pedir_apagar()
    dito: list[str] = []
    terminal.conferir(_fonte(), date(2026, 12, 4), dito.append)
    assert "pedidos: ok (1 esperando aprovação)" in dito
    assert "Dentista" not in "\n".join(dito) and not aparece(SENTINELA, dito)


# --- aprovar e recusar (o executor de verdade, o Google de dublê) ---------------------------------


@pytest.fixture()
def reais(pedidos, monkeypatch):
    """As ações de verdade do painel, com a agenda pronta sem login (o dublê) e o `viking.db` do
    teste. `pedidos` é o estado do Google de dublê."""
    from lifeos.painel import acoes

    monkeypatch.setattr(calendario_service, "get_calendar_service_sem_login", lambda: object())
    return acoes.de_verdade(None)


def _abertos_agora():
    return real.pedidos_do_mcp()


def test_aprovar_executa_o_pedido_uma_vez_so(reais, pedidos):
    from lifeos.painel.acoes import PEDIDO_FECHADO, AcaoRecusada

    _pedir_reagendar()
    (aberto,) = _abertos_agora()
    reais.aprovar(str(aberto.id))
    assert len(pedidos["patches"]) == 1
    assert pedidos["patches"][0][1]["start"]["dateTime"].startswith("2026-10-02T10:00")
    assert _abertos_agora() == []
    with pytest.raises(AcaoRecusada, match=re.escape(PEDIDO_FECHADO)):
        reais.aprovar(str(aberto.id))  # o segundo clique (outra aba, um repetido) não age
    assert len(pedidos["patches"]) == 1


def test_aprovar_um_apagar_apaga_e_o_registro_diz_que_veio_do_mcp(reais, pedidos):
    from lifeos import registro

    _pedir_apagar()
    (aberto,) = _abertos_agora()
    reais.aprovar(str(aberto.id))
    assert pedidos["apagados"] == ["abc"]
    (feita,) = registro.recentes(dias=1)
    assert (feita.operacao, feita.origem, feita.estado) == ("calendario.apagar", "mcp", "feita")


def test_recusar_fecha_so_aquele_pedido_e_nada_muda_na_agenda(reais, pedidos):
    _pedir_apagar()
    _pedir_reagendar()
    primeiro, segundo = _abertos_agora()
    reais.recusar(str(primeiro.id))
    assert [p.id for p in _abertos_agora()] == [segundo.id]
    assert pedidos["apagados"] == [] and pedidos["patches"] == []
    linha = confirmacao._STORE.mais_recente(PEDIDO_APAGAR, primeiro.codigo)
    assert linha.estado == "consumida"
    assert linha.resultado == {"feito": False, "motivo": "recusado no painel"}


@pytest.mark.parametrize("acao", ["aprovar", "recusar"])
def test_um_id_que_nao_esta_aberto_nao_chega_a_gastar_codigo(reais, pedidos, monkeypatch, acao):
    from lifeos.painel.acoes import PEDIDO_FECHADO, AcaoRecusada

    _pedir_apagar()
    (aberto,) = _abertos_agora()
    monkeypatch.setattr(
        confirmacao, "consumir", lambda *a, **k: pytest.fail("gastou um código sem pedido aberto")
    )
    with pytest.raises(AcaoRecusada, match=re.escape(PEDIDO_FECHADO)):
        getattr(reais, acao)(str(aberto.id + 1))
    assert len(_abertos_agora()) == 1


@pytest.mark.parametrize("acao", ["aprovar", "recusar"])
@pytest.mark.parametrize(
    ("tipo", "dados"),
    [("gmail.enviar", {"para": "x@exemplo"}), ("navegador.clique", {"url": "https://exemplo"})],
)
def test_o_id_de_uma_proposta_do_chat_aberta_e_recusado(
    reais, pedidos, monkeypatch, acao, tipo, dados
):
    """A revisão da D83: listar já não mostra as do chat, mas nada provava que aprovar e recusar
    também as recusam. Se o `_aberto` lesse todas as propostas abertas, isto cairia."""
    from lifeos.painel.acoes import PEDIDO_FECHADO, AcaoRecusada

    do_chat = confirmacao.propor(tipo, dados)
    monkeypatch.setattr(
        confirmacao, "consumir", lambda *a, **k: pytest.fail("gastou o código de uma do chat")
    )
    with pytest.raises(AcaoRecusada, match=re.escape(PEDIDO_FECHADO)):
        getattr(reais, acao)(str(do_chat.id))
    assert [p.id for p in confirmacao.abertas(tipo)] == [do_chat.id]


@pytest.mark.parametrize("acao", ["aprovar", "recusar"])
def test_um_tipo_novo_do_mcp_nao_cai_no_reagendar(acao):
    """Um tipo que um dia entre no MCP (fora do chat) apareceria em `pedidos_abertos`; o painel só
    sabe executar apagar e reagendar, e recusa o resto antes de tocar no código."""
    from lifeos.painel import acoes

    novo = SimpleNamespace(id=3, acao="calendario.convidar", codigo=SENTINELA)
    feitas = acoes.Reais(
        carregar=_sem_config,
        http=None,
        tasker=SimpleNamespace(executar=lambda *a: pytest.fail("concluiu")),
        registrar=lambda *a: pytest.fail("registrou"),
        pedidos_abertos=lambda: [novo],
        agenda_pronta=lambda: True,
        executar=lambda *a: pytest.fail("executou um tipo desconhecido"),
        recusar_proposta=lambda *a: pytest.fail("gastou o código de um tipo desconhecido"),
    )
    with pytest.raises(acoes.AcaoRecusada, match=re.escape(acoes.PEDIDO_FECHADO)):
        getattr(feitas, acao)("3")


def test_um_token_ilegivel_na_conferencia_nao_gasta_nada(reais, pedidos, monkeypatch, caplog):
    from lifeos.painel.acoes import AGENDA_SEM_LOGIN, AcaoRecusada

    def quebra():
        raise ValueError(f"token ilegível {SENTINELA}")

    monkeypatch.setattr(calendario_service, "get_calendar_service_sem_login", quebra)
    _pedir_apagar()
    (aberto,) = _abertos_agora()
    with caplog.at_level(logging.ERROR), pytest.raises(AcaoRecusada, match=AGENDA_SEM_LOGIN):
        reais.aprovar(str(aberto.id))
    assert pedidos["apagados"] == [] and len(_abertos_agora()) == 1
    assert "ValueError" in caplog.text and not aparece(SENTINELA, caplog.text)


def test_a_recusa_que_nao_anota_o_motivo_nao_diz_que_continua_aberto(reais, pedidos, monkeypatch):
    """Gasto o código, o pedido está fechado: dizer "continua aberto" ao dono seria falso."""

    def falha(*_a, **_k):
        raise OSError("disco")

    _pedir_apagar()
    (aberto,) = _abertos_agora()
    monkeypatch.setattr(confirmacao, "registrar", falha)
    reais.recusar(str(aberto.id))
    assert _abertos_agora() == [] and pedidos["apagados"] == []


@pytest.mark.parametrize("ident", ["", "1; drop", "-1", "1.0", " 1", "１", "1" * 25, 1, None])
@pytest.mark.parametrize("acao", ["aprovar", "recusar"])
def test_um_id_fora_do_formato_e_recusado_antes_de_ler_os_pedidos(acao, ident):
    from lifeos.painel import acoes

    feitas = acoes.Reais(
        carregar=_sem_config,
        http=None,
        tasker=SimpleNamespace(executar=lambda *a: pytest.fail("concluiu")),
        registrar=lambda *a: pytest.fail("registrou"),
        pedidos_abertos=lambda: pytest.fail("leu os pedidos com um id estranho"),
    )
    with pytest.raises(acoes.AcaoRecusada, match=acoes.PEDIDO_ESTRANHO):
        getattr(feitas, acao)(ident)


def test_sem_o_login_da_agenda_nada_e_feito_e_o_pedido_continua_aberto(reais, pedidos, monkeypatch):
    from lifeos.painel.acoes import AGENDA_SEM_LOGIN, AcaoRecusada

    monkeypatch.setattr(calendario_service, "get_calendar_service_sem_login", lambda: None)
    _pedir_apagar()
    (aberto,) = _abertos_agora()
    with pytest.raises(AcaoRecusada, match=AGENDA_SEM_LOGIN):
        reais.aprovar(str(aberto.id))
    assert pedidos["apagados"] == [] and len(_abertos_agora()) == 1  # o código não foi gasto


def test_o_evento_que_mudou_desde_o_pedido_nao_e_tocado(reais, pedidos):
    from lifeos.painel.acoes import EVENTO_MUDOU, AcaoRecusada

    _pedir_apagar()
    (aberto,) = _abertos_agora()
    pedidos["evento"]["summary"] = "Dentista (remarcado)"
    with pytest.raises(AcaoRecusada, match="mudou desde o pedido"):
        reais.aprovar(str(aberto.id))
    assert pedidos["apagados"] == [] and EVENTO_MUDOU


def test_o_google_que_some_no_meio_diz_nao_sei_se(reais, pedidos, caplog):
    from lifeos.painel.acoes import AGENDA_INCERTA, AcaoRecusada

    _pedir_apagar()
    (aberto,) = _abertos_agora()
    pedidos["erro_no_execute"] = TimeoutError(f"timed out {SENTINELA}")
    pedidos["aplicar_antes"] = True
    with caplog.at_level(logging.ERROR), pytest.raises(AcaoRecusada) as recusa:
        reais.aprovar(str(aberto.id))
    assert str(recusa.value) == AGENDA_INCERTA and recusa.value.incerta is True
    assert not aparece(SENTINELA, caplog.text) and "timed out" not in caplog.text


# --- a rota ---------------------------------------------------------------------------------------

HOST = "127.0.0.1:8770"


def _painel_com(fonte, feitas):
    aplicacao = servidor.app(fonte, lambda: AGORA, demo=False, acoes=feitas)
    return TestClient(aplicacao, base_url=f"http://{HOST}"), aplicacao.state.ficha


def _h(ficha):
    return {"origin": f"http://{HOST}", "content-type": "application/json", "x-viking-ficha": ficha}


def test_o_clique_aprova_pela_rota_e_a_faixa_seguinte_ja_nao_mostra(reais, pedidos):
    from lifeos.painel.cache import ComCache

    _pedir_reagendar()
    (aberto,) = _abertos_agora()
    fonte = ComCache(_fonte(), lambda a: "pronto")
    c, ficha = _painel_com(fonte, reais)
    assert 'data-acao="aprovar"' in c.get("/faixa").text
    r = c.post("/acao/pedido", json={"id": str(aberto.id), "aprovar": True}, headers=_h(ficha))
    assert (r.status_code, r.json()) == (200, {"ok": True})
    assert len(pedidos["patches"]) == 1
    assert 'data-acao="aprovar"' not in c.get("/faixa").text  # o cache dos pedidos foi esquecido
    assert not aparece(SENTINELA, r.text)


def test_o_clique_recusa_pela_rota(reais, pedidos):
    _pedir_apagar()
    (aberto,) = _abertos_agora()
    c, ficha = _painel_com(_fonte(), reais)
    r = c.post("/acao/pedido", json={"id": str(aberto.id), "aprovar": False}, headers=_h(ficha))
    assert (r.status_code, r.json()) == (200, {"ok": True})
    assert _abertos_agora() == [] and pedidos["apagados"] == []


@pytest.mark.parametrize(
    "corpo",
    [{"id": "1"}, {"id": "1", "aprovar": "true"}, {"id": "1", "aprovar": 1}, {"aprovar": True}],
)
def test_sem_o_sim_ou_nao_explicito_nada_e_decidido(reais, pedidos, corpo):
    _pedir_apagar()
    c, ficha = _painel_com(_fonte(), reais)
    r = c.post("/acao/pedido", json=corpo, headers=_h(ficha))
    assert r.status_code in (400, 409) and r.json()["ok"] is False
    assert len(_abertos_agora()) == 1


def test_a_recusa_volta_com_o_texto_fixo_e_sem_o_codigo(reais, pedidos):
    _pedir_apagar()
    (aberto,) = _abertos_agora()
    pedidos["evento"]["summary"] = "Outro"
    c, ficha = _painel_com(_fonte(), reais)
    r = c.post("/acao/pedido", json={"id": str(aberto.id), "aprovar": True}, headers=_h(ficha))
    assert r.status_code == 409
    assert r.json() == {"ok": False, "motivo": "o evento mudou desde o pedido; nada foi feito"}
