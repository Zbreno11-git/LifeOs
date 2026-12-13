"""A ponte de casa da voz do estúdio (Sessão H1, D70), sem rede, sem HA e sem alto-falante.

O HA, o motor e o `aplay` são dublês que anotam o que receberam. A credencial é a de verdade: a
chave gerada por `terminal.gerar` assina a asserção que o `google-auth` mandaria ao Google, e o
certificado que ela gera passa no `casa-chave` do VPS (`scripts/nuvem.py`).

As perguntas: com o interruptor desligado ou o HA fora, alguma coisa sai para a nuvem? O que o HA
reconhece chega ao Viking? O código de aprovação chega ao alto-falante ou ao TTS? Dois toques fora
da janela aprovam? Um token errado chega à ponte? A pasta aberta para outros usuários é aceita?
"""

import ast
import datetime as dt
import importlib.util
import json
import stat
import sys
import threading
from pathlib import Path

import pytest

pytest.importorskip("starlette")
from cryptography import x509
from google.auth import jwt
from google.oauth2 import service_account
from starlette.testclient import TestClient

from lifeos.casa import config, ponte, remoto, servidor, som, terminal

_EM_WSL = som.em_wsl  # a de verdade, antes de a fixação `_fora_do_wsl` a trocar
from lifeos.casa.ha import HA, Interruptor, RespostaDoHA

CODIGO = "6284"
CONTA = "viking-casa@viking-teste.iam.gserviceaccount.com"
URL = "https://motor-123.southamerica-east1.run.app"
WAV = b"RIFF....WAVEfmt "  # a ponte não abre o áudio: quem confere é o motor


# --- dublês --------------------------------------------------------------------------------------


class _HA:
    def __init__(self, *, ligado=True, reconhece=None):
        self.interruptor = Interruptor(ligado, "" if ligado else "o interruptor está desligado")
        self.reconhece = reconhece or {}
        self.ouviu: list[str] = []

    def ligado(self):
        return self.interruptor

    def conversar(self, texto):
        self.ouviu.append(texto)
        return self.reconhece.get(texto)


class _Motor:
    def __init__(self, ouvido="o que tenho amanhã?", respostas=()):
        self.ouvido = ouvido
        self.respostas = list(respostas)
        self.pedidos: list[dict] = []
        self.falas: list[str] = []
        self.inteiros: list[bool] = []
        self.falha_ao_falar: BaseException | None = None
        self.ouvidos = 0

    def ouvir(self, _wav):
        self.ouvidos += 1
        return self.ouvido

    def responder(self, pedido):
        self.pedidos.append(json.loads(json.dumps(pedido)))  # a foto do pedido naquele momento
        passo = self.respostas.pop(0)
        if isinstance(passo, BaseException):
            raise passo
        return passo

    def falar(self, texto, *, inteiro=False):
        self.falas.append(texto)
        self.inteiros.append(inteiro)
        if self.falha_ao_falar is not None and inteiro:
            raise self.falha_ao_falar
        yield texto.encode()


class _Relogio:
    def __init__(self):
        self.agora = 1000.0

    def __call__(self):
        return self.agora


def _resposta(texto="Amanhã você tem dentista às três.", **extra):
    return {
        "resposta": texto,
        "ao_dono": [],
        "aprovacao": [],
        "historico": [{"role": "user"}],
        "nota": "",
        "erro": "",
        "aviso": "",
    } | extra


def _ponte(motor, ha, relogio=None):
    tocados: list[bytes] = []

    def tocar(pedacos):
        dado = b"".join(pedacos)
        tocados.append(dado)
        return len(dado)

    return ponte.Ponte(motor, ha, tocar, relogio or _Relogio()), tocados


# --- o caminho de uma fala -------------------------------------------------------------------------


def test_interruptor_desligado_nada_sai_para_a_nuvem():
    ha = _HA(ligado=False)
    motor = _Motor()
    p, tocados = _ponte(motor, ha)
    assert p.falou(WAV).estado == "desligado"
    assert p.tocou_duas_vezes().estado == "desligado"
    assert motor.ouvidos == 0 and motor.pedidos == [] and motor.falas == [] and tocados == []


def test_o_que_o_ha_reconhece_nao_chega_ao_viking():
    ha = _HA(reconhece={"liga a luz do estúdio": RespostaDoHA("Ligado", fez=True)})
    motor = _Motor(ouvido="liga a luz do estúdio")
    p, tocados = _ponte(motor, ha)
    resultado = p.falou(WAV)
    assert (resultado.estado, resultado.origem) == ("ok", "ha")
    assert motor.pedidos == [] and motor.falas == ["Ligado"] and tocados == [b"Ligado"]


def test_o_que_o_ha_nao_reconhece_vai_ao_viking():
    ha = _HA()
    motor = _Motor(respostas=[_resposta()])
    p, tocados = _ponte(motor, ha)
    resultado = p.falou(WAV)
    assert (resultado.estado, resultado.origem) == ("ok", "viking")
    (pedido,) = motor.pedidos
    assert pedido["mensagem"] == "o que tenho amanhã?" and pedido["numero"] == 1
    assert "interativo" not in pedido  # o canal decide no motor, não o corpo
    assert ha.ouviu == ["o que tenho amanhã?"]
    assert tocados == [b"Amanh\xc3\xa3 voc\xc3\xaa tem dentista \xc3\xa0s tr\xc3\xaas."]


def test_o_chamamento_que_a_transcricao_erra_nao_tira_a_fala_do_ha():
    # Medido em 2026-11-30: a transcrição escreveu "Vicky" no lugar de "Viking", e o HA, que casa a
    # frase inteira, devolveu "não entendi"; a frase foi ao Viking, que não alcança a casa.
    ha = _HA(reconhece={"acende as luzes de Natal.": RespostaDoHA("Ligado", fez=True)})
    motor = _Motor(ouvido="Vicky, acende as luzes de Natal.")
    p, tocados = _ponte(motor, ha)
    resultado = p.falou(WAV)
    assert (resultado.estado, resultado.origem) == ("ok", "ha")
    assert ha.ouviu == ["Vicky, acende as luzes de Natal.", "acende as luzes de Natal."]
    assert motor.pedidos == [] and tocados == [b"Ligado"]


def test_sem_o_chamamento_o_ha_tambem_nao_entende_e_o_viking_recebe_a_fala_inteira():
    ha = _HA()
    motor = _Motor(ouvido="Ô Vicky, que horas são?", respostas=[_resposta()])
    p, _ = _ponte(motor, ha)
    assert p.falou(WAV).origem == "viking"
    assert ha.ouviu == ["Ô Vicky, que horas são?", "que horas são?"]
    (pedido,) = motor.pedidos
    assert pedido["mensagem"] == "Ô Vicky, que horas são?"


def test_sem_chamamento_o_ha_e_perguntado_uma_vez_so():
    ha = _HA()
    motor = _Motor(ouvido="acende as luzes de Natal", respostas=[_resposta()])
    p, _ = _ponte(motor, ha)
    p.falou(WAV)
    assert ha.ouviu == ["acende as luzes de Natal"]


