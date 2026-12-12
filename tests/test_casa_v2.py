"""A ponte da V2 (D85, D88): a casa visível, o atalho, o cérebro do Haiku, a fala em fluxo e os tempos.

Nada aqui toca a rede: o HA, a Anthropic, o Gemini e o Whisper são dublês.
"""

import ast
import itertools
import json
import threading
from contextlib import contextmanager
from datetime import UTC, date, datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from lifeos.casa import aparelhos, cerebro, ponte
from lifeos.casa.aparelhos import AcaoRecusada, Aparelho, Casa, ListaInvalida, ler_lista
from lifeos.casa.cerebro import Cerebro, atalho
from lifeos.casa.ha import HA, Interruptor

INTERRUPTOR = "input_boolean.viking_voz"
LISTA = [
    {"id": "switch.luzes_natal", "nome": "luzes de natal", "comodo": "sala"},
    {"id": "light.estudio_1", "nome": "luz do estúdio 1", "apelidos": ["neewer um"]},
    {"id": "switch.aquecedor", "nome": "aquecedor", "confirmar": True},
]


# --- dublês --------------------------------------------------------------------------------------


class _Resposta:
    def __init__(self, status=200, dados=None):
        self.status_code = status
        self._dados = dados

    def json(self):
        return self._dados


class _Http:
    def __init__(self, estados=None, status_post=200, falha_post=None):
        self.estados = estados or {}
        self.status_post = status_post
        self.falha_post = falha_post
        self.posts: list[tuple[str, dict]] = []
        self.gets: list[str] = []

    def get(self, url, **_):
        ident = url.rsplit("/", 1)[-1]
        self.gets.append(ident)
        if ident not in self.estados:
            return _Resposta(404)
        return _Resposta(200, self.estados[ident])

    def post(self, url, json=None, **_):
        if self.falha_post is not None:
            raise self.falha_post
        self.posts.append((url.split("/api/services/", 1)[1], json))
        return _Resposta(self.status_post, [])


def _registro():
    feitos: list[tuple[str, dict]] = []

    @contextmanager
    def registrar(operacao, parametros):
        feitos.append((operacao, parametros))
        yield

    return registrar, feitos


def _casa(http=None):
    http = http or _Http()
    registrar, feitos = _registro()
    ha = HA("http://ha.exemplo", "TOKEN-SENTINELA", INTERRUPTOR, http)
    return Casa(ha, ler_lista(LISTA, INTERRUPTOR), registrar), http, feitos


# --- a lista fechada -----------------------------------------------------------------------------


@pytest.mark.parametrize(
    "item, motivo",
    [
        ({"id": INTERRUPTOR, "nome": "voz"}, "formato"),
        ({"id": "input_boolean.x", "nome": "x"}, "formato"),
        ({"id": "lock.porta", "nome": "porta"}, "formato"),
        ({"id": "light.a/../b", "nome": "x"}, "formato"),
        ({"id": "light.a", "nome": " "}, "sem nome"),
        ({"id": "light.a", "nome": "a", "confirmar": "sim"}, "true/false"),
        ({"id": "light.a", "nome": "a", "apelidos": "b"}, "apelidos"),
    ],
)
def test_a_lista_recusa_o_que_nao_e_luz_ou_tomada_bem_descrita(item, motivo):
    with pytest.raises(ListaInvalida, match=motivo):
        ler_lista([item], INTERRUPTOR)


def test_a_lista_recusa_o_interruptor_da_voz_mesmo_se_fosse_um_switch():
    with pytest.raises(ListaInvalida, match="interruptor"):
        ler_lista([{"id": "switch.viking_voz", "nome": "voz"}], "switch.viking_voz")


def test_a_lista_recusa_repetido_e_aceita_a_boa():
    with pytest.raises(ListaInvalida, match="repetido"):
        ler_lista([LISTA[0], LISTA[0]], INTERRUPTOR)
    lista = ler_lista(LISTA, INTERRUPTOR)
    assert [a.id for a in lista] == [i["id"] for i in LISTA]
    assert lista[1].nomes() == ("luz do estúdio 1", "neewer um")
    assert lista[2].confirmar is True


