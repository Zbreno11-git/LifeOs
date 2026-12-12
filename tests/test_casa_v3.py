"""V3 (D89): a palavra de ativação abre a fala — o `/acordou`, o bipe e o log das ativações."""

import ast
import itertools
import json
import math
import os
import stat
import struct
import threading
from pathlib import Path

import pytest
from starlette.testclient import TestClient

from lifeos.casa import palavra, ponte, servidor
from lifeos.casa.ha import Interruptor
from lifeos.casa.som import ErroDoSom

TOKEN = "t" * 43
AUTH = {"Authorization": f"Bearer {TOKEN}"}
WAV = b"RIFF....WAVEfmt "


# --- o bipe --------------------------------------------------------------------------------------


def test_o_bipe_e_curto_tem_rampa_e_nao_satura():
    pcm = palavra.bipe()
    amostras = struct.unpack(f"<{len(pcm) // 2}h", pcm)
    assert len(amostras) == round(palavra.TAXA * palavra.BIPE_S) == 3600
    assert amostras[0] == 0 and abs(amostras[-1]) <= 1  # sem estalo na entrada e na saída
    pico = max(abs(a) for a in amostras)
    assert 0.9 * palavra.BIPE_VOLUME * 32767 < pico <= palavra.BIPE_VOLUME * 32767 + 1
    meio = len(amostras) // 2  # a rampa é só nas pontas
    assert max(abs(a) for a in amostras[meio - 30 : meio + 30]) > 0.9 * pico
    # a frequência: as passagens por zero em 0,15 s de 880 Hz são ~264
    cruzamentos = sum(1 for a, b in itertools.pairwise(amostras) if a < 0 <= b)
    assert abs(cruzamentos - palavra.BIPE_HZ * palavra.BIPE_S) <= 2


# --- o aviso da placa ----------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("corpo", "esperado"),
    [
        (b'{"prob": 973, "ouvindo_s": 3600}', palavra.Aviso(973, 3600)),
        (b'{"prob": 0, "ouvindo_s": 0}', palavra.Aviso(0, 0)),
        (b'{"prob": 1000}', palavra.Aviso(1000, None)),
        (b"", palavra.Aviso()),
        (b"nao e json", palavra.Aviso()),
        (b"[973, 3600]", palavra.Aviso()),
        (b'{"prob": 1001, "ouvindo_s": -1}', palavra.Aviso()),
        (b'{"prob": true, "ouvindo_s": 1.5}', palavra.Aviso()),
        (b'{"prob": "973", "ouvindo_s": "SENTINELA"}', palavra.Aviso()),
        (b'{"prob": 973, "pad": "' + b"x" * 300 + b'"}', palavra.Aviso()),  # grande demais
        (b"\xff\xfe", palavra.Aviso()),
    ],
)
def test_o_aviso_da_placa_so_aceita_os_dois_numeros_na_regua(corpo, esperado):
    assert palavra.ler_aviso(corpo) == esperado


# --- o log das ativações -------------------------------------------------------------------------


def _ativacoes(tmp_path):
    return palavra.Ativacoes(tmp_path / "estado" / "ativacoes.jsonl", agora=lambda: "HORA")


def _linhas(ativacoes):
    return [json.loads(linha) for linha in ativacoes.caminho.read_text().splitlines()]


def test_o_log_das_ativacoes_e_600_numa_pasta_700_e_so_tem_a_lista_fechada(tmp_path):
    a = _ativacoes(tmp_path)
    a.acordou(palavra.Aviso(973, 3600), "ouvindo", 210)
    a.falou("ok", {"interruptor": 10, "ouvir": 900, "total": 2100})
    assert stat.S_IMODE(os.stat(a.caminho).st_mode) == 0o600
    assert stat.S_IMODE(os.stat(a.caminho.parent).st_mode) == 0o700
    assert _linhas(a) == [
        {
            "hora": "HORA",
            "tipo": "acordou",
            "desfecho": "ouvindo",
            "prob": 973,
            "ouvindo_s": 3600,
            "ms": 210,
        },
        {
            "hora": "HORA",
            "tipo": "fala",
            "estado": "ok",
            "tempos": {"interruptor": 10, "ouvir": 900, "total": 2100},
        },
    ]


