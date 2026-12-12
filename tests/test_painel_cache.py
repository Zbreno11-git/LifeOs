"""A memória curta do painel (D77, P2): dentro do prazo não pergunta de novo, a falha expira logo,
e dois pedidos juntos fazem uma leitura só."""

from __future__ import annotations

import threading
from datetime import date

import pytest

from lifeos.painel import cache
from lifeos.painel.cache import ComCache
from lifeos.painel.fonte import Aparelho, Compromisso, Dispositivo, FonteFora, Lembrete
from lifeos.painel.real import voz_de

DIA = date(2026, 12, 3)


class Contada:
    def __init__(self):
        self.chamadas: list[str] = []
        self.falhar: Exception | None = None
        self.aparelho_agora = Aparelho("Estúdio", ponte=True, interruptor="ligada")

    def _passo(self, nome):
        self.chamadas.append(nome)
        if self.falhar is not None:
            raise self.falhar

    def agenda(self, dia):
        self._passo(f"agenda {dia}")
        return [Compromisso("x", None)]  # type: ignore[arg-type]

    def lembretes(self):
        self._passo("lembretes")
        return [Lembrete("x", "hoje")]

    def casa(self):
        self._passo("casa")
        return [Dispositivo("x", True)]

    def aparelho(self):
        self._passo("aparelho")
        return self.aparelho_agora

    def voz(self):  # o cache nunca pergunta a voz à fonte: ela sai do aparelho
        raise AssertionError("a voz não tem leitura própria")

    def pedidos(self):
        self._passo("pedidos")
        return []


class Relogio:
    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture()
def montado():
    fonte, relogio = Contada(), Relogio()
    return ComCache(fonte, voz_de, relogio), fonte, relogio


@pytest.mark.parametrize(
    ("secao", "pergunta"),
    [
        ("agenda", lambda c: c.agenda(DIA)),
        ("lembretes", lambda c: c.lembretes()),
        ("casa", lambda c: c.casa()),
        ("aparelho", lambda c: c.aparelho()),
        ("pedidos", lambda c: c.pedidos()),
    ],
)
def test_dentro_do_prazo_serve_o_guardado_e_no_prazo_pergunta_de_novo(montado, secao, pergunta):
    com_cache, fonte, relogio = montado
    primeiro = pergunta(com_cache)
    relogio.t += cache.PRAZOS_S[secao] - 0.01
    assert pergunta(com_cache) == primeiro
    assert len(fonte.chamadas) == 1
    relogio.t += 0.01  # o prazo exato já venceu
    pergunta(com_cache)
    assert len(fonte.chamadas) == 2


def test_a_voz_a_cada_segundo_nao_vai_a_fonte(montado):
    com_cache, fonte, relogio = montado
    for _ in range(25):
        assert com_cache.voz() == "pronto"
        relogio.t += 1.0
    assert fonte.chamadas == ["aparelho"]


def test_a_voz_acompanha_o_aparelho_quando_o_prazo_vence(montado):
    com_cache, fonte, relogio = montado
    assert com_cache.voz() == "pronto"
    fonte.aparelho_agora = Aparelho("Estúdio", ponte=False, interruptor="ligada")
    relogio.t += cache.PRAZOS_S["aparelho"]
    assert com_cache.voz() == "desligado"


def test_a_falha_e_guardada_por_pouco_tempo_e_depois_tenta_de_novo(montado):
    com_cache, fonte, relogio = montado
    fonte.falhar = FonteFora("a nuvem não respondeu")
    for _ in range(3):
        with pytest.raises(FonteFora, match="a nuvem não respondeu"):
            com_cache.lembretes()
    assert fonte.chamadas == ["lembretes"]  # a fonte fora do ar não é martelada
    relogio.t += cache.PRAZO_DA_FALHA_S
    fonte.falhar = None
    assert com_cache.lembretes() == [Lembrete("x", "hoje")]
    assert fonte.chamadas == ["lembretes", "lembretes"]
    assert cache.PRAZO_DA_FALHA_S < min(cache.PRAZOS_S.values())


def test_uma_secao_fora_nao_segura_as_outras(montado):
    com_cache, fonte, _ = montado
    fonte.falhar = FonteFora("x")
    with pytest.raises(FonteFora):
        com_cache.casa()
    fonte.falhar = None
    assert com_cache.lembretes() == [Lembrete("x", "hoje")]


def test_outro_dia_pergunta_de_novo_e_o_de_ontem_nao_fica_guardado(montado):
    com_cache, fonte, _ = montado
    com_cache.agenda(DIA)
    com_cache.agenda(date(2026, 12, 4))
    assert fonte.chamadas == ["agenda 2026-12-03", "agenda 2026-12-04"]
    assert [k for k in com_cache._guardados if k[0] == "agenda"] == [("agenda", date(2026, 12, 4))]


def test_quem_recebe_a_lista_nao_estraga_a_guardada(montado):
    com_cache, _, _ = montado
    com_cache.casa().clear()
    assert com_cache.casa() == [Dispositivo("x", True)]


def test_dois_pedidos_juntos_fazem_uma_leitura_so():
    dentro, soltar = threading.Event(), threading.Event()

    class Lenta(Contada):
        def lembretes(self):
            self.chamadas.append("lembretes")
            dentro.set()
            assert soltar.wait(5)
            return [Lembrete("x", "hoje")]

    fonte = Lenta()
    com_cache = ComCache(fonte, voz_de, Relogio())
    respostas: list[object] = []

    def pedir():
        try:
            respostas.append(com_cache.lembretes())
        except BaseException as exc:  # noqa: BLE001 - exceção em thread não reprova sozinha
            respostas.append(exc)

    threads = [threading.Thread(target=pedir) for _ in range(4)]
    threads[0].start()
    assert dentro.wait(5)
    for t in threads[1:]:
        t.start()
    soltar.set()
    for t in threads:
        t.join(5)
        assert not t.is_alive()
    assert respostas == [[Lembrete("x", "hoje")]] * 4
    assert fonte.chamadas == ["lembretes"]