def test_sem_o_arquivo_nenhum_aparelho(tmp_path):
    assert aparelhos.carregar(tmp_path, INTERRUPTOR) == ()
    (tmp_path / aparelhos.ARQUIVO).write_text(json.dumps(LISTA))
    assert len(aparelhos.carregar(tmp_path, INTERRUPTOR)) == 3


# --- agir e ler --------------------------------------------------------------------------------


def test_agir_fora_da_lista_nao_chega_a_rede_nem_ao_registro():
    casa, http, feitos = _casa()
    for ident in (INTERRUPTOR, "light.outra", "switch.luzes_natal/../x", None):
        with pytest.raises(AcaoRecusada, match="lista"):
            casa.agir(ident, "ligar")
    assert http.posts == [] and feitos == []


def test_agir_usa_o_dominio_do_aparelho_e_registra():
    casa, http, feitos = _casa()
    casa.agir("switch.luzes_natal", "ligar")
    casa.agir("light.estudio_1", "ligar", 40)
    casa.agir("light.estudio_1", "desligar")
    assert http.posts == [
        ("switch/turn_on", {"entity_id": "switch.luzes_natal"}),
        ("light/turn_on", {"entity_id": "light.estudio_1", "brightness_pct": 40}),
        ("light/turn_off", {"entity_id": "light.estudio_1"}),
    ]
    assert [f[0] for f in feitos] == ["casa.agir"] * 3


@pytest.mark.parametrize(
    "ident, acao, brilho",
    [
        ("switch.luzes_natal", "ligar", 50),  # brilho numa tomada
        ("light.estudio_1", "desligar", 50),  # brilho num desligar
        ("light.estudio_1", "ligar", 0),
        ("light.estudio_1", "ligar", 101),
        ("light.estudio_1", "ligar", True),
        ("light.estudio_1", "trancar", None),
    ],
)
def test_agir_recusa_antes_da_rede_o_que_nao_e_ligar_desligar_ou_brilho_valido(ident, acao, brilho):
    casa, http, _ = _casa()
    with pytest.raises(AcaoRecusada):
        casa.agir(ident, acao, brilho)
    assert http.posts == []


def test_o_ha_que_nao_responde_e_incerta_e_o_que_recusa_nao():
    casa, _, _ = _casa(_Http(falha_post=TimeoutError("http://ha.exemplo:8123 SENTINELA")))
    with pytest.raises(AcaoRecusada) as erro:
        casa.agir("switch.luzes_natal", "ligar")
    assert erro.value.incerta and "SENTINELA" not in str(erro.value)
    casa, _, _ = _casa(_Http(status_post=401))
    with pytest.raises(AcaoRecusada, match="token") as erro:
        casa.agir("switch.luzes_natal", "ligar")
    assert not erro.value.incerta


def test_os_estados_so_da_lista_com_brilho_em_porcentagem():
    http = _Http(
        {
            "switch.luzes_natal": {"state": "on"},
            "light.estudio_1": {"state": "on", "attributes": {"brightness": 255}},
            "switch.aquecedor": {"state": "unavailable"},
        }
    )
    casa, _, _ = _casa(http)
    estados = casa.estados()
    assert [(e.aparelho.id, e.ligado, e.brilho) for e in estados] == [
        ("switch.luzes_natal", True, None),
        ("light.estudio_1", True, 100),
        ("switch.aquecedor", None, None),
    ]
    assert sorted(http.gets) == sorted(i["id"] for i in LISTA)


def test_so_o_modulo_dos_aparelhos_chama_os_servicos_do_ha():
    raiz = Path(aparelhos.__file__).parent
    quem = sorted(
        arquivo.name
        for arquivo in raiz.glob("*.py")
        if any(
            isinstance(no, ast.Constant)
            and isinstance(no.value, str)
            and "/api/services" in no.value
            for no in ast.walk(ast.parse(arquivo.read_text()))
        )
        or "/api/services/{" in arquivo.read_text()
    )
    assert quem == ["aparelhos.py"]


# --- o atalho ----------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fala, esperado",
    [
        ("Liga as luzes de natal", ("switch.luzes_natal", "ligar")),
        ("Vicky, pode ligar as luzes de Natal para mim?", ("switch.luzes_natal", "ligar")),
        ("apaga a luz do estúdio 1.", ("light.estudio_1", "desligar")),
        ("Viking, acende neewer um, por favor", ("light.estudio_1", "ligar")),
        ("desliga o aquecedor", ("switch.aquecedor", "desligar")),
    ],
)
def test_o_atalho_reconhece_verbo_e_nome_da_lista(fala, esperado):
    achado = atalho(fala, ler_lista(LISTA, INTERRUPTOR))
    assert achado is not None and (achado[0].id, achado[1]) == esperado


