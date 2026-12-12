"""A fonte de verdade do painel (D77, P2), com dublês: o que ela lê, como cada falha aparece, e a
régua de que **nada em `painel/` escreve**.

A agenda e os lembretes entram como funções falsas (o painel só os chama); o HA e a ponte passam por
um HTTP falso que grava cada pedido. A medida com os dados do dono é o C5, depois da W1b.
"""

from __future__ import annotations

import ast
import logging
from datetime import UTC, date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from starlette.testclient import TestClient

from lifeos.calendar.service import Evento, FalhaDaApi, SemLogin
from lifeos.painel import config, estado, real, servidor
from lifeos.painel.cache import ComCache
from lifeos.painel.fonte import (
    VOZ_DESLIGADA,
    VOZ_LIGADA,
    VOZ_SEM_RESPOSTA,
    Aparelho,
    Compromisso,
    Dispositivo,
    FonteFora,
    Lembrete,
)
from lifeos.painel.real import Real
from lifeos.tasker import contrato
from lifeos.tasker.hoje import FormatoEstranho, Item

RAIZ = Path(__file__).resolve().parents[1]
PACOTE = RAIZ / "src" / "lifeos" / "painel"
SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 2, 14, 26, tzinfo=SP)
HOJE = AGORA.date()
HA_URL = "http://ha.casa-do-dono.exemplo:8123"
PONTE_URL = "https://ponte.casa-do-dono.exemplo:8765"
MARCA = "marca-falsa-do-ha"
SEGREDOS = (MARCA, "casa-do-dono", "projeto-secreto-123")


def cfg(**mudar) -> config.Config:
    dados = {
        "ha_url": HA_URL,
        "ha_token": MARCA,
        "entidades": [
            {"id": "light.sala", "nome": "Luz da sala"},
            {"id": "switch.aquecedor", "nome": "Aquecedor"},
        ],
        "ponte_url": PONTE_URL,
        "ponte_certificado": "/pasta/cert.pem",
    }
    dados.update(mudar)
    return config.montar(dados, Path("/pasta"))


class Resposta:
    def __init__(self, codigo=200, corpo=None):
        self.status_code = codigo
        self._corpo = corpo

    def json(self):
        return self._corpo


class Http:
    """Só `get`, e grava tudo. `estados`: o que o HA diz de cada id; `ponte`: uma `Resposta` ou
    uma exceção."""

    def __init__(self, estados=None, ponte=None, ha_fora=None):
        self.pedidos: list[tuple[str, dict]] = []
        self.estados = {"light.sala": "on", "switch.aquecedor": "off"} | (estados or {})
        self.ponte = ponte if ponte is not None else Resposta(401)
        self.ha_fora = ha_fora

    def get(self, url, **kw):
        self.pedidos.append((url, kw))
        if url.startswith(PONTE_URL):
            if isinstance(self.ponte, Exception):
                raise self.ponte
            return self.ponte
        if self.ha_fora is not None:
            raise self.ha_fora
        ident = url.rsplit("/", 1)[1]
        if ident not in self.estados:
            return Resposta(404)
        return Resposta(corpo={"state": self.estados[ident]})

    def enderecos(self):
        return [url for url, _ in self.pedidos]


def fonte(http=None, *, eventos=(), hoje=(), carregar=None) -> Real:
    def lista(valor):
        def pergunta(*_args):
            if isinstance(valor, Exception):
                raise valor
            return list(valor)

        return pergunta

    return Real(
        fuso=SP,
        eventos_do_dia=lista(eventos),
        hoje=lista(hoje) if hoje is not None else None,  # None: sem Tasker neste PC
        carregar=carregar or cfg,
        http=http or Http(),
    )


# --- a agenda ------------------------------------------------------------------------------------


def test_agenda_evento_com_hora_de_dia_inteiro_e_sem_fim():
    pedidos = []

    def eventos(dia):
        pedidos.append(dia)
        return [
            Evento("1", "Dentista", "2026-12-02T16:00:00-03:00", "2026-12-02T17:00:00-03:00"),
            Evento("2", "Aniversário", "2026-12-02", "2026-12-03", dia_inteiro=True),
            Evento("3", "Ligar", "2026-12-02T21:00:00+00:00", None),
        ]

    f = fonte()
    f._eventos_do_dia = eventos
    assert f.agenda(HOJE) == [
        Compromisso("Dentista", AGORA.replace(hour=16, minute=0), AGORA.replace(hour=17, minute=0)),
        Compromisso("Aniversário", datetime(2026, 12, 2, tzinfo=SP), dia_inteiro=True),
        Compromisso("Ligar", datetime(2026, 12, 2, 21, 0, tzinfo=UTC), None),
    ]
    assert pedidos == ["2026-12-02"]


