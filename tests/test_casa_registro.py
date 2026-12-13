"""H2r (D93): o registro das quase-ativações — os clipes, o log, as horas ouvindo e as rotas.

Nada aqui toca a `~/viking-wakeword/` nem o estado da ponte: tudo em `tmp_path`, com o HA falso.
"""

import io
import json
import os
import stat
import threading
import wave
import zipfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from lifeos.casa import registro
from lifeos.casa.ha import HA, Interruptor
from lifeos.casa.registro import ClipeInvalido, EstadoInvalido, Quase, Registro

SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 13, 15, 0, 0, tzinfo=UTC)  # 12:00 em São Paulo


def _wav(segundos=3.008, taxa=16_000, canais=1, largura=2) -> bytes:
    saida = io.BytesIO()
    with wave.open(saida, "wb") as arquivo:
        arquivo.setnchannels(canais)
        arquivo.setsampwidth(largura)
        arquivo.setframerate(taxa)
        arquivo.writeframes(b"\x01\x00" * canais * (largura // 2) * round(segundos * taxa))
    return saida.getvalue()


CLIPE = _wav()


class _HA:
    def __init__(self, ligado=True, falha=None):
        self.estado = ligado
        self.falha = falha
        self.perguntas = 0

    def ligado(self):
        self.perguntas += 1
        if self.falha is not None:
            raise self.falha
        return Interruptor(self.estado, "" if self.estado else "desligado")


def _reg(tmp_path, ha=None, agora=AGORA, fuso=SP):
    ha = ha or _HA()
    relogio = agora if callable(agora) else (lambda: agora)
    r = Registro(
        tmp_path / "wakeword" / "quase",
        tmp_path / "estado" / "ouvindo.json",
        ha,
        fuso,
        agora=relogio,
    )
    return r, ha


def _meta(**mudar):
    base = {
        "pico": 612,
        "ativou": False,
        "desfecho": "nenhum",
        "idade_ms": 1200,
        "boot": 7,
        "perdidos": 0,
    }
    return Quase(**{**base, **mudar})


def _linhas(r):
    caminho = r.pasta / registro.LOG
    return [json.loads(x) for x in caminho.read_text().splitlines()] if caminho.exists() else []


def _arquivos(raiz: Path) -> list[Path]:
    return sorted(p for p in raiz.rglob("*")) if raiz.exists() else []


# --- os clipes -----------------------------------------------------------------------------------


def test_ligado_guarda_o_clipe_e_uma_linha_so_com_a_lista_fechada(tmp_path):
    r, ha = _reg(tmp_path)
    assert r.quase(_meta(), CLIPE) == registro.GUARDADO
    assert ha.perguntas == 1
    (linha,) = _linhas(r)
    assert set(linha) == {
        "hora",
        "dia",
        "pico",
        "ativou",
        "desfecho",
        "boot",
        "perdidos",
        "clipe",
        "motivo",
    }
    # a hora é a da ponte menos a idade do clipe na fila da placa
    assert linha["hora"] == "2026-12-13T14:59:58.800Z"
    assert linha["dia"] == "2026-12-13"
    assert linha["clipe"] == "2026-12-13/145958Z_p612_a0.wav"
    assert linha["motivo"] is None
    assert (r.pasta / linha["clipe"]).read_bytes() == CLIPE


def test_o_interruptor_desligado_nao_escreve_nada(tmp_path):
    r, ha = _reg(tmp_path, ha=_HA(ligado=False))
    assert r.quase(_meta(), CLIPE) == registro.DESLIGADO
    assert ha.perguntas == 1  # desligado de verdade, não uma exceção do dublê
    assert _arquivos(tmp_path) == []


def test_o_ha_fora_do_ar_nao_escreve_nada(tmp_path):
    class _Http:
        def get(self, *_, **__):
            raise ConnectionError("o HA caiu")

    ha = HA("http://ha.exemplo", "TOKEN", "input_boolean.viking_voz", _Http())
    assert ha.ligado().ligado is False  # o HA de verdade fecha sozinho
    r, _ = _reg(tmp_path, ha=ha)
    assert r.quase(_meta(), CLIPE) == registro.DESLIGADO
    assert _arquivos(tmp_path) == []


def test_o_dublê_que_explode_tambem_fecha(tmp_path):
    r, ha = _reg(tmp_path, ha=_HA(falha=RuntimeError("x")))
    assert r.quase(_meta(), CLIPE) == registro.DESLIGADO
    assert ha.perguntas == 1
    assert _arquivos(tmp_path) == []


def test_o_teto_do_dia_vira_linha_sem_clipe(tmp_path, monkeypatch):
    monkeypatch.setattr(registro, "TETO_POR_DIA", 3)
    r, _ = _reg(tmp_path)
    resultados = [r.quase(_meta(pico=600 + n), CLIPE) for n in range(4)]
    assert resultados == [registro.GUARDADO] * 3 + [registro.SEM_CLIPE]
    linhas = _linhas(r)
    assert len(linhas) == 4
    assert linhas[-1]["clipe"] is None and linhas[-1]["motivo"] == "teto"
    assert len(list((r.pasta / "2026-12-13").glob("*.wav"))) == 3


def test_o_teto_e_por_dia_do_dono_e_o_dia_vira_no_fuso_dele(tmp_path, monkeypatch):
    monkeypatch.setattr(registro, "TETO_POR_DIA", 1)
    # 02:59:30Z do dia 14 é 23:59:30 do dia 13 em São Paulo
    r, _ = _reg(tmp_path, agora=datetime(2026, 12, 14, 3, 0, 30, tzinfo=UTC))
    assert r.quase(_meta(idade_ms=60_000), CLIPE) == registro.GUARDADO
    assert _linhas(r)[0]["dia"] == "2026-12-13"
    assert (r.pasta / "2026-12-13" / "025930Z_p612_a0.wav").exists()
    # um minuto depois já é o dia 14 dele: o teto recomeça
    assert r.quase(_meta(idade_ms=0), CLIPE) == registro.GUARDADO
    assert _linhas(r)[1]["dia"] == "2026-12-14"


def test_dois_clipes_no_mesmo_segundo_nao_se_sobrescrevem(tmp_path):
    r, _ = _reg(tmp_path)
    outro = _wav(segundos=2.0)
    assert r.quase(_meta(), CLIPE) == registro.GUARDADO
    assert r.quase(_meta(), outro) == registro.GUARDADO
    a, b = (linha["clipe"] for linha in _linhas(r))
    assert a != b and b.endswith("_2.wav")
    assert (r.pasta / a).read_bytes() == CLIPE and (r.pasta / b).read_bytes() == outro


def test_o_clipe_da_ativacao_leva_o_desfecho(tmp_path):
    r, _ = _reg(tmp_path)
    r.quase(_meta(pico=990, ativou=True, desfecho="silencio"), CLIPE)
    (linha,) = _linhas(r)
    assert (linha["ativou"], linha["desfecho"]) == (1, "silencio")
    assert linha["clipe"].endswith("_p990_a1.wav")


@pytest.mark.parametrize(
    "wav",
    [
        _wav(canais=2),
        _wav(taxa=8_000),
        _wav(largura=1),
        _wav(segundos=4.0),  # longo demais
        _wav(segundos=0.2),  # curto demais
        _wav()[:-100],  # truncado: o cabeçalho diz mais do que veio
        _wav() + b"\x00" * 64,  # sobra depois dos dados
        b"RIFF" + b"\x00" * 60,
        b"",
    ],
    ids=["estereo", "8khz", "8bits", "longo", "curto", "truncado", "sobra", "lixo", "vazio"],
)
def test_o_wav_errado_e_recusado_antes_do_ha_e_nada_se_escreve(tmp_path, wav):
    r, ha = _reg(tmp_path)
    with pytest.raises(ClipeInvalido):
        r.quase(_meta(), wav)
    assert ha.perguntas == 0
    assert _arquivos(tmp_path) == []


def test_o_teto_do_corpo_cabe_o_clipe_de_3s_e_nao_o_de_4s():
    assert len(CLIPE) <= registro.MAX_CLIPE < len(_wav(segundos=4.0))


def test_arquivos_600_e_pastas_700(tmp_path):
    antes = os.umask(0o022)
    try:
        r, _ = _reg(tmp_path)
        r.quase(_meta(), CLIPE)
        r.ouvindo(7, 60)
    finally:
        os.umask(antes)
    for caminho in _arquivos(tmp_path / "wakeword" / "quase") + _arquivos(tmp_path / "estado"):
        modo = stat.S_IMODE(caminho.stat().st_mode)
        assert modo == (0o700 if caminho.is_dir() else 0o600), caminho
    assert stat.S_IMODE((tmp_path / "wakeword" / "quase").stat().st_mode) == 0o700
    assert stat.S_IMODE((tmp_path / "estado").stat().st_mode) == 0o700


def test_um_log_aberto_demais_volta_a_600(tmp_path):
    r, _ = _reg(tmp_path)
    r.quase(_meta(), CLIPE)
    os.chmod(r.pasta / registro.LOG, 0o644)
    r.quase(_meta(), CLIPE)
    assert stat.S_IMODE((r.pasta / registro.LOG).stat().st_mode) == 0o600


# --- a query do /quase -------------------------------------------------------------------------


def _params(**mudar):
    base = {
        "pico": "612",
        "ativou": "0",
        "desfecho": "nenhum",
        "idade_ms": "1200",
        "boot": "4294967295",
        "perdidos": "0",
    }
    return {**base, **mudar}


def test_a_query_boa_vira_a_meta():
    assert registro.ler_quase(_params()) == Quase(612, False, "nenhum", 1200, 4294967295, 0)
    meta = registro.ler_quase(_params(ativou="1", desfecho="ninguem"))
    assert meta.ativou and meta.desfecho == "ninguem"


@pytest.mark.parametrize(
    "params",
    [
        _params(pico="1001"),
        _params(pico="-1"),
        _params(pico="6.5"),
        _params(pico="²"),  # o `isdigit` do Python diria que sim
        _params(pico="٦١٢"),  # dígitos árabes
        _params(pico=""),
        _params(ativou="2"),
        _params(ativou="1"),  # ativou com desfecho "nenhum"
        _params(desfecho="silencio"),  # não ativou com desfecho de ativação
        _params(desfecho="SENTINELA"),
        _params(idade_ms=str(registro.MAX_IDADE_MS + 1)),
        _params(boot="4294967296"),
        _params(perdidos="99999999999"),
        {**_params(), "texto": "oi"},
        {k: v for k, v in _params().items() if k != "boot"},
    ],
)
def test_a_query_fora_da_regua_e_recusada(params):
    with pytest.raises(ClipeInvalido):
        registro.ler_quase(params)


@pytest.mark.parametrize(
    "corpo",
    [
        b"",
        b"nao e json",
        b"[1, 2]",
        b'{"boot": 1}',
        b'{"boot": 1, "s": 2, "texto": "x"}',
        b'{"boot": true, "s": 2}',
        b'{"boot": 1, "s": 1.5}',
        b'{"boot": -1, "s": 2}',
        b'{"boot": 4294967296, "s": 2}',
        b'{"boot": 1, "s": 100000001}',
        b'{"boot": 1, "s": 2, "p": "' + b"x" * 300 + b'"}',
        b"\xff\xfe",
    ],
)
def test_o_ouvindo_fora_da_regua_e_recusado(corpo):
    with pytest.raises(ClipeInvalido):
        registro.ler_ouvindo(corpo)


def test_o_ouvindo_bom():
    assert registro.ler_ouvindo(b'{"boot": 4294967295, "s": 3600}') == (4294967295, 3600)


# --- as horas ouvindo --------------------------------------------------------------------------


def _total(r):
    return json.loads(r.estado.read_text())["total_s"]


def test_as_horas_somam_o_que_andou_em_cada_boot(tmp_path):
    r, _ = _reg(tmp_path)
    assert r.ouvindo(7, 60) == registro.CONTADO
    r.ouvindo(7, 120)
    r.ouvindo(7, 180)
    assert _total(r) == 180
    r.ouvindo(9, 60)  # a placa reiniciou: um boot novo conta desde o zero dele
    assert _total(r) == 240
    r.ouvindo(9, 30)  # menor que a marca: não soma negativo, e a marca não volta
    assert _total(r) == 240
    r.ouvindo(9, 90)
    assert _total(r) == 270


def test_uma_instancia_nova_le_o_total_salvo(tmp_path):
    r, _ = _reg(tmp_path)
    r.ouvindo(7, 600)
    outra, _ = _reg(tmp_path)
    outra.ouvindo(7, 660)
    assert _total(outra) == 660
    assert outra.resumo().total_s == 660


def test_desligado_as_horas_param_sem_zerar_e_voltam_do_mesmo_total(tmp_path):
    ha = _HA()
    r, _ = _reg(tmp_path, ha=ha)
    r.ouvindo(7, 600)
    ha.estado = False
    assert r.ouvindo(7, 660) == registro.DESLIGADO
    assert r.ouvindo(7, 720) == registro.DESLIGADO
    assert _total(r) == 600
    ha.estado = True
    r.ouvindo(7, 780)  # só o último minuto conta: o desligado não entra depois
    assert _total(r) == 660


def test_o_ha_fora_nao_conta_as_horas(tmp_path):
    r, _ = _reg(tmp_path, ha=_HA(falha=ConnectionError("x")))
    assert r.ouvindo(7, 600) == registro.DESLIGADO
    assert _total(r) == 0


def test_so_os_ultimos_boots_ficam(tmp_path):
    r, _ = _reg(tmp_path)
    for boot in range(registro.BOOTS_GUARDADOS + 3):
        r.ouvindo(boot, 10)
    boots = json.loads(r.estado.read_text())["boots"]
    assert len(boots) == registro.BOOTS_GUARDADOS
    assert "0" not in boots and str(registro.BOOTS_GUARDADOS + 2) in boots
    r.ouvindo(3, 20)  # um boot que ficou: reinserido no fim, não apagado na próxima rodada
    assert list(json.loads(r.estado.read_text())["boots"])[-1] == "3"


@pytest.mark.parametrize(
    "texto",
    [
        "nao e json",
        "[]",
        '{"total_s": -1, "boots": {}}',
        '{"total_s": 1, "boots": []}',
        '{"total_s": true, "boots": {}}',
        '{"total_s": 1, "boots": {"1": "x"}}',
    ],
)
def test_o_estado_estragado_erra_alto_e_nao_recomeca_do_zero(tmp_path, texto):
    r, _ = _reg(tmp_path)
    r.estado.parent.mkdir(parents=True)
    r.estado.write_text(texto)
    with pytest.raises(EstadoInvalido):
        r.ouvindo(7, 60)
    assert r.estado.read_text() == texto


def test_as_horas_de_duas_threads_nao_se_perdem(tmp_path):
    r, _ = _reg(tmp_path)
    erros: list[BaseException] = []

    def mandar(boot):
        try:
            for s in range(60, 660, 60):
                r.ouvindo(boot, s)
        except BaseException as exc:  # noqa: BLE001 - a exceção da thread volta ao teste
            erros.append(exc)

    threads = [threading.Thread(target=mandar, args=(b,)) for b in (1, 2, 3)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(10)
    assert erros == []
    assert _total(r) == 3 * 600


# --- o dono: resumo, pacote e apagar -----------------------------------------------------------


def test_o_resumo_conta_por_dia_do_dono(tmp_path, monkeypatch):
    monkeypatch.setattr(registro, "TETO_POR_DIA", 2)
    r, _ = _reg(tmp_path)
    r.quase(_meta(), CLIPE)
    r.quase(_meta(ativou=True, desfecho="silencio"), CLIPE)
    r.quase(_meta(perdidos=3), CLIPE)  # o teto: sem clipe
    r.ouvindo(7, 3600)
    ativacoes = tmp_path / "ativacoes.jsonl"
    ativacoes.write_text(
        '{"hora": "2026-12-13T14:00:00Z", "tipo": "acordou", "desfecho": "ouvindo"}\n'
        '{"hora": "2026-12-13T14:00:05Z", "tipo": "fala", "estado": "ok"}\n'
        '{"hora": "2026-12-13T02:00:00Z", "tipo": "acordou", "desfecho": "ouvindo"}\n'  # dia 12
        "linha quebrada\n"
    )
    resumo = r.resumo(ativacoes)
    assert resumo.total_s == 3600
    hoje = resumo.dias["2026-12-13"]
    assert (hoje.quase, hoje.ativou, hoje.clipes, hoje.sem_clipe) == (3, 1, 2, 1)
    assert resumo.clipes == 2 and resumo.bytes == 2 * len(CLIPE)
    assert resumo.perdidos == 3
    assert resumo.ativacoes["2026-12-13"] == 1 and resumo.ativacoes["2026-12-12"] == 1
    assert next(iter(resumo.dias)) == "2026-12-07" and len(resumo.dias) == 7


def test_o_resumo_sem_nada_ainda(tmp_path):
    r, _ = _reg(tmp_path)
    resumo = r.resumo()
    assert resumo.total_s == 0 and resumo.clipes == 0
    assert _arquivos(tmp_path) == []  # resumir não cria pasta


def test_o_pacote_leva_os_clipes_e_o_log_e_nada_de_fora(tmp_path):
    r, _ = _reg(tmp_path)
    r.quase(_meta(), CLIPE)
    fora = tmp_path / "segredo.txt"
    fora.write_text("SENTINELA")
    (r.pasta / "2026-12-13" / "link.wav").symlink_to(fora)
    (r.pasta / "solto.txt").write_text("SENTINELA")
    destino = tmp_path / "wakeword" / "pacotes"
    caminho = r.pacote(destino)
    assert caminho.parent == destino and caminho.name == "quase-20261213T150000Z.zip"
    assert stat.S_IMODE(caminho.stat().st_mode) == 0o600
    assert stat.S_IMODE(destino.stat().st_mode) == 0o700
    with zipfile.ZipFile(caminho) as zipado:
        assert sorted(zipado.namelist()) == ["2026-12-13/145958Z_p612_a0.wav", "quase.jsonl"]
        assert b"SENTINELA" not in b"".join(zipado.read(n) for n in zipado.namelist())
    with pytest.raises(FileExistsError):  # o mesmo segundo não sobrescreve o pacote
        r.pacote(destino)


def test_apagar_leva_so_a_pasta_quase(tmp_path):
    r, _ = _reg(tmp_path)
    r.quase(_meta(), CLIPE)
    r.ouvindo(7, 600)
    vizinho = tmp_path / "wakeword" / "real_positive" / "take.wav"
    vizinho.parent.mkdir(parents=True)
    vizinho.write_bytes(CLIPE)
    assert r.contar() == (1, len(CLIPE))
    r.apagar()
    assert not r.pasta.exists()
    assert vizinho.exists() and _total(r) == 600  # as horas ficam
    r.apagar()  # já apagada: nada a fazer


def test_apagar_recusa_uma_pasta_que_nao_e_a_quase(tmp_path):
    outra = tmp_path / "home"
    (outra / "x").mkdir(parents=True)
    r = Registro(outra, tmp_path / "e.json", _HA(), SP)
    with pytest.raises(ValueError):
        r.apagar()
    assert (outra / "x").exists()


def test_a_pasta_padrao_expande_o_til_antes(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("VIKING_QUASE_DIR", "~/x/quase")
    assert registro.pasta_padrao() == tmp_path / "x" / "quase"
    monkeypatch.delenv("VIKING_QUASE_DIR")
    assert registro.pasta_padrao() == tmp_path / "viking-wakeword" / "quase"
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path / "st"))
    assert registro.estado_padrao() == tmp_path / "st" / "viking-casa" / "ouvindo.json"


# --- as rotas (o servidor da ponte) ------------------------------------------------------------

TOKEN = "t" * 43
AUTH = {"Authorization": f"Bearer {TOKEN}"}
QUERY = "pico=612&ativou=0&desfecho=nenhum&idade_ms=1200&boot=7&perdidos=0"


def _servidor(r):
    from types import SimpleNamespace

    from lifeos.casa import servidor

    ponte = SimpleNamespace(_uma_por_vez=threading.Lock())
    return servidor.app(ponte, TOKEN, r), ponte


def _cliente(app):
    from starlette.testclient import TestClient

    return TestClient(app)


@pytest.mark.parametrize(
    "cabecalhos",
    [{}, {"Authorization": "Bearer errado"}, {"Authorization": TOKEN}],
    ids=["sem", "errado", "sem-bearer"],
)
def test_sem_o_token_nada_se_le_nem_se_escreve(tmp_path, cabecalhos):
    r, ha = _reg(tmp_path)
    app, _ = _servidor(r)
    c = _cliente(app)
    assert c.post(f"/quase?{QUERY}", content=CLIPE, headers=cabecalhos).status_code == 401
    assert (
        c.post("/ouvindo", content=b'{"boot": 7, "s": 60}', headers=cabecalhos).status_code == 401
    )
    assert ha.perguntas == 0
    assert _arquivos(tmp_path) == []


def test_a_rota_guarda_o_clipe_e_conta_as_horas(tmp_path):
    r, _ = _reg(tmp_path)
    app, _ = _servidor(r)
    c = _cliente(app)
    resposta = c.post(f"/quase?{QUERY}", content=CLIPE, headers=AUTH)
    assert (resposta.status_code, resposta.json()) == (200, {"estado": "guardado"})
    assert len(_linhas(r)) == 1
    resposta = c.post("/ouvindo", content=b'{"boot": 7, "s": 60}', headers=AUTH)
    assert (resposta.status_code, resposta.json()) == (200, {"estado": "contado"})
    assert _total(r) == 60


def test_a_hora_do_cruzamento_conta_da_chegada_e_nao_do_fim_do_envio(tmp_path):
    # C3 da H2r: tomada depois de ler o corpo, a hora atrasava o tempo do envio (1 a 4 s)
    atraso = timedelta(0)

    def corpo():
        nonlocal atraso
        yield CLIPE[:40_000]
        atraso = timedelta(seconds=5)  # o resto do clipe chega 5 s depois
        yield CLIPE[40_000:]

    r, _ = _reg(tmp_path, agora=lambda: AGORA + atraso)
    app, _ = _servidor(r)
    resposta = _cliente(app).post(f"/quase?{QUERY}", content=corpo(), headers=AUTH)
    assert resposta.json() == {"estado": "guardado"}
    assert atraso == timedelta(seconds=5)  # o corpo foi lido depois da chegada
    assert _linhas(r)[0]["hora"] == "2026-12-13T14:59:58.800Z"  # AGORA − idade_ms (1.200)


def test_o_clipe_grande_demais_e_413_sem_escrever(tmp_path):
    r, ha = _reg(tmp_path)
    app, _ = _servidor(r)
    c = _cliente(app)
    grande = CLIPE + b"\x00" * (registro.MAX_CLIPE + 1 - len(CLIPE))
    assert c.post(f"/quase?{QUERY}", content=grande, headers=AUTH).status_code == 413
    # sem o Content-Length (em pedaços), o teto também para a leitura
    assert (
        c.post(
            f"/quase?{QUERY}", content=iter([grande[:50_000], grande[50_000:]]), headers=AUTH
        ).status_code
        == 413
    )
    assert c.post("/ouvindo", content=b" " * 300, headers=AUTH).status_code == 413
    assert ha.perguntas == 0
    assert _arquivos(tmp_path) == []


@pytest.mark.parametrize(
    "query",
    [
        "pico=612",
        QUERY.replace("pico=612", "pico=1001"),
        QUERY + "&texto=oi",
        QUERY + "&pico=613",  # repetido
    ],
    ids=["faltam", "pico", "a-mais", "repetido"],
)
def test_a_query_fora_da_regua_e_400_sem_escrever(tmp_path, query):
    r, ha = _reg(tmp_path)
    app, _ = _servidor(r)
    resposta = _cliente(app).post(f"/quase?{query}", content=CLIPE, headers=AUTH)
    assert resposta.status_code == 400
    assert ha.perguntas == 0
    assert _arquivos(tmp_path) == []


def test_o_wav_errado_pela_rota_e_400(tmp_path):
    r, _ = _reg(tmp_path)
    app, _ = _servidor(r)
    assert (
        _cliente(app).post(f"/quase?{QUERY}", content=_wav(taxa=8_000), headers=AUTH).status_code
        == 400
    )
    assert _arquivos(tmp_path) == []


def test_com_a_vez_da_ponte_tomada_o_clipe_ainda_se_guarda(tmp_path):
    r, _ = _reg(tmp_path)
    app, ponte = _servidor(r)
    assert ponte._uma_por_vez.acquire(blocking=False)  # uma fala em curso
    try:
        c = _cliente(app)
        assert c.post(f"/quase?{QUERY}", content=CLIPE, headers=AUTH).json() == {
            "estado": "guardado"
        }
        assert c.post("/ouvindo", content=b'{"boot": 7, "s": 60}', headers=AUTH).json() == {
            "estado": "contado"
        }
    finally:
        ponte._uma_por_vez.release()


def test_o_disco_lento_nao_segura_o_estado_da_fala(tmp_path):
    entrou, solta = threading.Event(), threading.Event()
    ordem: list[str] = []

    class _Lento:
        def agora(self):
            return AGORA

        def quase(self, meta, wav, chegou):
            entrou.set()
            solta.wait(3)
            ordem.append("quase")
            return registro.GUARDADO

    app, _ = _servidor(_Lento())
    from starlette.testclient import TestClient

    with TestClient(app) as c:  # um laço só para os dois pedidos, como o uvicorn
        t = threading.Thread(target=lambda: c.post(f"/quase?{QUERY}", content=CLIPE, headers=AUTH))
        t.start()
        assert entrou.wait(3)
        assert c.get("/estado", headers=AUTH).status_code == 200
        ordem.append("estado")
        solta.set()
        t.join(5)
    assert ordem == ["estado", "quase"]


def test_sem_registro_montado_a_rota_responde_503(tmp_path):
    from types import SimpleNamespace

    from lifeos.casa import servidor

    app = servidor.app(SimpleNamespace(_uma_por_vez=threading.Lock()), TOKEN)
    c = _cliente(app)
    assert c.post(f"/quase?{QUERY}", content=CLIPE, headers=AUTH).status_code == 503
    assert c.post("/ouvindo", content=b'{"boot": 7, "s": 60}', headers=AUTH).status_code == 503


def test_o_estado_estragado_das_horas_e_500_e_o_arquivo_fica(tmp_path):
    r, _ = _reg(tmp_path)
    r.estado.parent.mkdir(parents=True)
    r.estado.write_text("estragado")
    app, _ = _servidor(r)
    resposta = _cliente(app).post("/ouvindo", content=b'{"boot": 7, "s": 60}', headers=AUTH)
    assert resposta.status_code == 500
    assert r.estado.read_text() == "estragado"


def test_o_viking_casa_monta_o_registro_com_o_ha_da_ponte():
    import ast
    import inspect

    from lifeos.casa import terminal

    arvore = ast.parse(inspect.getsource(terminal.servir))
    chamadas = [
        n
        for n in ast.walk(arvore)
        if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "app"
    ]
    assert len(chamadas) == 1 and len(chamadas[0].args) == 3
    assert ast.unparse(chamadas[0].args[2]) == "registro.Registro.padrao(ha)"


# --- os comandos do dono -----------------------------------------------------------------------


def _com_clipe(tmp_path):
    r, _ = _reg(tmp_path)
    r.quase(_meta(), CLIPE)
    r.ouvindo(7, 3 * 3600 + 5 * 60)
    return r


def test_o_registro_mostra_as_horas_os_dias_e_os_clipes(tmp_path, capsys):
    from lifeos.casa import terminal

    r = _com_clipe(tmp_path)
    assert terminal.mostrar_registro(reg=r) == 0
    saida = capsys.readouterr().out
    assert "Horas ouvindo" in saida and "3 h 05 min" in saida
    assert "Clipes guardados: 1" in saida
    assert "2026-12-13            1       0       1          0" in saida
    assert not (r.pasta.parent / "pacotes").exists()  # sem --pacote, nada se cria


def test_o_registro_com_pacote_cria_o_zip(tmp_path, capsys):
    from lifeos.casa import terminal

    r = _com_clipe(tmp_path)
    assert terminal.mostrar_registro(pacote=True, reg=r) == 0
    (zipado,) = (r.pasta.parent / "pacotes").glob("*.zip")
    assert str(zipado) in capsys.readouterr().out


def test_o_registro_com_o_estado_estragado_erra_alto(tmp_path, capsys):
    from lifeos.casa import terminal

    r, _ = _reg(tmp_path)
    r.estado.parent.mkdir(parents=True)
    r.estado.write_text("estragado")
    assert terminal.mostrar_registro(reg=r) == 1
    assert "horas ouvindo" in capsys.readouterr().err


def test_apagar_sem_terminal_recusa_mesmo_com_a_palavra(tmp_path, capsys):
    from lifeos.casa import terminal

    r = _com_clipe(tmp_path)
    perguntas: list[str] = []
    assert (
        terminal.apagar_registro(
            reg=r, interativo=lambda: False, perguntar=lambda t: perguntas.append(t) or "apagar"
        )
        == 1
    )
    assert perguntas == [] and r.contar()[0] == 1
    assert "terminal interativo" in capsys.readouterr().err


@pytest.mark.parametrize("resposta", ["", "sim", "Apagar", "apaga", "s"])
def test_apagar_com_outra_palavra_nao_apaga(tmp_path, resposta):
    from lifeos.casa import terminal

    r = _com_clipe(tmp_path)
    assert (
        terminal.apagar_registro(reg=r, interativo=lambda: True, perguntar=lambda _t: resposta) == 1
    )
    assert r.contar()[0] == 1


def test_apagar_com_a_palavra_apaga_so_os_clipes(tmp_path, capsys):
    from lifeos.casa import terminal

    r = _com_clipe(tmp_path)
    assert (
        terminal.apagar_registro(reg=r, interativo=lambda: True, perguntar=lambda _t: " apagar\n")
        == 0
    )
    assert not r.pasta.exists() and _total(r) == 3 * 3600 + 5 * 60
    saida = capsys.readouterr().out
    assert "1 clipes" in saida and "✅ apagado" in saida


def test_o_pacote_sem_o_registro_e_recusado(monkeypatch, capsys):
    import sys

    from lifeos import cli

    monkeypatch.setattr(sys, "argv", ["viking", "casa", "--pacote"])
    with pytest.raises(SystemExit) as saida:
        cli.main()
    assert saida.value.code == 2
    assert "--pacote só com --registro" in capsys.readouterr().err


def test_registro_e_apagar_nao_andam_juntos(monkeypatch, capsys):
    import sys

    from lifeos import cli

    monkeypatch.setattr(sys, "argv", ["viking", "casa", "--registro", "--apagar-registro"])
    with pytest.raises(SystemExit) as saida:
        cli.main()
    assert saida.value.code == 2