@pytest.mark.parametrize(
    "fala",
    [
        "o que eu tenho amanhã?",
        "liga",
        "liga as luzes de natal e apaga a do estúdio",
        "liga a luz",  # nenhum nome exato
        "liga as luzes de natal amanhã às oito",
        "qual é a capital da Austrália?",
    ],
)
def test_o_atalho_deixa_ao_modelo_o_que_nao_e_exatamente_um_aparelho(fala):
    assert atalho(fala, ler_lista(LISTA, INTERRUPTOR)) is None


def test_o_atalho_nao_escolhe_entre_dois_aparelhos_com_o_mesmo_nome():
    lista = ler_lista(
        [{"id": "light.a", "nome": "luz"}, {"id": "light.b", "nome": "x", "apelidos": ["luz"]}],
        INTERRUPTOR,
    )
    assert atalho("liga a luz", lista) is None


# --- o cérebro -----------------------------------------------------------------------------------


def _texto(t):
    return SimpleNamespace(type="text", text=t)


def _uso(ident, nome, entrada):
    return SimpleNamespace(type="tool_use", id=ident, name=nome, input=entrada)


class _Fluxo:
    def __init__(self, pedacos, final):
        self.pedacos, self.final = pedacos, final

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def __iter__(self):
        for p in self.pedacos:
            yield _texto(p) if isinstance(p, str) else p

    def get_final_message(self):
        return self.final


class _Anthropic:
    """Cada `stream` devolve o próximo roteiro: (pedaços de texto, conteúdo final, stop_reason)."""

    def __init__(self, roteiros):
        self.roteiros = list(roteiros)
        self.pedidos: list[dict] = []
        self.messages = self

    def stream(self, **pedido):
        self.pedidos.append(json.loads(json.dumps(pedido, default=lambda o: vars(o))))
        passo = self.roteiros.pop(0)
        if isinstance(passo, BaseException):
            raise passo
        pedacos, conteudo, parada = passo
        if not conteudo and parada == "end_turn":  # a resposta final traz o texto que fluiu
            conteudo = [_texto("".join(p for p in pedacos if isinstance(p, str)))]
        final = SimpleNamespace(
            content=conteudo,
            stop_reason=parada,
            usage=SimpleNamespace(input_tokens=1000, output_tokens=100),
        )
        return _Fluxo(pedacos, final)


def _cerebro(roteiros, http=None, eventos=None, **extra):
    casa, http, feitos = _casa(http)
    cliente = _Anthropic(roteiros)
    agora = datetime(2026, 12, 12, 11, 0, tzinfo=UTC)
    c = Cerebro(
        cliente,
        casa,
        eventos or (lambda dia: [{"titulo": "dentista", "inicio": "15:00", "fim": "16:00"}]),
        agora=lambda: agora,
        **extra,
    )
    return c, cliente, http, feitos


def test_o_modelo_ve_a_casa_age_pela_lista_e_a_fala_sai_em_frases():
    c, cliente, http, _ = _cerebro(
        [
            (
                [],
                [_uso("t1", "casa_agir", {"entidade": "switch.luzes_natal", "acao": "ligar"})],
                "tool_use",
            ),
            (["Pronto, liguei as luzes", " de natal. Mais", " algo?"], [_texto("x")], "end_turn"),
        ],
        http=_Http({"switch.luzes_natal": {"state": "off"}}),
    )
    frases = list(c.responder("pode ligar aquelas luzinhas da sala pra mim?"))
    assert frases == ["Pronto, liguei as luzes de natal.", "Mais algo?"]
    assert http.posts == [("switch/turn_on", {"entity_id": "switch.luzes_natal"})]
    sistema = cliente.pedidos[0]["system"]
    assert "switch.luzes_natal | luzes de natal | sala" in sistema
    fala = cliente.pedidos[0]["messages"][0]["content"]
    assert fala.startswith("[agora: sábado, 12/12/2026") and "switch.luzes_natal: desligado" in fala
    assert fala.endswith("pode ligar aquelas luzinhas da sala pra mim?")
    assert cliente.pedidos[0]["model"] == "claude-haiku-5-5"
    assert cliente.pedidos[0]["output_config"] == {"effort": "medium"}
    resultado = cliente.pedidos[1]["messages"][-1]["content"][0]
    assert resultado["tool_use_id"] == "t1" and json.loads(resultado["content"]) == {"ok": True}
    assert not c.falhou