def test_agenda_horario_sem_fuso_ganha_o_do_dono():
    (c,) = fonte(eventos=[Evento("1", "X", "2026-12-02T16:00:00", None)]).agenda(HOJE)
    assert c.inicio == AGORA.replace(hour=16, minute=0)


@pytest.mark.parametrize(
    "evento",
    [
        Evento("1", "Sem data", "sem data"),  # o que `_evento_de` põe quando o Google não manda
        Evento("1", "Dia torto", "02/12/2026", dia_inteiro=True),
        Evento("1", "Fim torto", "2026-12-02T16:00:00-03:00", "depois"),
    ],
)
def test_evento_ilegivel_derruba_a_secao_em_vez_de_sumir(evento):
    bom = Evento("0", "Bom", "2026-12-02T10:00:00-03:00", None)
    with pytest.raises(FonteFora) as erro:
        fonte(eventos=[bom, evento]).agenda(HOJE)
    assert str(erro.value) == real.AGENDA_ESTRANHA


@pytest.mark.parametrize(
    ("falha", "motivo"),
    [
        (SemLogin("falta o login"), real.AGENDA_SEM_LOGIN),
        (FalhaDaApi("HTTP 500 no projeto-secreto-123"), real.AGENDA_FORA),
        (RuntimeError("projeto-secreto-123 quebrou"), real.AGENDA_FORA),
    ],
)
def test_agenda_fora_tem_motivo_fixo_e_o_erro_cru_nao_vaza(falha, motivo, caplog):
    with caplog.at_level(logging.DEBUG), pytest.raises(FonteFora) as erro:
        fonte(eventos=falha).agenda(HOJE)
    assert str(erro.value) == motivo
    assert "projeto-secreto-123" not in caplog.text + str(erro.value)


def test_a_agenda_do_painel_nunca_abre_o_login(monkeypatch):
    """Ponta a ponta com o `calendar.service` de verdade: sem token salvo, `SemLogin`, e o login
    interativo (`get_calendar_service`) não é chamado."""
    from lifeos.calendar import service

    def login_aberto():
        raise AssertionError("o painel abriu o login do Google")

    monkeypatch.setattr(service, "get_calendar_service", login_aberto)
    monkeypatch.setattr(service, "get_calendar_service_sem_login", lambda: None)
    f = fonte()
    f._eventos_do_dia = lambda dia: service.por_data(dia, sem_login=True)
    with pytest.raises(FonteFora) as erro:
        f.agenda(HOJE)
    assert str(erro.value) == real.AGENDA_SEM_LOGIN


def test_por_data_sem_login_lista_com_o_token_salvo(calendario, monkeypatch):
    from lifeos.calendar import service

    calendario["itens"] = [
        {"id": "1", "summary": "Dentista", "start": {"dateTime": "2026-12-02T16:00:00-03:00"}}
    ]
    salvo = service.get_calendar_service()  # o dublê do `calendario`
    monkeypatch.setattr(service, "get_calendar_service_sem_login", lambda: salvo)
    monkeypatch.setattr(service, "get_calendar_service", lambda: pytest.fail("abriu o login"))
    (evento,) = service.por_data("2026-12-02", sem_login=True)
    assert evento.titulo == "Dentista"


# --- os lembretes --------------------------------------------------------------------------------


UUID = "92866189-101f-488a-a2ef-dd59bb392dbf"


def test_lembretes_sao_o_hoje_do_tasker_limpo_de_controles():
    itens = [
        Item("Pagar a luz\x1b[31m", "atrasado", "sex 11/12 9h · Rotina", UUID),
        Item("Trocar o filtro", "hoje_sem_hora", "hoje · Rotina", UUID),
    ]
    assert fonte(hoje=itens).lembretes() == [
        Lembrete("Pagar a luz[31m", "atrasado", "sex 11/12 9h · Rotina", id=UUID),
        Lembrete("Trocar o filtro", "hoje_sem_hora", "hoje · Rotina", id=UUID),
    ]


def test_lembretes_sem_tasker_neste_pc_dizem_isso():
    with pytest.raises(FonteFora) as erro:
        fonte(hoje=None).lembretes()
    assert str(erro.value) == real.TASKER_AUSENTE