def test_um_arquivo_de_log_aberto_demais_volta_a_600(tmp_path):
    a = _ativacoes(tmp_path)
    a.caminho.parent.mkdir(parents=True)
    a.caminho.write_text("")
    os.chmod(a.caminho, 0o644)
    a.acordou(palavra.Aviso(), "desligado", 5)
    assert stat.S_IMODE(os.stat(a.caminho).st_mode) == 0o600


@pytest.mark.parametrize(
    "gravar",
    [
        lambda a: a.acordou(palavra.Aviso(), "SENTINELA liga a luz", 1),
        lambda a: a.falou("SENTINELA", {"ouvir": 1}),
        lambda a: a.falou("ok", {"SENTINELA liga a luz": 1}),
        lambda a: a.falou("ok", {"ouvir": "SENTINELA"}),
        lambda a: a.falou("ok", {"": 1}),
    ],
)
def test_texto_fora_da_lista_nunca_entra_no_log(tmp_path, gravar):
    a = _ativacoes(tmp_path)
    with pytest.raises(ValueError):
        gravar(a)
    assert not a.caminho.exists()


# --- a ponte: `acordou` --------------------------------------------------------------------------


class _HA:
    def __init__(self, ligado=True):
        self.interruptor = Interruptor(ligado, "" if ligado else "desligado")
        self.perguntas = 0

    def ligado(self):
        self.perguntas += 1
        return self.interruptor


class _Cronometro:
    def __init__(self):
        self.agora = 0.0
        self.trava = threading.Lock()

    def __call__(self):
        with self.trava:
            self.agora += 0.010
            return self.agora


def _ponte(tmp_path, ligado=True, tocar_falha=None, texto="liga as luzes de natal"):
    tocados = []

    def tocar(pedacos):
        if tocar_falha is not None:
            raise tocar_falha
        dado = b"".join(pedacos)
        tocados.append(dado)
        return len(dado)

    class Ouvido:
        def ouvir(self, wav):
            return texto

    class Cer:
        falhou = False

        def responder(self, _texto):
            yield "Pronto."

    class Fala:
        def frases(self, itens):
            for f in itens:
                yield f.encode()

    ha = _HA(ligado)
    p = ponte.PonteDoPC(
        Ouvido(),
        Cer(),
        Fala(),
        ha,
        tocar,
        cronometro=_Cronometro(),
        ativacoes=_ativacoes(tmp_path),
    )
    return p, ha, tocados


def test_acordou_com_o_interruptor_ligado_toca_o_bipe_e_anota(tmp_path):
    p, ha, tocados = _ponte(tmp_path)
    assert p.acordou(palavra.Aviso(973, 60)) == "ouvindo"
    assert tocados == [palavra.bipe()] and ha.perguntas == 1
    (linha,) = _linhas(p.ativacoes)
    assert (linha["desfecho"], linha["prob"], linha["ouvindo_s"]) == ("ouvindo", 973, 60)
    assert linha["ms"] == 10  # duas leituras do cronômetro


def test_acordou_com_o_interruptor_desligado_nao_toca_nada(tmp_path):
    p, _, tocados = _ponte(tmp_path, ligado=False)
    assert p.acordou(palavra.Aviso()) == "desligado"
    assert tocados == []
    assert _linhas(p.ativacoes)[0]["desfecho"] == "desligado"


def test_acordou_com_uma_fala_em_curso_responde_ocupado_sem_perguntar_ao_ha(tmp_path):
    p, ha, tocados = _ponte(tmp_path)
    p._uma_por_vez.acquire()
    try:
        assert p.acordou(palavra.Aviso()) == "ocupado"
    finally:
        p._uma_por_vez.release()
    assert tocados == [] and ha.perguntas == 0
    (linha,) = _linhas(p.ativacoes)
    assert (linha["desfecho"], linha["ms"]) == ("ocupado", None)


def test_o_bipe_que_nao_sai_e_erro_e_a_vez_fica_livre(tmp_path):
    p, _, _ = _ponte(tmp_path, tocar_falha=ErroDoSom("o tocador do Windows fechou"))
    assert p.acordou(palavra.Aviso()) == "erro"
    assert p._uma_por_vez.acquire(blocking=False)  # a vez foi devolvida


def test_acordou_nao_segura_a_vez_para_a_fala_que_vem_depois(tmp_path):
    p, _, _ = _ponte(tmp_path)
    assert p.acordou(palavra.Aviso()) == "ouvindo"
    assert p.falou(WAV, por="palavra").estado == "ok"