@pytest.mark.parametrize(
    ("texto", "resto"),
    [
        ("Vicky, acende as luzes de Natal.", "acende as luzes de Natal."),
        ("Ô Viking, apaga a árvore", "apaga a árvore"),
        ("Viking! Liga a tomada", "Liga a tomada"),
        ("acende as luzes de Natal.", ""),
        ("Vicky,", ""),
        ("Vicky, ", ""),
        ("Eu acho que, liga a luz", ""),  # mais de duas palavras antes da vírgula não é chamamento
        ("3, 2, 1", ""),
    ],
)
def test_o_que_conta_como_chamamento(texto, resto):
    assert ponte.sem_chamamento(texto) == resto


def test_sem_fala_nada_vai_ao_turno():
    motor = _Motor(ouvido="   ")
    p, _ = _ponte(motor, _HA())
    assert p.falou(WAV).estado == "vazio" and motor.pedidos == []


def test_a_conversa_continua_e_zera_depois_de_parada():
    relogio = _Relogio()
    segunda = _resposta("Ok.", historico=[{"role": "user"}, {"role": "model"}], nota="n1")
    motor = _Motor(respostas=[_resposta(nota="n0"), segunda, _resposta()])
    p, _ = _ponte(motor, _HA(), relogio)
    p.falou(WAV)
    relogio.agora += 60
    p.falou(WAV)
    relogio.agora += ponte.INATIVA_S + 1
    p.falou(WAV)
    primeiro, segundo, terceiro = motor.pedidos
    assert segundo["sessao"] == primeiro["sessao"] and segundo["numero"] == 2
    assert segundo["historico"] == [{"role": "user"}] and segundo["nota"] == "n0"
    assert terceiro["sessao"] != primeiro["sessao"] and terceiro["numero"] == 1
    assert terceiro["historico"] == [] and terceiro["nota"] == ""


def test_erro_do_motor_vira_estado_e_nao_quebra():
    motor = _Motor(respostas=[remoto.ErroDoMotor("o turno: HTTP 500", status=500)])
    p, tocados = _ponte(motor, _HA())
    assert p.falou(WAV).estado == "erro" and tocados == []


def test_uma_fala_por_vez():
    p, _ = _ponte(_Motor(respostas=[_resposta()]), _HA())
    p._uma_por_vez.acquire()
    try:
        with pytest.raises(ponte.Ocupada):
            p.falou(WAV)
    finally:
        p._uma_por_vez.release()


# --- a aprovação pelos dois toques ------------------------------------------------------------


_PREVIA = (
    "─" * 30
    + "\nPara: ana@example.org\nAmanhã às 12h?\nPara confirmar, toque duas vezes no botão do "
    + "aparelho.\n"
    + "─" * 30
)


# --- os tempos de cada etapa (V1, D86) -------------------------------------------------------------


class _Cronometro:
    """Cada leitura anda 10 ms: as etapas saem com números certos, sem relógio de verdade."""

    def __init__(self):
        self.agora = 0.0

    def __call__(self):
        self.agora += 0.010
        return self.agora


def _tempos(caplog):
    linhas = [r.getMessage() for r in caplog.records if r.getMessage().startswith("tempos: ")]
    assert len(linhas) == 1, linhas
    _, estado, origem, por, *etapas = linhas[0].split(" ")
    assert por == "botao"
    return estado, origem, {nome: int(ms) for nome, ms in (e.split("=") for e in etapas)}


def test_os_tempos_de_uma_fala_do_viking_vao_ao_log_sem_o_texto(caplog):
    motor = _Motor(ouvido="SENTINELA-OUVIDO", respostas=[_resposta("SENTINELA-RESPOSTA")])
    p, _ = _ponte(motor, _HA())
    p.cronometro = _Cronometro()
    with caplog.at_level("INFO", logger="viking.casa"):
        assert p.falou(b"wav").estado == "ok"
    estado, origem, etapas = _tempos(caplog)
    assert (estado, origem) == ("ok", "viking")
    assert list(etapas) == ["interruptor", "ouvir", "ha", "turno", "fala_inicio", "fala", "total"]
    # duas leituras do cronômetro por etapa: 10 ms cada; a fala e o total contêm as de dentro
    assert etapas["interruptor"] == etapas["ouvir"] == etapas["ha"] == etapas["turno"] == 10
    assert etapas["fala_inicio"] == 10
    assert etapas["fala"] == 30
    assert etapas["total"] == 130
    assert "SENTINELA" not in caplog.text


def test_a_mesma_etapa_duas_vezes_soma_e_o_primeiro_audio_marca_uma_vez_so(caplog):
    class _EmDois(_Motor):
        def falar(self, texto, *, inteiro=False):
            yield b"um"
            yield b"dois"

    p, tocados = _ponte(_EmDois(respostas=[_resposta()]), _HA())
    p.cronometro = _Cronometro()
    with caplog.at_level("INFO", logger="viking.casa"):
        p.falou(b"wav")
    _, _, etapas = _tempos(caplog)
    assert tocados == [b"umdois"]
    assert etapas["fala_inicio"] == 10  # o segundo pedaço não a remarca
    assert etapas["fala"] == 30

    p.tempos = {}
    for _ in range(2):
        with p._etapa("repetida"):
            pass
    assert p.tempos == {"repetida": 20}


def test_o_que_o_ha_faz_nao_tem_turno_nos_tempos_e_as_duas_perguntas_somam(caplog):
    ha = _HA(reconhece={"acende a luz": RespostaDoHA("Acendi.", True)})
    p, _ = _ponte(_Motor(ouvido="Vicky, acende a luz"), ha)
    p.cronometro = _Cronometro()
    with caplog.at_level("INFO", logger="viking.casa"):
        assert p.falou(b"wav").origem == "ha"
    estado, origem, etapas = _tempos(caplog)
    assert (estado, origem) == ("ok", "ha")
    assert "turno" not in etapas
    assert ha.ouviu == ["Vicky, acende a luz", "acende a luz"]
    assert etapas["ha"] == 10  # uma etapa só, com as duas idas dentro


def test_desligado_e_o_erro_tambem_deixam_os_tempos(caplog):
    p, _ = _ponte(_Motor(), _HA(ligado=False))
    with caplog.at_level("INFO", logger="viking.casa"):
        assert p.falou(b"wav").estado == "desligado"
    estado, origem, etapas = _tempos(caplog)
    assert (estado, origem) == ("desligado", "-")
    assert list(etapas) == ["interruptor", "total"]

    caplog.clear()
    motor = _Motor(respostas=[remoto.ErroDoMotor("SENTINELA-ERRO", status=503)])
    p, _ = _ponte(motor, _HA())
    with caplog.at_level("INFO", logger="viking.casa"):
        assert p.falou(b"wav").estado == "erro"
    estado, _, etapas = _tempos(caplog)
    assert estado == "erro"
    assert "turno" in etapas and "fala" not in etapas
    assert "SENTINELA" not in caplog.text


def test_uma_falha_que_nao_e_do_motor_nem_do_som_deixa_os_tempos_e_sobe(caplog):
    class _Quebra(_Motor):
        def ouvir(self, _wav):
            raise ValueError("SENTINELA-QUEBRA")

    p, _ = _ponte(_Quebra(), _HA())
    with caplog.at_level("INFO", logger="viking.casa"), pytest.raises(ValueError):
        p.falou(b"wav")
    estado, _, etapas = _tempos(caplog)
    assert estado == "falhou" and "ouvir" in etapas and "total" in etapas
    assert "SENTINELA" not in caplog.text
    assert p._uma_por_vez.acquire(blocking=False)  # a vez foi devolvida