@pytest.mark.parametrize(
    ("falha", "motivo"),
    [
        (RuntimeError("o processo caiu: projeto-secreto-123"), real.TASKER_FORA),
        (FormatoEstranho("a linha 3"), real.TASKER_ESTRANHO),
    ],
)
def test_lembretes_fora_tem_motivo_fixo_e_o_erro_cru_nao_vaza(caplog, falha, motivo):
    with caplog.at_level(logging.DEBUG), pytest.raises(FonteFora) as erro:
        fonte(hoje=falha).lembretes()
    assert str(erro.value) == motivo
    assert "projeto-secreto-123" not in caplog.text


# --- a casa --------------------------------------------------------------------------------------


def test_casa_le_so_os_da_lista_um_por_pedido_na_ordem_do_dono():
    http = Http(estados={"switch.aquecedor": "unavailable", "light.cozinha": "on"})
    assert fonte(http).casa() == [
        Dispositivo("Luz da sala", True, id="light.sala"),
        Dispositivo("Aquecedor", None, id="switch.aquecedor"),
    ]
    assert http.enderecos() == [
        f"{HA_URL}/api/states/light.sala",
        f"{HA_URL}/api/states/switch.aquecedor",
    ]


def test_o_interruptor_da_voz_marcado_na_lista_nao_aparece_na_casa():
    """Ele é do resumo Aparelho (medido ao vivo em 2026-12-04: aparecia nos dois)."""
    com_a_voz = cfg(
        entidades=[
            {"id": "input_boolean.viking_voz", "nome": "Viking voz"},
            {"id": "light.sala", "nome": "Luz da sala"},
        ]
    )
    http = Http(estados={"light.sala": "off", "input_boolean.viking_voz": "on"})
    assert fonte(http, carregar=lambda: com_a_voz).casa() == [
        Dispositivo("Luz da sala", False, id="light.sala")
    ]
    assert http.enderecos() == [f"{HA_URL}/api/states/light.sala"]


def test_o_servidor_do_painel_nunca_le_a_lista_inteira_do_ha():
    """`/api/states` sem id traz a casa toda: só o `--preparar` a lê. Todas as perguntas da fonte,
    juntas, só pedem os ids da lista, o interruptor e a saúde da ponte."""
    http = Http(estados={"input_boolean.viking_voz": "on"})
    f = fonte(http)
    f.casa(), f.aparelho(), f.voz()
    assert set(http.enderecos()) == {
        f"{HA_URL}/api/states/light.sala",
        f"{HA_URL}/api/states/switch.aquecedor",
        f"{HA_URL}/api/states/input_boolean.viking_voz",
        f"{PONTE_URL}/saude",
    }


def test_casa_com_a_lista_vazia_e_lista_vazia_e_o_estado_diz_alto():
    http = Http()
    casa = fonte(http, carregar=lambda: cfg(entidades=[])).casa()
    assert casa == [] and http.pedidos == []
    leitura = estado.Leitura([], [], casa, Aparelho("Estúdio", ponte=True), "pronto")
    (resumo,) = [r for r in estado.resumir(leitura, AGORA).resumos if r.chave == "casa"]
    assert resumo.alerta is True and resumo.linha == "Sem aparelhos"


def test_casa_com_o_ha_fora_para_no_primeiro_e_diz_o_motivo_fixo(caplog):
    http = Http(ha_fora=ConnectionError(f"{HA_URL} recusou {MARCA}"))
    with caplog.at_level(logging.DEBUG), pytest.raises(FonteFora) as erro:
        fonte(http).casa()
    assert str(erro.value) == "o Home Assistant não respondeu"
    assert len(http.pedidos) == 1  # não espera 3 s por aparelho
    for segredo in SEGREDOS:
        assert segredo not in caplog.text + str(erro.value)


@pytest.mark.parametrize(
    ("falha", "motivo"),
    [
        (
            config.SemConfig("falta /home/dono/.config/viking-painel/painel.json"),
            real.FALTA_PREPARAR,
        ),
        (config.ConfigInsegura("/home/dono/... está com permissão 0o644"), real.PASTA_RECUSADA),
    ],
)
def test_sem_a_pasta_a_casa_e_o_aparelho_dizem_o_comando(falha, motivo):
    def carregar():
        raise falha

    http = Http()
    for pergunta in (fonte(http, carregar=carregar).casa, fonte(http, carregar=carregar).aparelho):
        with pytest.raises(FonteFora) as erro:
            pergunta()
        assert str(erro.value) == motivo
    assert http.pedidos == []
    assert "viking painel --" in motivo and "/home" not in motivo


