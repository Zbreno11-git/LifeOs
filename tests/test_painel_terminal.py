"""O `viking painel --preparar`, o `--conferir` e o comando (D77, P2).

O `--preparar` é o único lugar que lê a lista inteira do HA, e só a mostra no terminal do dono. O
token entra sem eco (nunca pelo argv) e nunca é dito de volta.
"""

from __future__ import annotations

import json
import stat
from datetime import date
from types import SimpleNamespace

import pytest

from lifeos.painel import config, terminal
from lifeos.painel.config import Entidade
from lifeos.painel.fonte import Aparelho, Compromisso, Dispositivo, FonteFora, Lembrete

MARCA = "marca-falsa-do-ha"
HA_URL = "http://ha.casa-do-dono.exemplo:8123"
CASA = [
    {"entity_id": "light.sala", "attributes": {"friendly_name": "Luz da sala"}},
    {"entity_id": "switch.aquecedor", "attributes": {"friendly_name": "Aquecedor"}},
    {"entity_id": "light.estudio", "attributes": {"friendly_name": "Estúdio"}},
    {"entity_id": "lock.porta", "attributes": {"friendly_name": "Porta"}},
]
# Pelo nome: 1. Aquecedor, 2. Estúdio, 3. Luz da sala


class Resposta:
    def __init__(self, codigo=200, corpo=None):
        self.status_code = codigo
        self._corpo = corpo

    def json(self):
        return self._corpo


class Http:
    def __init__(self, resposta=None):
        self.pedidos = []
        self.resposta = resposta if resposta is not None else Resposta(corpo=CASA)

    def get(self, url, **kw):
        self.pedidos.append((url, kw))
        if isinstance(self.resposta, Exception):
            raise self.resposta
        return self.resposta


class Terminal:
    """As respostas do dono, na ordem; o que foi dito fica em `dito`."""

    def __init__(self, respostas, token=MARCA):
        self.respostas = list(respostas)
        self.token = token
        self.dito: list[str] = []
        self.perguntas: list[str] = []

    def perguntar(self, texto):
        self.perguntas.append(texto)
        assert self.respostas, f"pergunta a mais: {texto}"
        return self.respostas.pop(0)

    def segredo(self, texto):
        self.perguntas.append(texto)
        return self.token

    def dizer(self, texto):
        self.dito.append(texto)

    def tudo(self):
        return "\n".join(self.dito + self.perguntas)


def rodar(tmp_path, respostas, *, http=None, token=MARCA):
    t = Terminal(respostas, token)
    http = http or Http()
    base = tmp_path / "viking-painel"
    codigo = terminal.preparar(
        perguntar=t.perguntar, segredo=t.segredo, dizer=t.dizer, http=http, base=base
    )
    return codigo, t, http, base


def test_preparar_grava_fechado_so_o_que_o_dono_marcou_na_ordem_dele(tmp_path):
    codigo, t, http, base = rodar(tmp_path, [HA_URL, "3, 1", "https://ponte.exemplo:8765", ""])
    assert codigo == 0 and t.respostas == []
    cfg = config.carregar(base)  # o próprio `carregar` exige 700/600
    assert cfg.entidades == (
        Entidade("light.sala", "Luz da sala"),
        Entidade("switch.aquecedor", "Aquecedor"),
    )
    assert (cfg.ha_url, cfg.ha_token, cfg.ponte_url) == (
        HA_URL,
        MARCA,
        "https://ponte.exemplo:8765",
    )
    assert stat.S_IMODE((base / config.ARQUIVO).stat().st_mode) == 0o600
    ((url, kw),) = http.pedidos
    assert url == f"{HA_URL}/api/states" and kw["headers"] == {"Authorization": f"Bearer {MARCA}"}
    assert MARCA not in t.tudo()  # o token nunca é dito de volta
    assert "Porta" not in t.tudo() and "lock.porta" not in t.tudo()  # só luzes e tomadas