def _com_aprovacao(texto="Li o e-mail; toque duas vezes para enviar."):
    return _resposta(
        texto,
        ao_dono=[_PREVIA],
        aprovacao=[{"codigo": CODIGO}],
    )


def test_os_dois_toques_mandam_o_codigo_e_ele_nunca_e_falado():
    relogio = _Relogio()
    enviado = _resposta(None, ao_dono=["Enviei o e-mail para ana@example.org."])
    motor = _Motor(respostas=[_com_aprovacao(), enviado])
    p, tocados = _ponte(motor, _HA(), relogio)
    assert p.falou(WAV).estado == "aguardando"
    falado = motor.falas[0]
    assert "Amanhã às 12h?" in falado and "─" not in falado and CODIGO not in falado
    relogio.agora += ponte.JANELA_S - 1
    assert p.tocou_duas_vezes().estado == "ok"
    assert [pedido["mensagem"] for pedido in motor.pedidos] == [
        "o que tenho amanhã?",
        f"confirma {CODIGO}",
    ]
    assert motor.pedidos[1]["sessao"] == motor.pedidos[0]["sessao"]
    assert not any(CODIGO in f for f in motor.falas) and not any(
        CODIGO.encode() in t for t in tocados
    )
    assert p.tocou_duas_vezes().estado == "nada"  # uma vez só


def test_dois_toques_depois_da_janela_nao_aprovam():
    relogio = _Relogio()
    motor = _Motor(respostas=[_com_aprovacao()])
    p, _ = _ponte(motor, _HA(), relogio)
    p.falou(WAV)
    relogio.agora += ponte.JANELA_S + 1
    assert p.tocou_duas_vezes().estado == "nada" and len(motor.pedidos) == 1


def test_a_janela_abre_depois_da_fala():
    """Um e-mail longo leva tempo para ser lido: o minuto conta de quando a fala termina."""
    relogio = _Relogio()
    motor = _Motor(respostas=[_com_aprovacao(), _resposta("Ok.")])

    def tocar_devagar(pedacos):
        b"".join(pedacos)
        relogio.agora += 50  # 50 s lendo o e-mail
        return 1

    p = ponte.Ponte(motor, _HA(), tocar_devagar, relogio)
    p.falou(WAV)
    relogio.agora += 30
    assert p.tocou_duas_vezes().estado == "ok"


def test_a_aprovacao_e_falada_inteira_e_so_abre_depois():
    motor = _Motor(respostas=[_com_aprovacao(), _resposta("Ok.")])
    p, _ = _ponte(motor, _HA())
    assert p.falou(WAV).estado == "aguardando"
    assert motor.inteiros == [True]  # o motor recusa o que não se fala sem corte


@pytest.mark.parametrize(
    "falha",
    [
        remoto.ErroDoMotor("falar: HTTP 502", status=502),
        remoto.ErroDoMotor("falar: o áudio parou no meio (ConnectionError)"),
    ],
)
def test_a_fala_da_aprovacao_que_falha_fecha_a_proposta(falha):
    """O TTS caiu, o áudio parou: o dono não ouviu o e-mail, então dois toques não o enviam."""
    motor = _Motor(respostas=[_com_aprovacao()])
    motor.falha_ao_falar = falha
    p, _ = _ponte(motor, _HA())
    assert p.falou(WAV).estado == "erro"
    assert p.tocou_duas_vezes().estado == "nada" and len(motor.pedidos) == 1


def test_o_aplay_que_morre_na_aprovacao_fecha_a_proposta():
    motor = _Motor(respostas=[_com_aprovacao()])

    def tocar_e_morrer(pedacos):
        b"".join(pedacos)
        raise som.ErroDoSom("o aplay parou antes do fim")

    p = ponte.Ponte(motor, _HA(), tocar_e_morrer, _Relogio())
    assert p.falou(WAV).estado == "erro"
    assert p.tocou_duas_vezes().estado == "nada" and len(motor.pedidos) == 1


def test_a_proposta_longa_demais_nao_abre_e_o_dono_ouve_por_que():
    motor = _Motor(respostas=[_com_aprovacao()])
    motor.falha_ao_falar = remoto.ErroDoMotor("falar: HTTP 413", status=413)
    p, _ = _ponte(motor, _HA())
    resultado = p.falou(WAV)
    assert resultado.estado == "erro" and resultado.fala == ponte.NAO_LI_INTEIRO
    assert motor.falas[-1] == ponte.NAO_LI_INTEIRO and motor.inteiros[-1] is False
    assert p.tocou_duas_vezes().estado == "nada"


def test_a_proposta_maior_que_a_fala_nem_vai_ao_motor():
    motor = _Motor(respostas=[_com_aprovacao("x" * ponte.MAX_FALA)])
    p, _ = _ponte(motor, _HA())
    assert p.falou(WAV).fala == ponte.NAO_LI_INTEIRO
    assert motor.inteiros == [False] and p.tocou_duas_vezes().estado == "nada"


def test_uma_fala_nova_fecha_a_aprovacao_aberta():
    motor = _Motor(respostas=[_com_aprovacao(), _resposta("Ok.")])
    p, _ = _ponte(motor, _HA())
    p.falou(WAV)
    p.falou(WAV)
    assert p.tocou_duas_vezes().estado == "nada"
    assert [pedido["mensagem"] for pedido in motor.pedidos] == ["o que tenho amanhã?"] * 2


def test_dois_toques_sem_nada_aberto():
    motor = _Motor()
    p, _ = _ponte(motor, _HA())
    assert p.tocou_duas_vezes().estado == "nada" and motor.pedidos == []


def test_o_codigo_aberto_e_mascarado_se_vier_no_texto_e_os_outros_numeros_nao():
    vazou = _com_aprovacao() | {"resposta": f"Código {CODIGO}. Em 2026 custa 1500."}
    motor = _Motor(respostas=[vazou])
    p, _ = _ponte(motor, _HA())
    p.falou(WAV)
    (falado,) = motor.falas
    assert CODIGO not in falado and "2026" in falado and "1500" in falado


def test_codigo_torto_na_resposta_e_ignorado():
    motor = _Motor(respostas=[_resposta(aprovacao=[{"codigo": "12a4"}, "x", {"codigo": 6284}])])
    p, _ = _ponte(motor, _HA())
    assert p.falou(WAV).estado == "ok"  # nada aberto: só um código de 4 dígitos em texto vale


# --- o servidor da rede de casa ---------------------------------------------------------------------


TOKEN = "t" * 43


class _PonteFalsa:
    def __init__(self, resultado=None, erro=None, segurar=None):
        self.resultado = resultado or ponte.Resultado("ok", "viking")
        self.erro, self.segurar, self.chamadas = erro, segurar, []

    def falou(self, wav, por="botao"):
        self.chamadas.append(("falou", wav) if por == "botao" else ("falou", wav, por))
        if self.segurar is not None:
            self.segurar.wait(5)
        if self.erro:
            raise self.erro
        return self.resultado

    def tocou_duas_vezes(self):
        self.chamadas.append(("toque",))
        return self.resultado


def _cliente(falsa):
    aplicacao = servidor.app(falsa, TOKEN)
    return TestClient(aplicacao), aplicacao.state.trabalho


AUTH = {"Authorization": f"Bearer {TOKEN}"}