# --- o aparelho e a voz --------------------------------------------------------------------------


@pytest.mark.parametrize("resposta", [Resposta(401), Resposta(200), Resposta(500)])
def test_qualquer_resposta_da_ponte_prova_que_ela_esta_de_pe_e_o_painel_nao_manda_token(resposta):
    http = Http(estados={"input_boolean.viking_voz": "on"}, ponte=resposta)
    assert fonte(http).aparelho() == Aparelho("Estúdio", ponte=True, interruptor=VOZ_LIGADA)
    ((url, kw),) = [p for p in http.pedidos if p[0].startswith(PONTE_URL)]
    assert url == f"{PONTE_URL}/saude"
    assert "headers" not in kw  # nem o token do HA, nem o do aparelho
    assert kw["verify"] == "/pasta/cert.pem"  # o TLS conferido contra o certificado dela
    assert kw["allow_redirects"] is False and kw["timeout"] == real.PRAZO_DA_PONTE_S


def test_sem_certificado_proprio_a_ponte_e_conferida_pelas_cas_do_sistema_nunca_sem_conferir():
    http = Http()
    fonte(http, carregar=lambda: cfg(ponte_certificado="")).aparelho()
    ((_, kw),) = [p for p in http.pedidos if p[0].startswith(PONTE_URL)]
    assert kw["verify"] is True


@pytest.mark.parametrize(
    ("estados", "ponte", "ha_fora", "esperado", "voz"),
    [
        ({"input_boolean.viking_voz": "on"}, None, None, (True, VOZ_LIGADA), "pronto"),
        ({"input_boolean.viking_voz": "off"}, None, None, (True, VOZ_DESLIGADA), "desligado"),
        ({"input_boolean.viking_voz": "on"}, OSError("x"), None, (False, VOZ_LIGADA), "desligado"),
        (
            {"input_boolean.viking_voz": "off"},
            OSError("x"),
            None,
            (False, VOZ_DESLIGADA),
            "desligado",
        ),
        ({"input_boolean.viking_voz": "unavailable"}, None, None, (True, VOZ_SEM_RESPOSTA), None),
        ({}, None, None, (True, VOZ_SEM_RESPOSTA), None),  # o interruptor não existe no HA
        ({}, None, OSError("x"), (True, VOZ_SEM_RESPOSTA), None),  # o HA fora, a ponte de pé
        ({}, OSError("x"), OSError("x"), (False, VOZ_SEM_RESPOSTA), "desligado"),
    ],
)
def test_aparelho_e_voz_antes_da_p3(estados, ponte, ha_fora, esperado, voz):
    http = Http(estados=estados, ponte=ponte, ha_fora=ha_fora)
    aparelho = fonte(http).aparelho()
    assert (aparelho.ponte, aparelho.interruptor) == esperado
    if voz is None:  # não sabe: "Sem sinal da voz", nunca "Pronto"
        with pytest.raises(FonteFora):
            real.voz_de(aparelho)
        assert estado.esfera(estado.ler_voz(fonte(http))) == ("desligado", estado.SEM_SINAL)
    else:
        assert real.voz_de(aparelho) == voz


@pytest.mark.parametrize("ponte", [True, False])
@pytest.mark.parametrize("interruptor", ["", VOZ_LIGADA, VOZ_DESLIGADA, VOZ_SEM_RESPOSTA, "outro"])
def test_a_voz_antes_da_p3_nunca_inventa_que_ouve_pensa_ou_fala(ponte, interruptor):
    try:
        voz = real.voz_de(Aparelho("Estúdio", ponte=ponte, interruptor=interruptor))
    except FonteFora:
        return
    assert voz in ("pronto", "desligado")
    assert (voz == "pronto") == (ponte and interruptor == VOZ_LIGADA)


def test_aparelho_sem_o_endereco_da_ponte_diz_o_comando():
    with pytest.raises(FonteFora) as erro:
        fonte(carregar=lambda: cfg(ponte_url="")).aparelho()
    assert str(erro.value) == real.FALTA_A_PONTE