def test_o_modelo_nao_alcanca_um_aparelho_fora_da_lista():
    c, cliente, http, feitos = _cerebro(
        [
            (
                [],
                [_uso("t1", "casa_agir", {"entidade": INTERRUPTOR, "acao": "desligar"})],
                "tool_use",
            ),
            (["Esse eu não alcanço."], [], "end_turn"),
        ]
    )
    assert list(c.responder("desliga a voz")) == ["Esse eu não alcanço."]
    assert http.posts == [] and feitos == []
    assert "lista" in cliente.pedidos[1]["messages"][-1]["content"][0]["content"]


def test_a_agenda_vai_ao_modelo_so_lida():
    pedidos_de_dia: list[date] = []

    def eventos(dia):
        pedidos_de_dia.append(dia)
        return [{"titulo": "dentista", "inicio": "15:00", "fim": "16:00"}]

    c, cliente, _, _ = _cerebro(
        [
            ([], [_uso("t1", "agenda", {"dia": "2026-12-13"})], "tool_use"),
            (["Amanhã você tem dentista às três."], [], "end_turn"),
        ],
        eventos=eventos,
    )
    assert list(c.responder("o que eu tenho amanhã?")) == ["Amanhã você tem dentista às três."]
    assert pedidos_de_dia == [date(2026, 12, 13)]
    assert "dentista" in cliente.pedidos[1]["messages"][-1]["content"][0]["content"]


def test_o_atalho_age_sem_o_modelo():
    c, cliente, http, _ = _cerebro([])
    assert list(c.responder("Viking, liga as luzes de natal")) == ["Pronto, liguei luzes de natal."]
    assert http.posts == [("switch/turn_on", {"entity_id": "switch.luzes_natal"})]
    assert cliente.pedidos == []


def test_o_aparelho_marcado_pergunta_e_so_o_sim_executa():
    c, _, http, _ = _cerebro(
        [
            (
                [],
                [_uso("t1", "casa_agir", {"entidade": "switch.aquecedor", "acao": "ligar"})],
                "tool_use",
            ),
            (["Confirma ligar o aquecedor?"], [], "end_turn"),
        ]
    )
    assert list(c.responder("liga o aquecedor")) == ["Confirma ligar o aquecedor?"]
    assert http.posts == []
    assert list(c.responder("sim")) == ["Feito."]
    assert http.posts == [("switch/turn_on", {"entity_id": "switch.aquecedor"})]
    assert list(c.responder("sim")) != ["Feito."] or len(http.posts) == 1


def test_qualquer_outra_fala_cancela_a_confirmacao():
    c, _, http, _ = _cerebro(
        [
            (
                [],
                [_uso("t1", "casa_agir", {"entidade": "switch.aquecedor", "acao": "ligar"})],
                "tool_use",
            ),
            (["Confirma?"], [], "end_turn"),
            (["Ok, não liguei."], [], "end_turn"),
        ]
    )
    list(c.responder("liga o aquecedor"))
    assert list(c.responder("não, deixa")) == ["Ok, não liguei."]
    assert c.pendente is None and http.posts == []


def test_o_erro_da_anthropic_vira_a_frase_e_o_log_so_a_classe(caplog):
    c, _, _, _ = _cerebro([ConnectionError("SENTINELA chave sk-ant")])
    with caplog.at_level("INFO"):
        assert list(c.responder("qual a capital da Austrália?")) == [cerebro.PENSAR_FORA]
    assert c.falhou and "SENTINELA" not in caplog.text


def test_o_teto_do_dia_para_antes_do_modelo():
    c, cliente, _, _ = _cerebro([(["Camberra."], [], "end_turn")], teto_dia_usd=0.0001)
    assert list(c.responder("qual a capital da Austrália?")) == ["Camberra."]
    assert c.gasto_de_hoje() == pytest.approx((1000 * 0.10 + 100 * 0.50) / 1e6)
    assert list(c.responder("e da França?")) == [cerebro.TETO_ESTOURADO]
    assert len(cliente.pedidos) == 1 and c.falhou