@pytest.mark.parametrize(
    "cabecalho", [None, "Bearer errado", f"Basic {TOKEN}", "Bearer ", f"Bearer {TOKEN}x"]
)
def test_sem_o_token_do_aparelho_nada_chega_a_ponte(cabecalho):
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    cabecalhos = {"Authorization": cabecalho} if cabecalho else {}
    assert cliente.post("/falar", content=WAV, headers=cabecalhos).status_code == 401
    assert cliente.post("/toque", headers=cabecalhos).status_code == 401
    assert cliente.get("/saude", headers=cabecalhos).status_code == 401
    assert cliente.get("/estado", headers=cabecalhos).status_code == 401
    assert falsa.chamadas == []


def test_a_fala_e_aceita_na_hora_e_o_resultado_sai_no_estado():
    falsa = _PonteFalsa(ponte.Resultado("aguardando", "viking", "segredo da fala"))
    cliente, trabalho = _cliente(falsa)
    assert cliente.get("/estado", headers=AUTH).json()["estado"] == "ocioso"
    resposta = cliente.post("/falar", content=WAV, headers=AUTH)
    assert (resposta.status_code, resposta.json()) == (202, {"estado": "pensando"})
    trabalho.esperar(5)
    final = cliente.get("/estado", headers=AUTH)
    assert final.json() == {"estado": "aguardando", "origem": "viking"}  # a fala não vai
    assert cliente.post("/toque", headers=AUTH).status_code == 202
    trabalho.esperar(5)
    assert cliente.get("/saude", headers=AUTH).json() == {"ok": True}
    assert falsa.chamadas == [("falou", WAV), ("toque",)]


def test_uma_fala_em_curso_recusa_a_proxima():
    segurar = threading.Event()
    falsa = _PonteFalsa(segurar=segurar)
    cliente, trabalho = _cliente(falsa)
    assert cliente.post("/falar", content=WAV, headers=AUTH).status_code == 202
    assert cliente.post("/falar", content=WAV, headers=AUTH).status_code == 429
    assert cliente.post("/toque", headers=AUTH).status_code == 429
    assert cliente.get("/estado", headers=AUTH).json()["estado"] == "pensando"
    segurar.set()
    trabalho.esperar(5)
    assert cliente.get("/estado", headers=AUTH).json()["estado"] == "ok"
    assert len(falsa.chamadas) == 1


def test_audio_grande_ou_vazio_nao_chega_a_ponte():
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    grande = b"x" * (servidor.MAX_WAV + 1)
    assert cliente.post("/falar", content=grande, headers=AUTH).status_code == 413
    assert cliente.post("/falar", content=b"", headers=AUTH).status_code == 400
    assert falsa.chamadas == []


@pytest.mark.parametrize(
    ("erro", "estado"), [(ponte.Ocupada("x"), "ocupado"), (RuntimeError("segredo"), "erro")]
)
def test_o_erro_da_ponte_vira_estado_e_o_log_so_o_tipo(caplog, erro, estado):
    cliente, trabalho = _cliente(_PonteFalsa(erro=erro))
    cliente.post("/falar", content=WAV, headers=AUTH)
    trabalho.esperar(5)
    resposta = cliente.get("/estado", headers=AUTH)
    assert resposta.json()["estado"] == estado and "segredo" not in resposta.text
    assert "segredo" not in caplog.text


def test_toda_rota_da_ponte_comeca_pelo_token():
    arvore = ast.parse(Path(servidor.__file__).read_text())
    funcoes = {n.name: n for n in ast.walk(arvore) if isinstance(n, ast.AsyncFunctionDef)}
    assert len(servidor.ROTAS) == 7  # a H2r (D93) somou /quase e /ouvindo
    for rota in servidor.ROTAS:
        corpo = funcoes[rota.endpoint.__name__].body
        if isinstance(corpo[0], ast.Expr) and isinstance(corpo[0].value, ast.Constant):
            corpo = corpo[1:]
        assert ast.unparse(corpo[0]) == "_conferir(request)", rota.path
    assert "add_route" not in Path(servidor.__file__).read_text()


def test_o_token_do_aparelho_e_comparado_em_tempo_constante():
    fonte = Path(servidor.__file__).read_text()
    assert "hmac.compare_digest" in fonte and "== esperado" not in fonte


def test_token_curto_e_recusado():
    with pytest.raises(ValueError, match="curto"):
        servidor.app(_PonteFalsa(), "curto")


# --- o Home Assistant -------------------------------------------------------------------------------


class _Resposta:
    def __init__(self, status=200, dados=None):
        self.status_code, self._dados = status, dados

    def json(self):
        if self._dados is None:
            raise ValueError("sem JSON")
        return self._dados


class _HTTP:
    def __init__(self, resposta=None, erro=None):
        self.resposta, self.erro, self.pedidos = resposta, erro, []

    def get(self, url, **kwargs):
        self.pedidos.append(("GET", url, kwargs))
        if self.erro:
            raise self.erro
        return self.resposta

    post = get


def _ha(resposta=None, erro=None):
    http = _HTTP(resposta, erro)
    return HA("http://127.0.0.1:8123/", "tok-ha", "input_boolean.viking_voz", http), http


@pytest.mark.parametrize(
    ("resposta", "erro", "ligado"),
    [
        (_Resposta(200, {"state": "on"}), None, True),
        (_Resposta(200, {"state": "off"}), None, False),
        (_Resposta(200, {"state": "unavailable"}), None, False),
        (_Resposta(404, {}), None, False),
        (_Resposta(401, {}), None, False),
        (_Resposta(200, None), None, False),
        (None, ConnectionError("fora"), False),
    ],
)
def test_o_interruptor_falha_fechado(resposta, erro, ligado):
    ha, http = _ha(resposta, erro)
    assert ha.ligado().ligado is ligado
    (_, url, kwargs) = http.pedidos[0]
    assert url == "http://127.0.0.1:8123/api/states/input_boolean.viking_voz"
    assert kwargs["headers"]["Authorization"] == "Bearer tok-ha"


def _do_ha(tipo, codigo=None, fala="Ligado"):
    corpo = {"response_type": tipo, "speech": {"plain": {"speech": fala}}, "data": {}}
    if codigo:
        corpo["data"] = {"code": codigo}
    return _Resposta(200, {"response": corpo, "conversation_id": "x"})


@pytest.mark.parametrize(
    ("resposta", "esperado"),
    [
        (_do_ha("action_done"), RespostaDoHA("Ligado", fez=True)),
        (_do_ha("query_answer", fala="Está desligada"), RespostaDoHA("Está desligada", fez=False)),
        (_do_ha("error", "no_intent_match", "Não entendi"), None),
        # medido ao vivo em 2026-12-12: "pode ligar as luzes de Natal para mim?" caía aqui
        (_do_ha("error", "no_valid_targets", "Não existe Natal para mim"), None),
        (_Resposta(500, {}), None),
        (_Resposta(200, {"x": 1}), None),
        (_Resposta(200, None), None),
    ],
)  # fmt: skip
def test_o_agente_local_do_ha(resposta, esperado):
    ha, http = _ha(resposta)
    assert ha.conversar("liga a luz") == esperado
    (_, url, kwargs) = http.pedidos[0]
    assert url.endswith("/api/conversation/process")
    assert kwargs["json"] == {
        "text": "liga a luz",
        "language": "pt-BR",
        "agent_id": "conversation.home_assistant",
    }