def test_o_disco_que_falha_no_log_nao_cala_a_placa(tmp_path, caplog):
    p, _, _ = _ponte(tmp_path)

    class Quebrado(palavra.Ativacoes):
        def _gravar(self, linha):
            raise OSError("disco cheio")

    p.ativacoes = Quebrado(tmp_path / "x")
    with caplog.at_level("ERROR", logger="viking.casa"):
        assert p.acordou(palavra.Aviso()) == "ouvindo"
        assert p.falou(WAV, por="palavra").estado == "ok"
    assert caplog.text.count("o log das ativações falhou: OSError") == 2


def test_o_log_que_recusa_um_valor_nao_prende_a_vez(tmp_path, caplog):
    """A revisão do C4: um valor fora da lista fechada no log (um defeito nosso) vai alto ao log, e
    a vez se solta. Presa, toda fala e todo `/acordou` seguintes respondiam "ocupado"."""
    p, _, _ = _ponte(tmp_path)

    class Recusa(palavra.Ativacoes):
        def falou(self, estado, tempos):
            raise ValueError("estado fora da lista")

    p.ativacoes = Recusa(tmp_path / "x")
    with caplog.at_level("ERROR", logger="viking.casa"):
        assert p.falou(WAV, por="palavra").estado == "ok"
    assert "o log das ativações falhou: ValueError" in caplog.text
    assert p._uma_por_vez.acquire(blocking=False)


def test_a_vez_se_solta_mesmo_se_o_log_de_tempos_cair(tmp_path, monkeypatch):
    p, _, _ = _ponte(tmp_path)

    def cai(*_):
        raise RuntimeError("log")

    monkeypatch.setattr(p, "_registrar_tempos", cai)
    with pytest.raises(RuntimeError):
        p.falou(WAV)
    assert p._uma_por_vez.acquire(blocking=False)


# --- a ponte: a fala aberta pela palavra ---------------------------------------------------------


def test_a_fala_da_palavra_vai_ao_log_de_tempos_e_ao_das_ativacoes_sem_texto(tmp_path, caplog):
    p, _, _ = _ponte(tmp_path, texto="SENTINELA-OUVIDO")
    with caplog.at_level("INFO", logger="viking.casa"):
        assert p.falou(WAV, por="palavra").estado == "ok"
    linha = next(r.getMessage() for r in caplog.records if r.getMessage().startswith("tempos:"))
    assert linha.split(" ")[1:4] == ["ok", "viking", "palavra"]
    (anotada,) = _linhas(p.ativacoes)
    assert anotada["tipo"] == "fala" and anotada["estado"] == "ok"
    assert {"interruptor", "ouvir", "pensar", "fala", "total"} <= set(anotada["tempos"])
    assert "SENTINELA" not in caplog.text and "SENTINELA" not in p.ativacoes.caminho.read_text()


def test_a_fala_do_botao_nao_entra_no_log_das_ativacoes(tmp_path):
    p, _, _ = _ponte(tmp_path)
    assert p.falou(WAV).estado == "ok"
    assert not p.ativacoes.caminho.exists()


def test_quem_abriu_a_fala_e_de_uma_lista_fechada(tmp_path):
    p, _, _ = _ponte(tmp_path)
    with pytest.raises(ValueError):
        p.falou(WAV, por="SENTINELA")
    assert p._uma_por_vez.acquire(blocking=False)


def test_a_palavra_nunca_aprova(tmp_path):
    """Os dois toques são só do botão; nem a ponte do PC nem o `/acordou` alcançam uma aprovação."""
    p, _, _ = _ponte(tmp_path)
    assert p.tocou_duas_vezes().estado == "nada"
    for arquivo in (servidor.__file__, ponte.__file__):
        texto = Path(arquivo).read_text(encoding="utf-8")
        (funcao,) = [
            n
            for n in ast.walk(ast.parse(texto))
            if isinstance(n, ast.FunctionDef | ast.AsyncFunctionDef) and n.name == "acordou"
        ]
        corpo = ast.get_source_segment(texto, funcao)
        assert "confirma" not in corpo and "tocou_duas_vezes" not in corpo and "_turno" not in corpo


# --- o servidor ----------------------------------------------------------------------------------