def test_a_conversa_continua_e_zera_depois_de_parada():
    relogio = SimpleNamespace(agora=1000.0)
    c, cliente, _, _ = _cerebro(
        [(["Camberra."], [], "end_turn"), (["Paris."], [], "end_turn"), (["Oi."], [], "end_turn")],
        relogio=lambda: relogio.agora,
    )
    list(c.responder("capital da Austrália?"))
    list(c.responder("e da França?"))
    assert [m["role"] for m in cliente.pedidos[1]["messages"]] == ["user", "assistant", "user"]
    relogio.agora += cerebro.INATIVA_S + 1
    list(c.responder("oi"))
    assert len(cliente.pedidos[2]["messages"]) == 1


# --- a ponte do PC -------------------------------------------------------------------------------


class _HAPonte:
    def __init__(self, ligado=True):
        self.interruptor = Interruptor(ligado, "" if ligado else "desligado")

    def ligado(self):
        return self.interruptor


class _Cronometro:
    def __init__(self):
        self.agora = 0.0
        self.trava = threading.Lock()

    def __call__(self):
        with self.trava:
            self.agora += 0.010
            return self.agora


def _ponte_do_pc(ouvido_texto="liga as luzes de natal", frases=("Pronto.",), falhou=False):
    ouvidos, falados = [], []

    class Ouvido:
        def ouvir(self, wav):
            ouvidos.append(wav)
            return ouvido_texto

    class Cer:
        def __init__(self):
            self.falhou = False

        def responder(self, texto):
            self.falhou = falhou
            yield from frases

    class Fala:
        def frases(self, itens):
            for f in itens:
                falados.append(f)
                yield f.encode()

    tocados = []

    def tocar(pedacos):
        dado = b"".join(pedacos)
        tocados.append(dado)
        return len(dado)

    p = ponte.PonteDoPC(Ouvido(), Cer(), Fala(), _HAPonte(), tocar, cronometro=_Cronometro())
    return p, ouvidos, falados, tocados


def test_a_ponte_do_pc_ouve_pensa_e_fala_e_deixa_os_tempos_sem_texto(caplog):
    p, _, falados, tocados = _ponte_do_pc(frases=("SENTINELA um.", "SENTINELA dois."))
    with caplog.at_level("INFO", logger="viking.casa"):
        resultado = p.falou(b"wav")
    assert (resultado.estado, resultado.origem) == ("ok", "viking")
    assert falados == ["SENTINELA um.", "SENTINELA dois."]
    assert tocados == [b"SENTINELA um.SENTINELA dois."]
    linha = next(r.getMessage() for r in caplog.records if "tempos:" in r.getMessage())
    assert linha.split(" ")[3] == "botao"
    etapas = dict(e.split("=") for e in linha.split(" ")[4:])
    assert {"interruptor", "ouvir", "pensar", "fala_inicio", "fala", "total"} <= set(etapas)
    assert "SENTINELA" not in caplog.text


def test_a_ponte_do_pc_sem_fala_nao_pensa_e_o_erro_do_cerebro_acende_o_erro():
    p, _, falados, _ = _ponte_do_pc(ouvido_texto="  ")
    assert p.falou(b"wav").estado == "vazio" and falados == []
    p, _, _, _ = _ponte_do_pc(frases=(cerebro.PENSAR_FORA,), falhou=True)
    assert p.falou(b"wav").estado == "erro"


def test_a_ponte_do_pc_com_o_interruptor_desligado_nem_ouve():
    p, ouvidos, _, _ = _ponte_do_pc()
    p.ha = _HAPonte(ligado=False)
    assert p.falou(b"wav").estado == "desligado" and ouvidos == []


def test_dois_toques_na_ponte_do_pc_nao_aprovam_nada():
    p, _, _, _ = _ponte_do_pc()
    assert p.tocou_duas_vezes().estado == "nada"


def test_adiantado_entrega_na_ordem_e_sobe_o_erro_de_quem_produz():
    def produz():
        yield 1
        yield 2
        raise ValueError("no meio")

    saida = []
    with pytest.raises(ValueError, match="no meio"):
        saida.extend(ponte.adiantado(produz()))
    assert saida == [1, 2]