def test_ha_fora_na_conversa_segue_para_o_viking():
    ha, _ = _ha(erro=ConnectionError("fora"))
    assert ha.conversar("oi") is None


# --- o motor visto da ponte -----------------------------------------------------------------------


class _RespostaDoMotor(_Resposta):
    def __init__(self, status=200, dados=None, pedacos=()):
        super().__init__(status, dados)
        self.pedacos, self.fechada = list(pedacos), False

    def iter_content(self, _tamanho):
        yield from self.pedacos

    def close(self):
        self.fechada = True


class _HTTPDoMotor:
    def __init__(self, resposta=None, erro=None):
        self.resposta, self.erro, self.pedidos = resposta, erro, []

    def request(self, metodo, url, **kwargs):
        self.pedidos.append((metodo, url, kwargs))
        if self.erro:
            raise self.erro
        return self.resposta


def test_o_motor_ouve_responde_e_fala():
    http = _HTTPDoMotor(_RespostaDoMotor(200, {"texto": "oi"}))
    motor = remoto.Motor(URL + "/", http)
    assert motor.ouvir(b"wav") == "oi"
    metodo, url, kwargs = http.pedidos[-1]
    assert (metodo, url) == ("POST", URL + "/voz/ouvir") and kwargs["data"] == b"wav"
    http.resposta = _RespostaDoMotor(200, pedacos=[b"a", b"", b"b"])
    assert b"".join(motor.falar("Oi.")) == b"ab" and http.resposta.fechada
    assert http.pedidos[-1][2]["json"] == {"texto": "Oi.", "inteiro": False}
    assert http.pedidos[-1][2]["stream"]


class _PedacosQueCaem(_RespostaDoMotor):
    def iter_content(self, _tamanho):
        yield b"a"
        raise ConnectionError("a conexão caiu")  # o motor derrubou no meio


def test_o_audio_que_para_no_meio_e_erro_nunca_fim_normal():
    """O motor derruba a conexão quando uma frase falha no meio: a ponte vê a falha (e uma
    aprovação se fecha), em vez de tocar meio áudio e dizer `ok`."""
    http = _HTTPDoMotor(_PedacosQueCaem(200))
    motor = remoto.Motor(URL, http)
    with pytest.raises(remoto.ErroDoMotor, match="parou no meio"):
        b"".join(motor.falar("Oi.", inteiro=True))
    assert http.resposta.fechada and http.pedidos[-1][2]["json"]["inteiro"] is True


@pytest.mark.parametrize(("status", "teto"), [(429, True), (403, False), (502, False)])
def test_o_erro_do_motor_diz_o_status(status, teto):
    motor = remoto.Motor(URL, _HTTPDoMotor(_RespostaDoMotor(status, {"erro": "o teto"})))
    with pytest.raises(remoto.ErroDoMotor) as erro:
        motor.ouvir(b"wav")
    assert erro.value.status == status and erro.value.teto is teto


def test_o_motor_fora_e_erro_do_motor():
    motor = remoto.Motor(URL, _HTTPDoMotor(erro=ConnectionError("dns")))
    with pytest.raises(remoto.ErroDoMotor, match="ConnectionError"):
        motor.responder({})


# --- a configuração e a credencial ---------------------------------------------------------------


@pytest.fixture
def preparada(tmp_path, monkeypatch):
    base = tmp_path / "viking-casa"
    monkeypatch.setenv("VIKING_CASA_PASTA", str(base))
    token = terminal.gerar(
        base,
        nomes=["laptop.local", "laptop", "192.168.0.10"],
        conta=CONTA,
        motor_url=URL,
        ha_url="http://127.0.0.1:8123",
        ha_token="tok-ha",
        interruptor=config.INTERRUPTOR_PADRAO,
        porta=config.PORTA_PADRAO,
    )
    return base, token


def test_preparar_cria_tudo_fechado(preparada):
    base, token = preparada
    assert stat.S_IMODE(base.stat().st_mode) == 0o700
    for nome in (
        config.ARQUIVO,
        config.PRIVADA,
        config.PUBLICA,
        config.TLS_CHAVE,
        config.TLS_CERTIFICADO,
    ):
        assert stat.S_IMODE((base / nome).stat().st_mode) == 0o600, nome
    cfg = config.carregar(base)
    assert cfg.aparelho_token == token and len(token) >= 40 and cfg.chave_id == ""
    assert b"PRIVATE" not in (base / config.PUBLICA).read_bytes()


@pytest.mark.parametrize(
    ("resposta", "erro", "passa"),
    [
        (_Resposta(200, {"state": "on"}), None, True),
        (_Resposta(200, {"state": "off"}), None, True),
        (_Resposta(404), None, True),
        (_Resposta(401), None, False),
        (_Resposta(403), None, False),
        (_Resposta(500), None, False),
        (None, ConnectionError("recusada"), False),
    ],
)
def test_o_token_do_ha_se_confere_na_hora(resposta, erro, passa, capsys):
    http = _HTTP(resposta, erro)
    motivo = terminal._problema_do_token("http://127.0.0.1:8124", "tok-ha", "input_boolean.x", http)
    assert (motivo == "") is passa
    assert len(http.pedidos) == 1
    assert "tok-ha" not in capsys.readouterr().out + motivo


def test_o_token_vazio_nem_chega_ao_ha():
    http = _HTTP(_Resposta(200, {"state": "on"}))
    assert "vazio" in terminal._problema_do_token("http://h", "", "i", http)
    assert http.pedidos == []


@pytest.mark.parametrize(
    ("texto", "limpo"),
    [('"https://m.run.app"', "https://m.run.app"), ("  'abc' ", "abc"), (" x ", "x")],
)
def test_as_aspas_do_env_saem(texto, limpo):
    assert terminal._limpo(texto) == limpo


def test_conta_e_url_se_conferem():
    assert terminal._problema_da_conta(CONTA) == ""
    assert terminal._problema_da_conta("viking-casa@") != ""
    assert terminal._problema_da_conta("outra@p.iam.gserviceaccount.com") != ""
    assert terminal._problema_da_url(URL) == ""
    assert terminal._problema_da_url("http://m") != ""


def test_a_pergunta_se_repete_e_desiste(monkeypatch, capsys):
    respostas = iter(["errado", "errado", "errado", "https://nunca"])
    monkeypatch.setattr("builtins.input", lambda _texto: next(respostas))
    assert terminal._perguntar_ate("URL", "", terminal._problema_da_url) is None
    assert capsys.readouterr().out.count("❌") == terminal.TENTATIVAS
    respostas = iter(["errado", '"https://m"'])
    assert terminal._perguntar_ate("URL", "", terminal._problema_da_url) == "https://m"


def test_preparar_nunca_sobrescreve(preparada):
    base, _ = preparada
    with pytest.raises(FileExistsError):
        terminal.gerar(base, nomes=["x"], conta=CONTA, motor_url=URL, ha_url="h",
                       ha_token="t", interruptor="i", porta=1)  # fmt: skip


@pytest.mark.parametrize("nome", [config.ARQUIVO, config.PRIVADA, config.TLS_CHAVE, "."])
def test_pasta_ou_arquivo_aberto_e_recusado(preparada, nome):
    base, _ = preparada
    (base / nome).chmod(0o755 if nome == "." else 0o644)
    with pytest.raises(config.ConfigInsegura, match="permissão"):
        config.carregar(base)