def test_preparar_sem_endereco_usa_o_do_encaminhamento_ssh(tmp_path):
    codigo, t, http, base = rodar(tmp_path, ["", "2", ""])
    assert codigo == 0
    assert config.carregar(base).ha_url == "http://127.0.0.1:8124"
    assert http.pedidos[0][0] == "http://127.0.0.1:8124/api/states"
    assert "ssh -N -L 127.0.0.1:8124:127.0.0.1:8123 home-server" in t.tudo()
    assert config.carregar(base).ponte_url == ""  # sem ponte: não pergunta o certificado


@pytest.mark.parametrize(
    ("resposta", "codigo", "trecho"),
    [
        (ConnectionError(f"{HA_URL} recusou {MARCA}"), 1, "não respondeu"),
        (Resposta(401), 1, "recusou o token"),
        (Resposta(corpo=[{"entity_id": "lock.porta"}]), 1, "não tem luz nem tomada"),
    ],
)
def test_preparar_com_o_ha_fora_nao_grava_nada_e_nao_vaza(tmp_path, resposta, codigo, trecho):
    saida, t, _, base = rodar(tmp_path, [HA_URL], http=Http(resposta))
    assert saida == codigo and trecho in t.tudo()
    assert not base.exists()
    assert MARCA not in t.tudo()


def test_preparar_sem_token_ou_com_endereco_torto_nao_chega_a_rede(tmp_path):
    saida, _, http, base = rodar(tmp_path, [HA_URL], token="   ")
    assert saida == 2 and http.pedidos == [] and not base.exists()
    saida, t, http, base = rodar(tmp_path, ["casa:8123"])
    assert saida == 2 and http.pedidos == [] and not base.exists()
    assert MARCA not in t.tudo()


def test_preparar_repete_a_pergunta_ate_virem_numeros_da_lista(tmp_path):
    codigo, t, _, base = rodar(tmp_path, [HA_URL, "", "todas", "0", "4", "1;2 2", ""])
    assert codigo == 0
    assert [e.id for e in config.carregar(base).entidades] == ["switch.aquecedor", "light.estudio"]
    assert t.dito.count("Não entendi: digite números da lista, por exemplo 1, 3, 4.") == 4


def test_preparar_de_novo_pergunta_antes_e_o_enter_no_token_mantem_o_guardado(tmp_path):
    rodar(tmp_path, [HA_URL, "1", "https://ponte.exemplo:8765", "/pasta/cert.pem"])
    base = tmp_path / "viking-painel"
    antes = (base / config.ARQUIVO).read_text()

    t = Terminal(["n"])
    assert (
        terminal.preparar(
            perguntar=t.perguntar, segredo=t.segredo, dizer=t.dizer, http=Http(), base=base
        )
        == 0
    )
    assert (base / config.ARQUIVO).read_text() == antes  # "n": nada mudou

    t = Terminal(["s", "", "3", "", ""], token="")  # Enter em tudo: mantém o endereço, o token...
    assert (
        terminal.preparar(
            perguntar=t.perguntar, segredo=t.segredo, dizer=t.dizer, http=Http(), base=base
        )
        == 0
    )
    cfg = config.carregar(base)
    assert (cfg.ha_url, cfg.ha_token) == (HA_URL, MARCA)
    assert (cfg.ponte_url, cfg.ponte_certificado) == (
        "https://ponte.exemplo:8765",
        "/pasta/cert.pem",
    )
    assert [e.id for e in cfg.entidades] == ["light.sala"]
    assert MARCA not in t.tudo() and MARCA not in json.dumps(t.perguntas)