# --- os eventos falados --------------------------------------------------------------------------


def test_os_eventos_vao_ao_cerebro_no_fuso_do_dono_e_limpos():
    from zoneinfo import ZoneInfo

    from lifeos.calendar.service import Evento
    from lifeos.casa.terminal import eventos_falados

    eventos = [
        Evento("1", "call\x1b[2J", "2026-12-13T13:00:00+00:00", "2026-12-13T13:30:00+00:00"),
        Evento("2", "feriado", "2026-12-13", "2026-12-14", dia_inteiro=True),
    ]
    assert eventos_falados(eventos, ZoneInfo("America/Sao_Paulo")) == [
        {"titulo": "call[2J", "inicio": "10:00", "fim": "10:30"},
        {"titulo": "feriado", "inicio": "dia todo", "fim": ""},
    ]


def test_ouvir_recusa_o_que_nao_e_o_wav_do_aparelho_e_o_silencio_nao_chega_ao_modelo():
    import io
    import wave

    from lifeos.assistant.voz import AudioInvalido
    from lifeos.casa.ouvir import Ouvido

    chamadas = []

    class Modelo:
        def transcribe(self, audio, **opcoes):
            chamadas.append(opcoes)
            return [SimpleNamespace(text=" Liga as luzes.\x07")], None

    ouvido = Ouvido(Modelo())
    with pytest.raises(AudioInvalido):
        ouvido.ouvir(b"nao e wav")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16_000)
        w.writeframes(b"\x00\x00" * 16_000)
    assert ouvido.ouvir(buf.getvalue()) == "" and chamadas == []


def test_aparelho_e_luz_pelo_dominio():
    assert Aparelho("light.a", "a").luz and not Aparelho("switch.a", "a").luz


class _Recusa400(Exception):
    status_code = 400
    message = "messages.1.content.0: campo X inválido"


def test_a_conversa_recusada_pela_api_tenta_de_novo_sem_o_historico(caplog):
    c, cliente, _, _ = _cerebro(
        [(["Camberra."], [], "end_turn"), _Recusa400(), (["Paris."], [], "end_turn")]
    )
    list(c.responder("capital da Austrália?"))
    with caplog.at_level("INFO"):
        assert list(c.responder("e da França?")) == ["Paris."]
    assert not c.falhou
    assert len(cliente.pedidos[2]["messages"]) == 1  # a 2ª tentativa foi sem a conversa
    assert "campo X" in caplog.text


def test_a_recusa_sem_historico_nao_repete_e_fala_o_erro():
    c, cliente, _, _ = _cerebro([_Recusa400(), (["nunca"], [], "end_turn")])
    assert list(c.responder("oi")) == [cerebro.PENSAR_FORA]
    assert len(cliente.pedidos) == 1 and c.falhou


def test_a_fala_junta_o_comeco_antes_de_tocar():
    from lifeos.casa import fala as fala_mod

    pequenos = [b"\x00" * 1920] * 10  # 10 pedaços de 40 ms

    class F(fala_mod.Fala):
        def __init__(self):
            pass

        def _pedacos(self, texto):
            yield from pequenos

    saida = list(F().frase("oi"))
    assert len(saida[0]) >= fala_mod.INICIO_BYTES
    assert b"".join(saida) == b"".join(pequenos)
    assert list(F().frase("oi")) == saida


def test_a_resposta_vazia_nao_entra_na_conversa_e_o_dono_ouve_que_nao_entendeu():
    c, cliente, _, _ = _cerebro(
        [
            (["Camberra."], [], "end_turn"),
            ([], [_texto("  ")], "end_turn"),
            (["Paris."], [], "end_turn"),
        ]
    )
    list(c.responder("capital da Austrália?"))
    assert list(c.responder("hmm")) == [cerebro.NAO_ENTENDI]
    list(c.responder("e da França?"))
    papeis = [m["role"] for m in cliente.pedidos[2]["messages"]]
    assert papeis == ["user", "assistant", "user"]  # a fala vazia ficou fora