def test_sem_preparar_diz_o_que_fazer(tmp_path):
    with pytest.raises(config.ConfigInsegura, match="--preparar"):
        config.carregar(tmp_path)


def test_a_chave_gerada_aqui_assina_o_que_o_google_receberia(preparada):
    base, _ = preparada
    cfg = config.carregar(base)
    credenciais = service_account.IDTokenCredentials.from_service_account_info(
        cfg.credencial(), target_audience=URL
    )
    assert not credenciais._use_iam_endpoint  # o JWT vai ao token_uri: sem TokenCreator
    assercao = credenciais._make_authorization_grant_assertion()
    certificado = (base / config.PUBLICA).read_bytes()
    dados = jwt.decode(assercao, certs=certificado, audience="https://oauth2.googleapis.com/token")
    assert dados["iss"] == CONTA and dados["target_audience"] == URL


def test_o_certificado_da_conta_passa_no_casa_chave_do_vps(preparada):
    base, _ = preparada
    spec = importlib.util.spec_from_file_location(
        "nuvem_script_casa", Path(__file__).resolve().parents[1] / "scripts" / "nuvem.py"
    )
    nuvem = importlib.util.module_from_spec(spec)
    sys.modules["nuvem_script_casa"] = nuvem
    spec.loader.exec_module(nuvem)
    assert len(nuvem.conferir_certificado(base / config.PUBLICA).split(":")) == 32
    with pytest.raises(ValueError, match="PRIVADA"):
        nuvem.conferir_certificado(base / config.PRIVADA)


def test_o_https_da_ponte_vale_para_os_nomes_do_laptop(preparada):
    base, _ = preparada
    certificado = x509.load_pem_x509_certificate((base / config.TLS_CERTIFICADO).read_bytes())
    nomes = certificado.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    assert nomes.get_values_for_type(x509.DNSName) == ["laptop.local", "laptop"]
    assert [str(ip) for ip in nomes.get_values_for_type(x509.IPAddress)] == ["192.168.0.10"]


def test_gravar_o_id_da_chave(preparada, capsys):
    base, _ = preparada
    assert terminal.gravar_chave_id("abc") == 1
    chave_id = "0123456789abcdef0123456789abcdef01234567"
    assert terminal.gravar_chave_id(chave_id) == 0
    assert config.carregar(base).chave_id == chave_id
    assert stat.S_IMODE((base / config.ARQUIVO).stat().st_mode) == 0o600


def test_gravar_o_id_da_chave_depois_de_uma_tentativa_que_caiu(preparada):
    base, _ = preparada
    (base / "casa.novo").write_text("{}")  # o arquivo temporário de uma tentativa no meio
    assert terminal.gravar_chave_id("0123456789abcdef0123456789abcdef01234567") == 0


def test_os_dias_da_chave_da_conta(preparada):
    base, _ = preparada
    certificado = base / config.PUBLICA
    assert terminal.VALIDADE_DA_CONTA_DIAS - 2 <= terminal.dias_da_chave(certificado)
    depois = dt.datetime.now(dt.UTC) + dt.timedelta(days=terminal.VALIDADE_DA_CONTA_DIAS + 1)
    assert terminal.dias_da_chave(certificado, depois) < 0


# --- o alto-falante -------------------------------------------------------------------------------


def test_o_tocador_manda_os_pedacos_ao_aplay(tmp_path):
    saida = tmp_path / "som.raw"
    tocador = som.Tocador(["sh", "-c", f"cat > {saida}"])
    assert tocador.tocar([b"ab", b"cd"]) == 4
    assert saida.read_bytes() == b"abcd"


def test_o_tocador_tem_teto_de_tempo():
    tocador = som.Tocador(["sleep", "30"], max_s=0.2)

    def pedacos():
        yield b"x" * 70_000  # passa do buffer do pipe: o `sleep` não lê, e o teto o mata

    with pytest.raises(som.ErroDoSom):
        tocador.tocar(pedacos())


def test_o_aplay_que_sai_com_erro_e_erro():
    with pytest.raises(som.ErroDoSom, match="saiu com 1"):
        som.Tocador(["false"]).tocar([])


def test_o_aplay_que_toca_ate_o_fim_devolve_os_bytes():
    assert som.Tocador(["cat"]).tocar([b"ab", b"c"]) == 3


def test_o_comando_do_aplay_e_o_formato_do_motor():
    assert som.COMANDO[:1] == ("aplay",) and "24000" in som.COMANDO and "S16_LE" in som.COMANDO


def test_o_comando_do_paplay_e_o_formato_do_motor():
    paplay = som.COMANDOS["paplay"]
    assert paplay[:2] == ("paplay", "--raw")
    assert {"--format=s16le", "--rate=24000", "--channels=1"} <= set(paplay)


@pytest.mark.parametrize("nome", ["sh", "paplay --raw; rm -rf ~", "", "APLAY"])
def test_o_tocador_fora_da_lista_e_recusado(nome):
    """A configuração escolhe um nome da lista, nunca o comando que roda."""
    with pytest.raises(som.ErroDoSom, match="fora da lista"):
        som.comando(nome)
    with pytest.raises(som.ErroDoSom):
        som.da_configuracao(nome, "")


def test_o_casa_json_com_tocador_fora_da_lista_nao_abre(preparada):
    base, _ = preparada
    arquivo = base / config.ARQUIVO
    dados = json.loads(arquivo.read_text())
    arquivo.write_text(json.dumps(dados | {"tocador": "sh"}))
    with pytest.raises(config.ConfigInsegura, match="tocador"):
        config.carregar(base)


def test_o_casa_json_de_antes_da_w2_vale_o_aplay_sem_saida_fixa(preparada):
    base, _ = preparada
    arquivo = base / config.ARQUIVO
    dados = json.loads(arquivo.read_text())
    assert dados["tocador"] == "aplay" and dados["saida"] == ""  # o `gerar` grava os dois
    del dados["tocador"], dados["saida"]
    arquivo.write_text(json.dumps(dados))
    cfg = config.carregar(base)
    assert (cfg.tocador, cfg.saida) == ("aplay", "")


def test_o_gerar_grava_o_tocador_e_a_saida(tmp_path):
    base = tmp_path / "pc"
    terminal.gerar(base, nomes=["pc"], conta=CONTA, motor_url=URL, ha_url="h", ha_token="t",
                   interruptor="i", porta=1, tocador="paplay", saida="RDPSink")  # fmt: skip
    cfg = config.carregar(base)
    assert (cfg.tocador, cfg.saida) == ("paplay", "RDPSink")


@pytest.mark.parametrize("achada", ["auto_null", ""])
def test_a_saida_vazia_e_erro(achada):
    """Sem alto-falante o PulseAudio inventa a `auto_null`, toca nela e sai com 0 (2026-12-03)."""
    with pytest.raises(som.ErroDoSom, match="vazia"):
        som.conferir_saida("", lambda: achada)
    with pytest.raises(som.ErroDoSom, match="vazia"):
        som.conferir_saida("auto_null", lambda: achada)  # nem configurada ela vale


def test_a_saida_diferente_da_configurada_e_erro():
    with pytest.raises(som.ErroDoSom, match="não é a configurada"):
        som.conferir_saida("Scarlett", lambda: "HDMI")
    assert som.conferir_saida("Scarlett", lambda: "Scarlett") == "Scarlett"
    assert som.conferir_saida("", lambda: "HDMI") == "HDMI"  # sem nome fixo: qualquer de verdade