class _PonteFalsa:
    def __init__(self, desfecho="ouvindo"):
        self.desfecho = desfecho
        self.chamadas = []
        self.ativacoes = None

    def acordou(self, aviso):
        self.chamadas.append(("acordou", aviso))
        return self.desfecho

    def falou(self, wav, por="botao"):
        self.chamadas.append(("falou", wav, por))
        return ponte.Resultado("ok", "viking")


def _cliente(falsa):
    aplicacao = servidor.app(falsa, TOKEN)
    return TestClient(aplicacao), aplicacao.state.trabalho


@pytest.mark.parametrize("cabecalho", [None, "Bearer errado", f"Bearer {TOKEN}x"])
def test_acordou_sem_o_token_nao_chega_a_ponte(cabecalho):
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    cabecalhos = {"Authorization": cabecalho} if cabecalho else {}
    assert cliente.post("/acordou", content=b'{"prob": 990}', headers=cabecalhos).status_code == 401
    assert falsa.chamadas == []


@pytest.mark.parametrize("desfecho", ["ouvindo", "desligado", "ocupado", "erro"])
def test_acordou_responde_o_desfecho_da_ponte(desfecho):
    falsa = _PonteFalsa(desfecho)
    cliente, _ = _cliente(falsa)
    resposta = cliente.post("/acordou", content=b'{"prob": 990, "ouvindo_s": 7}', headers=AUTH)
    assert (resposta.status_code, resposta.json()) == (200, {"estado": desfecho})
    assert falsa.chamadas == [("acordou", palavra.Aviso(990, 7))]


def test_acordou_com_corpo_grande_nem_le_o_corpo():
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    corpo = b'{"prob": 990, "x": "' + b"a" * 1000 + b'"}'
    assert cliente.post("/acordou", content=corpo, headers=AUTH).json() == {"estado": "ouvindo"}
    assert falsa.chamadas == [("acordou", palavra.Aviso())]


def _em_pedacos(corpo: bytes, tamanho: int = 64):
    """Um corpo sem `Content-Length` (em pedaços): o teto tem de valer lendo, não só no cabeçalho."""
    for i in range(0, len(corpo), tamanho):
        yield corpo[i : i + tamanho]


def test_acordou_com_corpo_grande_em_pedacos_para_no_teto():
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    corpo = b'{"prob": 990, "x": "' + b"a" * 1000 + b'"}'
    resposta = cliente.post("/acordou", content=_em_pedacos(corpo), headers=AUTH)
    assert resposta.json() == {"estado": "ouvindo"}
    assert falsa.chamadas == [("acordou", palavra.Aviso())]


def test_acordou_com_corpo_pequeno_em_pedacos_e_lido():
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    resposta = cliente.post("/acordou", content=_em_pedacos(b'{"prob": 990}', 4), headers=AUTH)
    assert resposta.json() == {"estado": "ouvindo"}
    assert falsa.chamadas == [("acordou", palavra.Aviso(990, None))]


def test_a_fala_grande_demais_em_pedacos_e_recusada_sem_chegar_a_ponte(monkeypatch):
    monkeypatch.setattr(servidor, "MAX_WAV", len(WAV) - 1)
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    resposta = cliente.post("/falar", content=_em_pedacos(WAV), headers=AUTH)
    assert resposta.status_code == 413 and falsa.chamadas == []


@pytest.mark.parametrize(
    ("caminho", "por"), [("/falar", "botao"), ("/falar?origem=palavra", "palavra")]
)
def test_a_fala_diz_quem_a_abriu(caminho, por):
    falsa = _PonteFalsa()
    cliente, trabalho = _cliente(falsa)
    assert cliente.post(caminho, content=WAV, headers=AUTH).status_code == 202
    trabalho.esperar(5)
    assert falsa.chamadas == [("falou", WAV, por)]


@pytest.mark.parametrize("origem", ["botao", "PALAVRA", "x", "palavra&x"])
def test_uma_origem_fora_da_lista_e_recusada_antes_da_ponte(origem):
    falsa = _PonteFalsa()
    cliente, _ = _cliente(falsa)
    resposta = cliente.post("/falar", params={"origem": origem}, content=WAV, headers=AUTH)
    assert resposta.status_code == 400 and falsa.chamadas == []


def test_o_caminho_padrao_do_log_das_ativacoes_e_o_da_ponte(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    assert palavra.Ativacoes.padrao().caminho == tmp_path / "viking-casa" / "ativacoes.jsonl"
    assert not math.isnan(palavra.BIPE_S)