def test_a_ferramenta_sem_resultado_nao_entra_na_conversa():
    c, cliente, _, _ = _cerebro(
        [
            (
                ["Vou ver."],
                [_texto("Vou ver."), _uso("t1", "agenda", {"dia": "2026-12-13"})],
                "max_tokens",
            ),
            (["Paris."], [], "end_turn"),
        ]
    )
    list(c.responder("o que tenho amanhã?"))
    list(c.responder("e a capital da França?"))
    assert len(cliente.pedidos[1]["messages"]) == 1


def test_a_conversa_nunca_e_cortada_pelo_comeco_passou_do_teto_recomeca():
    voltas = cerebro.MAX_HISTORICO // 2 + 2
    c, cliente, _, _ = _cerebro([([f"R{i}."], [], "end_turn") for i in range(voltas)])
    for i in range(voltas):
        list(c.responder(f"pergunta {i}"))
    pedidos = [p["messages"] for p in cliente.pedidos]
    for antes, depois in itertools.pairwise(pedidos):
        # ou a conversa continua com o começo intacto, ou recomeça do zero; nunca um meio-termo
        assert depois[: len(antes)] == antes or len(depois) == 1
    assert [len(m) for m in pedidos][:3] == [1, 3, 5]
    assert len(pedidos[-1]) == 1


def test_o_produtor_adiantado_para_quando_a_fala_acaba():
    import time as _t

    produzidos = []

    def lento():
        for i in range(100):
            produzidos.append(i)
            _t.sleep(0.01)
            yield i

    a = ponte.Adiantado(lento())
    primeiro = next(iter(a))
    a.parar()
    parou_em = len(produzidos)
    _t.sleep(0.05)
    assert primeiro == 0 and len(produzidos) == parou_em < 100


def test_um_400_no_meio_do_turno_zera_a_conversa():
    c, cliente, _, _ = _cerebro(
        [
            (["Camberra."], [], "end_turn"),
            ([], [_uso("t1", "agenda", {"dia": "2026-12-13"})], "tool_use"),
            _Recusa400(),
            (["Oi."], [], "end_turn"),
        ]
    )
    list(c.responder("capital da Austrália?"))
    assert list(c.responder("o que tenho amanhã?")) == [cerebro.PENSAR_FORA]
    list(c.responder("oi"))
    assert len(cliente.pedidos[3]["messages"]) == 1


def test_a_acao_que_pode_ter_chegado_vai_ao_modelo_como_incerta():
    c, cliente, _, _ = _cerebro(
        [
            (
                [],
                [_uso("t1", "casa_agir", {"entidade": "switch.luzes_natal", "acao": "ligar"})],
                "tool_use",
            ),
            (["Não sei se liguei."], [], "end_turn"),
        ],
        http=_Http(falha_post=TimeoutError("sem resposta")),
    )
    list(c.responder("pode ligar aquelas luzinhas?"))
    resultado = json.loads(cliente.pedidos[1]["messages"][-1]["content"][0]["content"])
    assert resultado["incerta"] is True


def test_o_texto_de_sistema_nao_muda_entre_as_falas_mesmo_com_a_casa_mudando():
    http = _Http({"switch.luzes_natal": {"state": "off"}})
    relogio = SimpleNamespace(t=datetime(2026, 12, 12, 11, 0, tzinfo=UTC))
    casa, _, _ = _casa(http)
    cliente = _Anthropic([(["Um."], [], "end_turn"), (["Dois."], [], "end_turn")])
    c = Cerebro(cliente, casa, lambda d: [], agora=lambda: relogio.t)
    list(c.responder("primeira"))
    http.estados["switch.luzes_natal"] = {"state": "on"}
    relogio.t = relogio.t.replace(minute=7)
    list(c.responder("segunda"))
    primeiro, segundo = cliente.pedidos
    assert primeiro["system"] == segundo["system"]
    assert segundo["messages"][: len(primeiro["messages"])] == primeiro["messages"]
    assert "11:07" in segundo["messages"][-1]["content"]
    assert "switch.luzes_natal: ligado" in segundo["messages"][-1]["content"]


def test_o_atalho_nao_entra_na_conversa():
    c, cliente, _, _ = _cerebro([(["Oi."], [], "end_turn")])
    list(c.responder("liga as luzes de natal"))
    list(c.responder("tudo bem?"))
    assert len(cliente.pedidos) == 1 and len(cliente.pedidos[0]["messages"]) == 1