def test_o_pactl_que_nao_responde_e_erro(monkeypatch):
    monkeypatch.setattr(som, "PERGUNTA", ("false",))
    with pytest.raises(som.ErroDoSom, match="saiu com 1"):
        som.saida_padrao()
    monkeypatch.setattr(som, "PERGUNTA", ("viking-nao-existe-este-programa",))
    with pytest.raises(som.ErroDoSom, match="não respondeu"):
        som.saida_padrao()
    monkeypatch.setattr(som, "PERGUNTA", ("sleep", "30"))
    monkeypatch.setattr(som, "PERGUNTA_MAX_S", 0.2)
    with pytest.raises(som.ErroDoSom, match="não respondeu"):
        som.saida_padrao()
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo Alto-falante"))
    assert som.saida_padrao() == "Alto-falante"


def test_o_tocador_confere_a_saida_antes_de_tocar(tmp_path):
    """Nada vai ao tocador quando a saída não é de verdade: o arquivo nem nasce."""
    saida = tmp_path / "som.raw"
    tocador = som.Tocador(
        ["sh", "-c", f"cat > {saida}"], conferir=lambda: som.conferir_saida("", lambda: "auto_null")
    )
    with pytest.raises(som.ErroDoSom, match="vazia"):
        tocador.tocar([b"ab"])
    assert not saida.exists()
    de_verdade = som.Tocador(
        ["sh", "-c", f"cat > {saida}"], conferir=lambda: som.conferir_saida("", lambda: "Alto")
    )
    assert de_verdade.tocar([b"ab"]) == 2 and saida.read_bytes() == b"ab"


def test_o_tocador_da_ponte_sempre_confere_a_saida(monkeypatch):
    """O que o `viking casa` monta: com a saída vazia, ou outra que a do `casa.json`, não toca."""
    monkeypatch.setitem(som.COMANDOS, "aplay", ("cat",))
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo auto_null"))
    with pytest.raises(som.ErroDoSom, match="vazia"):
        som.da_configuracao("aplay", "").tocar([b"x"])
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo HDMI"))
    with pytest.raises(som.ErroDoSom, match="não é a configurada"):
        som.da_configuracao("aplay", "Scarlett").tocar([b"x"])
    assert som.da_configuracao("aplay", "HDMI").tocar([b"xy"]) == 2


@pytest.mark.parametrize("pergunta", [("sh", "-c", "echo auto_null"), ("false",)])
def test_a_saida_vazia_na_aprovacao_fecha_a_proposta(monkeypatch, pergunta):
    """O achado de 2026-12-03, de ponta a ponta: sem alto-falante, a proposta não fica aberta, e os
    dois toques não enviam o que o dono não ouviu."""
    monkeypatch.setitem(som.COMANDOS, "paplay", ("cat",))
    monkeypatch.setattr(som, "PERGUNTA", pergunta)
    motor = _Motor(respostas=[_com_aprovacao()])
    p = ponte.Ponte(motor, _HA(), som.da_configuracao("paplay", "").tocar, _Relogio())
    assert p.falou(WAV).estado == "erro"
    assert p.tocou_duas_vezes().estado == "nada" and len(motor.pedidos) == 1


def test_o_conferir_do_som_conta_as_falhas(monkeypatch, capsys):
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo auto_null"))
    monkeypatch.setitem(som.COMANDOS, "paplay", ("viking-nao-existe-este-programa",))
    assert terminal.conferir_som("paplay", "") == 2
    assert "❌ falta o" in capsys.readouterr().out
    monkeypatch.setitem(som.COMANDOS, "paplay", ("cat",))
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo RDPSink"))
    assert terminal.conferir_som("paplay", "RDPSink") == 0
    assert terminal.conferir_som("paplay", "Outra") == 1


@pytest.fixture(autouse=True)
def _fora_do_wsl(monkeypatch):
    """Os testes valem igual no PC (WSL) e no CI: a regra do WSL só onde um teste a liga."""
    monkeypatch.setattr(som, "em_wsl", lambda: False)


BOA = "saida=Speakers (Scarlett 2i2 USB)|mudo=0|volume=88"


def _vigia_falsa(*linhas_e_esperas: str | float, esperada: str = "Scarlett 2i2", repete=True):
    """Uma vigia de verdade com um processo falso: o `sh` imprime as linhas (e espera os números,
    em segundos), e depois repete a última linha a cada 50 ms (ou morre, com `repete=False`)."""
    partes = []
    ultima = BOA
    for item in linhas_e_esperas:
        if isinstance(item, str):
            partes.append(f"echo '{item}'")
            ultima = item
        else:
            partes.append(f"sleep {item}")
    if repete:
        partes.append(f"while :; do echo '{ultima}'; sleep 0.05; done")
    script = "; ".join(partes)
    import subprocess

    return som.VigiaDoWindows(
        esperada,
        abrir_processo=lambda: subprocess.Popen(
            ["sh", "-c", script], stdout=subprocess.PIPE, stdin=subprocess.DEVNULL, text=True
        ),
        partida_s=2,
    )


@pytest.mark.parametrize(
    "linha, esperado",
    [
        (BOA, som.Leitura(1.0, "Speakers (Scarlett 2i2 USB)", False, 88)),
        ("saida=A|B|mudo=1|volume=0", som.Leitura(1.0, "A|B", True, 0)),
        ("erro", som.Leitura(1.0, "", True, 0)),
        ("saida=X|mudo=2|volume=88", som.Leitura(1.0, "", True, 0)),
        ("X|mudo=0|volume=88", som.Leitura(1.0, "", True, 0)),
        ("saida=X|mudo=0|volume=alto", som.Leitura(1.0, "", True, 0)),
    ],
)
def test_a_linha_da_vigia_so_passa_na_forma_certa(linha, esperado):
    assert som.ler_linha(linha, 1.0) == esperado


@pytest.mark.parametrize(
    "linha, motivo",
    [
        ("saida=Speakers (Scarlett 2i2 USB)|mudo=1|volume=88", "mudo"),
        ("saida=Speakers (Scarlett 2i2 USB)|mudo=0|volume=0", "volume"),
        ("saida=Speakers (AMD High Definition Audio)|mudo=0|volume=88", "não é a configurada"),
        ("erro", "não conseguiu ler"),
    ],
)
def test_o_que_impede_o_dono_de_ouvir(linha, motivo):
    assert motivo in som.problema(som.ler_linha(linha, 0), "Scarlett 2i2")
    assert som.problema(som.ler_linha(BOA, 0), "scarlett 2I2") is None  # sem caixa


def test_a_vigia_confere_todas_as_leituras_e_os_buracos():
    boas = [som.ler_linha(BOA, t) for t in (0.0, 0.5, 1.0)]
    som.conferir_leituras(boas, "Scarlett", ate=1.5)
    with pytest.raises(som.ErroDoSom, match="sem ler"):
        som.conferir_leituras(boas, "Scarlett", ate=2.2)  # a última leitura parou antes do fim
    with pytest.raises(som.ErroDoSom, match="sem ler"):
        som.conferir_leituras([boas[0], som.ler_linha(BOA, 1.2)], "Scarlett", ate=1.3)
    with pytest.raises(som.ErroDoSom, match="mudo"):
        meio = som.ler_linha("saida=Scarlett|mudo=1|volume=88", 0.7)
        som.conferir_leituras([*boas[:2], meio, boas[2]], "Scarlett", ate=1.2)
    with pytest.raises(som.ErroDoSom, match="não leu nada"):
        som.conferir_leituras([], "Scarlett", ate=1.0)