def test_preparar_nao_oferece_o_interruptor_da_voz(tmp_path):
    """Medido ao vivo em 2026-12-04: marcado na lista, ele aparecia na Casa e no Aparelho."""
    voz = {"entity_id": "input_boolean.viking_voz", "attributes": {"friendly_name": "Viking voz"}}
    outro = {"entity_id": "input_boolean.ferias", "attributes": {"friendly_name": "Férias"}}
    codigo, t, _, base = rodar(
        tmp_path, [HA_URL, "1,2,3,4", ""], http=Http(Resposta(corpo=[*CASA, voz, outro]))
    )
    assert codigo == 0 and "Viking voz" not in t.tudo()
    assert [e.id for e in config.carregar(base).entidades] == [
        "switch.aquecedor",
        "light.estudio",
        "input_boolean.ferias",
        "light.sala",
    ]


def test_preparar_de_novo_com_um_hifen_tira_a_ponte_guardada(tmp_path):
    """Medido ao vivo em 2026-12-04: um endereço errado na ponte não saía mais (o Enter o mantém)."""
    rodar(tmp_path, [HA_URL, "1", "https://ponte.exemplo:8765", "/pasta/cert.pem"])
    base = tmp_path / "viking-painel"
    t = Terminal(["s", "", "1", "-"], token="")  # sem ponte: não pergunta o certificado
    assert (
        terminal.preparar(
            perguntar=t.perguntar, segredo=t.segredo, dizer=t.dizer, http=Http(), base=base
        )
        == 0
    )
    cfg = config.carregar(base)
    assert t.respostas == [] and (cfg.ponte_url, cfg.ponte_certificado) == ("", "")
    assert (cfg.ha_url, cfg.ha_token) == (HA_URL, MARCA)
    assert "um - (hífen) tira a ponte" in t.tudo()


# --- conferir ------------------------------------------------------------------------------------


class Fonte:
    def __init__(self, **falhas):
        self.falhas = falhas

    def _ou(self, nome, valor):
        if nome in self.falhas:
            raise self.falhas[nome]
        return valor

    def agenda(self, dia):
        return self._ou("agenda", [Compromisso("Consulta SECRETA", None)])  # type: ignore[arg-type]

    def lembretes(self):
        return self._ou("lembretes", [Lembrete("Tarefa SECRETA", "hoje")] * 2)

    def casa(self):
        return self._ou("casa", [Dispositivo("Luz SECRETA", True)])

    def aparelho(self):
        return self._ou("aparelho", Aparelho("Estúdio", ponte=True, interruptor="ligada"))

    def voz(self):
        return "pronto"

    def pedidos(self):
        return self._ou("pedidos", [])


def test_conferir_tudo_ok_so_com_contagens():
    dito: list[str] = []
    assert terminal.conferir(Fonte(), date(2026, 12, 3), dito.append) == 0
    assert dito == [
        "agenda: ok (1 hoje)",
        "lembretes: ok (2 abertos)",
        "casa: ok (1 na lista)",
        "aparelho: ok (a ponte respondeu; o interruptor da voz: ligada)",
        "pedidos: ok (0 esperando aprovação)",
    ]
    assert "SECRETA" not in "\n".join(dito)


def test_conferir_diz_o_motivo_de_cada_fonte_fora_e_sai_com_1():
    fonte = Fonte(
        agenda=FonteFora("falta o login da agenda neste PC"),
        casa=RuntimeError(f"{HA_URL} quebrou com {MARCA}"),
        aparelho=None,
    )
    fonte.aparelho = lambda: Aparelho("Estúdio", ponte=False, interruptor="ligada")  # type: ignore[method-assign]
    dito: list[str] = []
    assert terminal.conferir(fonte, date(2026, 12, 3), dito.append) == 1
    assert dito == [
        "agenda: FORA (falta o login da agenda neste PC)",
        "lembretes: ok (2 abertos)",
        "casa: FORA (erro inesperado: RuntimeError)",
        "aparelho: FORA (a ponte de casa não respondeu)",
        "pedidos: ok (0 esperando aprovação)",
    ]


# --- o comando -----------------------------------------------------------------------------------