@pytest.mark.parametrize(
    ("aparelho", "linha", "apoio", "alerta", "itens"),
    [
        (
            Aparelho("Estúdio", ponte=True, interruptor=VOZ_LIGADA),
            "Estúdio ligado",
            "a ponte respondeu",
            False,
            [("Ponte de casa", "respondeu", False), ("Interruptor da voz", "ligada", False)],
        ),
        (
            Aparelho("Estúdio", ponte=True, interruptor=VOZ_DESLIGADA),
            "Voz desligada",
            "o interruptor da voz está desligado",
            False,
            [("Ponte de casa", "respondeu", False), ("Interruptor da voz", "desligada", False)],
        ),
        (
            Aparelho("Estúdio", ponte=True, interruptor=VOZ_SEM_RESPOSTA),
            "Estúdio ligado",
            "sem resposta do interruptor da voz",
            True,
            [("Ponte de casa", "respondeu", False), ("Interruptor da voz", "sem resposta", True)],
        ),
        (
            Aparelho("Estúdio", ponte=False, interruptor=VOZ_LIGADA),
            "Estúdio sem resposta",
            "a ponte de casa não respondeu",
            True,
            [("Ponte de casa", "não respondeu", True), ("Interruptor da voz", "ligada", False)],
        ),
    ],
)
def test_o_resumo_do_aparelho_com_o_interruptor(aparelho, linha, apoio, alerta, itens):
    leitura = estado.Leitura([], [], [], aparelho, "pronto")
    (r,) = [r for r in estado.resumir(leitura, AGORA).resumos if r.chave == "aparelho"]
    assert (r.linha, r.apoio, r.alerta) == (linha, apoio, alerta)
    assert [(i.texto, i.apoio, i.alerta) for i in r.itens] == itens


# --- a tela com a fonte de verdade ---------------------------------------------------------------


def _pagina(f) -> str:
    aplicacao = servidor.app(ComCache(f, real.voz_de), lambda: AGORA, demo=False)
    with TestClient(aplicacao, base_url="http://127.0.0.1:8770") as c:
        resposta = c.get("/")
        assert resposta.status_code == 200
        assert c.get("/agora").json()["voz"] in ("pronto", "desligado")
        return resposta.text


def test_num_pc_sem_segredo_as_quatro_secoes_aparecem_fora_do_ar_cada_uma_com_o_seu_motivo():
    def sem_pasta():
        raise config.SemConfig("falta o arquivo")

    html = _pagina(fonte(eventos=SemLogin("x"), hoje=None, carregar=sem_pasta))
    assert html.count("Fora do ar") == 4
    assert html.count("data-alerta") == 4
    for motivo in (real.AGENDA_SEM_LOGIN, real.TASKER_AUSENTE, real.FALTA_PREPARAR):
        assert motivo in html
    assert "demonstração" not in html
    assert 'data-voz="desligado"' in html and "Sem sinal da voz" in html


def test_com_tudo_respondendo_a_pagina_mostra_os_dados_e_nenhum_segredo(caplog):
    http = Http(estados={"input_boolean.viking_voz": "on"})
    f = fonte(
        http,
        eventos=[Evento("1", "Dentista", "2026-12-02T16:00:00-03:00", None)],
        hoje=[Item("Comprar pilhas", "hoje", "hoje 18h · Rotina", UUID)],
    )
    with caplog.at_level(logging.DEBUG):
        html = _pagina(f)
    for texto in ("16:00 Dentista", "Comprar pilhas", "Luz da sala", "Interruptor da voz"):
        assert texto in html
    assert "Fora do ar" not in html and 'data-voz="pronto"' in html
    for segredo in SEGREDOS:
        assert segredo not in html + caplog.text


# --- em `painel/`, só o `acoes.py` escreve (D81) ---------------------------------------------------

ESCRITAS = {"post", "put", "patch", "delete", "request", "send", "urlopen"}
PROIBIDOS = {
    "criar_lembrete",
    "concluir_lembrete",
    "concluir",
    "criar",
    "criar_dia_inteiro",
    "apagar",
    "reagendar",
    "enviar",
    "arquivar",
    "pedir_mudanca",
    "executar_aprovado",
    "consumir",  # gastar um código de aprovação (D83: só o recusar do `acoes.py`)
    "turno_de_chat",
    "disponiveis",  # a lista inteira do HA: só o `terminal.py` (o `--preparar`)
    "executar",  # a fachada do Tasker (T1c): escrever nele é só do `acoes.py`
}
# As escritas do Tasker (T1c, D90), pelo nome que o modelo vê e pelo do Tasker: um texto destes no
# código de um módulo do painel é uma chamada que escreve.
ESCRITAS_DO_TASKER = {
    nome for chave, f in contrato.FERRAMENTAS.items() if f.escreve for nome in (chave, f.no_tasker)
}