def test_o_tocador_espera_o_fim_calculado_pelos_bytes():
    """O WSLg deixa o `paplay` sair antes do som acabar (C2): o fim vem dos bytes, mais a folga."""
    agora = [100.0]
    dormiu = []
    tocador = som.Tocador(["cat"], cauda_s=0.5, relogio=lambda: agora[0], dormir=dormiu.append)
    assert tocador.tocar([b"\0" * som.BYTES_POR_S, b"\0" * (som.BYTES_POR_S // 2)]) == 72000
    assert dormiu == [pytest.approx(2.0)]  # 1 s + 0,5 s de som, + 0,5 s de folga


def test_o_pedaco_que_chega_atrasado_empurra_o_fim():
    agora = [0.0]
    dormiu = []

    def pedacos():
        yield b"\0" * som.BYTES_POR_S  # 1 s de som, chega em 0
        agora[0] = 3.0  # o motor demora: o próximo chega com o primeiro já tocado
        yield b"\0" * som.BYTES_POR_S

    tocador = som.Tocador(["cat"], relogio=lambda: agora[0], dormir=dormiu.append)
    tocador.tocar(pedacos())
    assert dormiu == [pytest.approx(1.0)]  # o fim é 3 + 1, não 0 + 2


def test_o_tocador_com_a_vigia_toca_quando_o_windows_esta_bom():
    tocador = som.Tocador(["cat"], vigia=_vigia_falsa(BOA))
    assert tocador.tocar([b"\0" * (som.BYTES_POR_S // 4)]) == som.BYTES_POR_S // 4


def test_o_mudo_no_meio_da_fala_e_erro():
    """O corte medido no C2: o mudo posto e tirado durante a fala, e o `paplay` saindo com 0."""
    mudo = "saida=Speakers (Scarlett 2i2 USB)|mudo=1|volume=88"
    tocador = som.Tocador(["cat"], vigia=_vigia_falsa(BOA, 0.2, mudo, 0.1, BOA))
    with pytest.raises(som.ErroDoSom, match="mudo"):
        tocador.tocar([b"\0" * som.BYTES_POR_S])


def test_o_mudo_antes_da_fala_nao_toca_nada(tmp_path):
    saida = tmp_path / "som.raw"
    mudo = "saida=Speakers (Scarlett 2i2 USB)|mudo=1|volume=88"
    tocador = som.Tocador(["sh", "-c", f"cat > {saida}"], vigia=_vigia_falsa(mudo))
    with pytest.raises(som.ErroDoSom, match="mudo"):
        tocador.tocar([b"ab"])
    assert not saida.exists()


def test_a_vigia_que_morre_no_meio_e_erro():
    tocador = som.Tocador(["cat"], vigia=_vigia_falsa(BOA, repete=False))
    with pytest.raises(som.ErroDoSom, match="sem ler"):
        tocador.tocar([b"\0" * int(som.BYTES_POR_S * 1.3)])


def test_a_vigia_que_nao_responde_e_erro():
    calada = som.VigiaDoWindows(
        "Scarlett",
        abrir_processo=lambda: __import__("subprocess").Popen(
            ["sleep", "30"], stdout=__import__("subprocess").PIPE, text=True
        ),
        partida_s=0.3,
    )
    with pytest.raises(som.ErroDoSom, match="não respondeu"):
        som.Tocador(["cat"], vigia=calada).tocar([b"x"])


def test_no_wsl_o_tocador_sem_a_vigia_e_recusado(monkeypatch):
    monkeypatch.setattr(som, "em_wsl", lambda: True)
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo RDPSink"))
    with pytest.raises(som.ErroDoSom, match="saida_windows"):
        som.da_configuracao("paplay", "RDPSink")
    tocador = som.da_configuracao("paplay", "RDPSink", "Scarlett 2i2")
    assert tocador.vigia is not None and tocador.vigia.esperada == "Scarlett 2i2"
    assert tocador.cauda_s == som.CAUDA_S


def test_o_em_wsl_le_o_kernel(tmp_path):
    arquivo = tmp_path / "osrelease"
    arquivo.write_text("6.18.58.1-microsoft-standard-WSL2\n")
    assert _EM_WSL(arquivo)
    arquivo.write_text("6.1.0-13-amd64\n")
    assert not _EM_WSL(arquivo)
    assert not _EM_WSL(tmp_path / "nao-existe")


def test_o_viking_casa_monta_a_vigia_da_configuracao(preparada, monkeypatch):
    """No WSL, o `_montar` passa a `saida_windows` do `casa.json` à vigia; sem ela, nem monta."""
    base, _ = preparada
    monkeypatch.setattr(som, "em_wsl", lambda: True)
    # o caminho da nuvem (a vigia é dele); o do PC (V2) toca pelo Windows e carrega o Whisper
    monkeypatch.setenv("VIKING_CASA_CEREBRO", "nuvem")
    with pytest.raises(som.ErroDoSom, match="saida_windows"):
        terminal._montar(config.carregar(base))
    arquivo = base / config.ARQUIVO
    dados = json.loads(arquivo.read_text()) | {"saida_windows": " Scarlett 2i2 "}
    arquivo.unlink()
    config.gravar_fechado(arquivo, json.dumps(dados).encode())
    _motor, _ha, p = terminal._montar(config.carregar(base))
    assert p.tocar.__self__.vigia.esperada == "Scarlett 2i2"


def test_o_mudo_na_aprovacao_fecha_a_proposta(monkeypatch):
    """De ponta a ponta, no PC: o Windows no mudo durante a proposta fecha-a, e os dois toques não
    enviam o que o dono não ouviu."""
    monkeypatch.setitem(som.COMANDOS, "paplay", ("cat",))
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo RDPSink"))
    mudo = "saida=Speakers (Scarlett 2i2 USB)|mudo=1|volume=88"
    tocador = som.Tocador(["cat"], vigia=_vigia_falsa(BOA, mudo))
    motor = _Motor(respostas=[_com_aprovacao()])
    p = ponte.Ponte(motor, _HA(), tocador.tocar, _Relogio())
    assert p.falou(WAV).estado == "erro"
    assert p.tocou_duas_vezes().estado == "nada" and len(motor.pedidos) == 1


def test_o_viking_casa_monta_o_tocador_que_confere(preparada, monkeypatch):
    """O `viking casa` de verdade (o `_montar`), sem rede: a ponte nasce com o tocador que confere
    a saída, e com a saída vazia ele não toca."""
    base, _ = preparada
    monkeypatch.setenv("VIKING_CASA_CEREBRO", "nuvem")  # o tocador que confere é o da nuvem
    monkeypatch.setitem(som.COMANDOS, "aplay", ("cat",))
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo auto_null"))
    _motor, _ha, p = terminal._montar(config.carregar(base))
    with pytest.raises(som.ErroDoSom, match="vazia"):
        p.tocar([b"x"])
    monkeypatch.setattr(som, "PERGUNTA", ("sh", "-c", "echo Alto"))
    assert p.tocar([b"xy"]) == 2