def _viking(monkeypatch, *args):
    from lifeos import cli

    monkeypatch.setattr("sys.argv", ["viking", "painel", *args])
    with pytest.raises(SystemExit) as saida:
        cli.main()
    return saida.value.code


def test_sem_opcao_o_comando_serve_a_fonte_de_verdade_com_cache_e_sem_a_etiqueta(monkeypatch):
    from lifeos.painel import servidor
    from lifeos.painel.cache import ComCache
    from lifeos.painel.real import Real

    visto = {}
    monkeypatch.setattr(
        servidor, "servir", lambda fonte, relogio, **kw: visto.update(fonte=fonte, **kw)
    )
    from lifeos.painel import real

    fechadas = []
    # a do Tasker: uma só, dividida entre a leitura e o concluir (T1c), e fechada no fim
    sessao = SimpleNamespace(fechar=lambda: None)
    monkeypatch.setattr(real, "sessao_do_tasker", lambda: sessao)
    monkeypatch.setattr("atexit.register", fechadas.append)
    assert _viking(monkeypatch, "--porta", "8799") == 0
    assert isinstance(visto["fonte"], ComCache) and isinstance(visto["fonte"]._fonte, Real)
    assert visto["acoes"]._tasker.sessao is sessao and fechadas == [sessao.fechar]
    assert (visto["demo"], visto["porta"]) == (False, 8799)


def test_com_demo_o_comando_nao_monta_a_fonte_de_verdade(monkeypatch):
    from lifeos.painel import real, servidor
    from lifeos.painel.demo import Demo

    visto = {}
    monkeypatch.setattr(
        servidor, "servir", lambda fonte, relogio, **kw: visto.update(fonte=fonte, **kw)
    )
    monkeypatch.setattr(real, "de_verdade", lambda *a: pytest.fail("o --demo tocou no real"))
    monkeypatch.setattr(real, "sessao_do_tasker", lambda: pytest.fail("o --demo abriu o Tasker"))
    assert _viking(monkeypatch, "--demo") == 0
    assert isinstance(visto["fonte"], Demo) and visto["demo"] is True


@pytest.mark.parametrize(
    "args", [("--demo", "--conferir"), ("--preparar", "--demo"), ("--conferir", "--preparar")]
)
def test_duas_opcoes_juntas_sao_recusadas(monkeypatch, capsys, args):
    assert _viking(monkeypatch, *args) == 2
    assert "Escolha um só" in capsys.readouterr().err


def test_preparar_fora_de_um_terminal_interativo_recusa_antes_de_perguntar(monkeypatch, capsys):
    monkeypatch.setattr(terminal, "preparar", lambda **kw: pytest.fail("perguntou sem terminal"))
    assert _viking(monkeypatch, "--preparar") == 2  # sob o pytest o stdin não é um terminal
    assert "terminal interativo" in capsys.readouterr().err


def test_conferir_num_pc_sem_segredo_diz_as_quatro_fora_e_sai_com_1(monkeypatch, capsys, tmp_path):
    """O comando inteiro, com a fonte de verdade montada: sem token da agenda, sem o Tasker e sem a
    pasta do painel, cada fonte diz o seu motivo e nenhuma rede é tocada."""
    from lifeos.calendar import service
    from lifeos.painel import real

    monkeypatch.setenv("VIKING_PAINEL_PASTA", str(tmp_path / "sem-pasta"))
    monkeypatch.setattr(real, "sessao_do_tasker", lambda: None)
    monkeypatch.setattr(service, "get_calendar_service_sem_login", lambda: None)
    assert _viking(monkeypatch, "--conferir") == 1
    assert capsys.readouterr().out.splitlines() == [
        "agenda: FORA (falta o login da agenda neste PC)",
        "lembretes: FORA (o Tasker não está neste computador)",
        "casa: FORA (falta configurar: viking painel --preparar)",
        "aparelho: FORA (falta configurar: viking painel --preparar)",
        "pedidos: ok (0 esperando aprovação)",  # o viking.db do teste, sem pedido
    ]