def _usos(arquivo: Path) -> set[str]:
    """Os atributos usados (`x.post`, chamados ou não) e os nomes soltos (`concluir`, importado ou
    chamado). Um verbo HTTP só conta como atributo: `send` e `request` soltos são do ASGI."""
    usos = set()
    for no in ast.walk(ast.parse(arquivo.read_text())):
        if isinstance(no, ast.Attribute):
            usos.add(no.attr)
        elif isinstance(no, ast.Name) and no.id in PROIBIDOS:
            usos.add(no.id)
        elif isinstance(no, ast.alias) and no.name.rsplit(".", 1)[-1] in PROIBIDOS:
            usos.add(no.name.rsplit(".", 1)[-1])
        elif isinstance(no, ast.Constant) and no.value in ESCRITAS_DO_TASKER:
            usos.add(str(no.value))
    return usos


# O que o `acoes.py` pode usar: o `post` do HA e concluir um lembrete (D81); executar um pedido do
# MCP aprovado e gastar o código de um recusado (D83). Nada mais.
DO_ACOES = {"post", "concluir", "concluir_lembrete", "executar", "executar_aprovado", "consumir"}


def test_no_pacote_do_painel_so_o_acoes_escreve_e_so_as_duas_coisas():
    """D77 e D81: fora do `acoes.py`, nenhum módulo do painel usa um verbo HTTP que escreve nem uma
    função do Viking que cria, conclui, apaga ou envia. O `acoes.py` só tem o `post` (o HA) e o
    concluir. O servidor só chega a elas pelo `Acoes`. Lido do código, módulo por módulo."""
    arquivos = sorted(PACOTE.glob("*.py"))
    assert {a.name for a in arquivos} >= {
        "real.py",
        "ha.py",
        "cache.py",
        "servidor.py",
        "terminal.py",
        "acoes.py",
    }
    for arquivo in arquivos:
        livres = {"disponiveis"} if arquivo.name in ("terminal.py", "ha.py") else set()
        if arquivo.name == "acoes.py":
            livres = DO_ACOES
        elif arquivo.name in ("servidor.py", "demo.py"):
            livres = {"concluir"}  # o método do protocolo `Acoes`, nunca o da nuvem
        achados = _usos(arquivo) & ((ESCRITAS | PROIBIDOS | ESCRITAS_DO_TASKER) - livres)
        assert not achados, f"{arquivo.name} usa {sorted(achados)}"


def test_a_regua_de_escrita_pega_o_que_procura(tmp_path):
    """O teste do teste: um `post`, um `concluir` importado e a lista inteira do HA são achados."""
    ruim = tmp_path / "ruim.py"
    ruim.write_text(
        "from lifeos.reminders.service import concluir\n"
        "def f(http, ha, tasker, sessao):\n    http.post('x')\n"
        "    tasker.executar('adiar_lembrete', {})\n    sessao.chamar('criar_lembrete', {})\n"
        "    return ha.disponiveis()\n"
    )
    assert _usos(ruim) & (ESCRITAS | PROIBIDOS | ESCRITAS_DO_TASKER) == {
        "post",
        "concluir",
        "disponiveis",
        "executar",
        "adiar_lembrete",
        "criar_lembrete",
    }


def test_de_verdade_liga_a_agenda_sem_login_e_o_hoje_do_tasker(monkeypatch):
    """A fábrica usa o caminho que não abre o login e o `hoje` da sessão do Tasker."""
    from lifeos.calendar import service
    from lifeos.tasker.sessao import Resposta

    visto = {}
    monkeypatch.setattr(service, "por_data", lambda dia, **kw: visto.update(dia=dia, **kw) or [])

    class Sessao:
        def chamar(self, nome, argumentos):
            visto.update(tasker=(nome, argumentos))
            return Resposta(
                f"Hoje é sábado, 12/12/2026.\nHOJE\n- Pilhas · hoje 18h [{UUID}]", False
            )

    f = real.de_verdade(SP, Sessao())
    assert f.agenda(date(2026, 12, 2)) == []
    assert f.lembretes() == [Lembrete("Pilhas", "hoje", "hoje 18h", id=UUID)]
    assert visto == {"dia": "2026-12-02", "sem_login": True, "tasker": ("hoje", {})}
    with pytest.raises(FonteFora, match=real.TASKER_AUSENTE):
        real.de_verdade(SP, None).lembretes()
