"""O que o painel mostra (D77, P1): `painel/estado.py` por tabela, e a fonte de demonstração.

O instante fixo é uma quarta, 2026-12-02 às 14:26 em São Paulo; os eventos vêm de propósito em outro
fuso (UTC) para provar que tudo é lido no fuso do dono.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from lifeos.painel import estado
from lifeos.painel.demo import PASSO_DA_VOZ_S, Demo
from lifeos.painel.estado import Fora, Leitura
from lifeos.painel.fonte import (
    ESTADOS_DA_VOZ,
    Aparelho,
    Compromisso,
    Dispositivo,
    FonteFora,
    Lembrete,
)

SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 2, 14, 26, tzinfo=SP)


def em(horas: float) -> datetime:
    """Um instante relativo a AGORA, escrito em UTC (outro fuso de propósito)."""
    return (AGORA + timedelta(hours=horas)).astimezone(UTC)


def leitura(**mudar) -> Leitura:
    base = {
        "agenda": [],
        "lembretes": [],
        "casa": [Dispositivo("Luz da sala", False)],
        "aparelho": Aparelho("Estúdio", ponte=True),
        "voz": "pronto",
    }
    base.update(mudar)
    return Leitura(**base)


def resumo(painel: estado.Painel, chave: str) -> estado.Resumo:
    (achado,) = [r for r in painel.resumos if r.chave == chave]
    return achado


def test_cabecalho_hora_e_data_no_fuso_do_dono():
    painel = estado.resumir(leitura(), AGORA)
    assert (painel.hora, painel.data) == ("14:26", "quarta, 2 de dezembro")
    assert [r.chave for r in painel.resumos] == ["agenda", "lembretes", "casa", "aparelho"]


def test_instante_sem_fuso_e_recusado():
    with pytest.raises(ValueError):
        estado.resumir(leitura(), AGORA.replace(tzinfo=None))


@pytest.mark.parametrize(
    ("agenda", "rotulo", "linha", "apoio"),
    [
        ([], "Hoje", "Agenda livre", "nada marcado hoje"),
        ([Compromisso("Dentista", em(2), em(3))], "Próximo", "16:26 Dentista", "daqui a 2 h"),
        ([Compromisso("Café", em(0.5))], "Próximo", "14:56 Café", "daqui a 30 min"),
        ([Compromisso("Café", em(1.5))], "Próximo", "15:56 Café", "daqui a 1 h 30"),
        ([Compromisso("Reunião", em(-0.5), em(0.5))], "Agora", "Reunião", "até 14:56"),
        # o que já passou não é o próximo
        ([Compromisso("Treino", em(-3), em(-2))], "Hoje", "Nada mais hoje", "1 evento hoje"),
        (
            [Compromisso("Aniversário", AGORA.replace(hour=0, minute=0), dia_inteiro=True)],
            "Hoje",
            "Aniversário",
            "dia todo",
        ),
        # um evento com hora ganha do dia todo; e o mais cedo vem primeiro, fora de ordem
        (
            [
                Compromisso("Oficina", em(4)),
                Compromisso("Aniversário", AGORA.replace(hour=0, minute=0), dia_inteiro=True),
                Compromisso("Dentista", em(2)),
            ],
            "Próximo",
            "16:26 Dentista",
            "daqui a 2 h",
        ),
        ([Compromisso("Agora mesmo", em(0.01))], "Próximo", "14:26 Agora mesmo", "agora"),
    ],
)
def test_agenda(agenda, rotulo, linha, apoio):
    r = resumo(estado.resumir(leitura(agenda=agenda), AGORA), "agenda")
    assert (r.rotulo, r.linha, r.apoio, r.alerta) == (rotulo, linha, apoio, False)


def test_agenda_detalhe_lista_tudo_no_fuso_do_dono():
    agenda = [
        Compromisso("Oficina", em(4)),
        Compromisso("Aniversário", AGORA.replace(hour=0, minute=0), dia_inteiro=True),
        Compromisso("Treino", em(-3)),
    ]
    r = resumo(estado.resumir(leitura(agenda=agenda), AGORA), "agenda")
    assert [(i.texto, i.apoio) for i in r.itens] == [
        ("Aniversário", "dia todo"),
        ("Treino", "11:26"),
        ("Oficina", "18:26"),
    ]


@pytest.mark.parametrize(
    ("lembretes", "linha", "apoio", "alerta"),
    [
        ([], "0 hoje · 0 nos próximos 7 dias", "nada vence hoje", False),
        (
            [Lembrete("Casaco", "proximos_7_dias"), Lembrete("Manual", "este_mes")],
            "0 hoje · 1 nos próximos 7 dias",
            "nada vence hoje",
            False,
        ),
        (
            [Lembrete("Contas", "hoje"), Lembrete("Filtro", "hoje_sem_hora")],
            "2 hoje · 0 nos próximos 7 dias",
            "o próximo: Contas",
            False,
        ),
        # atrasado aparece alto, e não conta como "hoje"
        (
            [Lembrete("Condomínio", "atrasado"), Lembrete("Pilhas", "hoje")],
            "1 hoje · 0 nos próximos 7 dias",
            "1 atrasado",
            True,
        ),
        (
            [Lembrete("A", "atrasado"), Lembrete("B", "atrasado")],
            "0 hoje · 0 nos próximos 7 dias",
            "2 atrasados",
            True,
        ),
    ],
)
def test_lembretes(lembretes, linha, apoio, alerta):
    r = resumo(estado.resumir(leitura(lembretes=lembretes), AGORA), "lembretes")
    assert (r.linha, r.apoio, r.alerta) == (linha, apoio, alerta)


def test_lembretes_detalhe_na_ordem_do_tasker_com_o_que_ele_escreveu():
    lembretes = [
        Lembrete("Condomínio", "atrasado", "ontem 9h · Rotina", id="a"),
        Lembrete("Pilhas", "hoje", "hoje 18h · Rotina", id="b"),
        Lembrete("Filtro", "hoje_sem_hora", "hoje · Rotina"),
        Lembrete("Casaco", "proximos_7_dias", "seg 14/12 10h · Rotina"),
    ]
    r = resumo(estado.resumir(leitura(lembretes=lembretes), AGORA), "lembretes")
    assert [(i.texto, i.apoio, i.alerta, i.id) for i in r.itens] == [
        ("Condomínio", "atrasado · ontem 9h · Rotina", True, "a"),
        ("Pilhas", "hoje 18h · Rotina", False, "b"),
        ("Filtro", "hoje · Rotina", False, ""),
        ("Casaco", "seg 14/12 10h · Rotina", False, ""),
    ]


@pytest.mark.parametrize(
    ("casa", "linha", "apoio", "alerta"),
    [
        ([], "Sem aparelhos", "a lista da casa está vazia", True),
        ([Dispositivo("Sala", False)], "Tudo desligado", "1 aparelho na lista", False),
        (
            [Dispositivo("Natal", True), Dispositivo("Sala", False)],
            "1 aparelho ligado",
            "Natal",
            False,
        ),
        (
            [Dispositivo("Natal", True), Dispositivo("Estúdio", True)],
            "2 aparelhos ligados",
            "Natal e mais 1",
            False,
        ),
        # um aparelho que o HA não sabe aparece alto
        (
            [Dispositivo("Natal", True), Dispositivo("Aquecedor", None)],
            "1 aparelho ligado",
            "1 sem resposta",
            True,
        ),
    ],
)
def test_casa(casa, linha, apoio, alerta):
    r = resumo(estado.resumir(leitura(casa=casa), AGORA), "casa")
    assert (r.linha, r.apoio, r.alerta) == (linha, apoio, alerta)


def test_casa_detalhe_tem_o_switch_de_cada_um():
    casa = [Dispositivo("Natal", True), Dispositivo("Sala", False), Dispositivo("Aquecedor", None)]
    r = resumo(estado.resumir(leitura(casa=casa), AGORA), "casa")
    assert [(i.texto, i.ligado, i.apoio) for i in r.itens] == [
        ("Natal", True, "ligado"),
        ("Sala", False, "desligado"),
        ("Aquecedor", None, "sem resposta"),
    ]


@pytest.mark.parametrize(
    ("aparelho", "linha", "apoio", "alerta"),
    [
        (Aparelho("Estúdio", ponte=True, detalhe="Wi-Fi ok"), "Estúdio ligado", "Wi-Fi ok", False),
        (Aparelho("Estúdio", ponte=True), "Estúdio ligado", "a ponte respondeu", False),
        (
            Aparelho("Estúdio", ponte=False),
            "Estúdio sem resposta",
            "a ponte de casa não respondeu",
            True,
        ),
    ],
)
def test_aparelho(aparelho, linha, apoio, alerta):
    r = resumo(estado.resumir(leitura(aparelho=aparelho), AGORA), "aparelho")
    assert (r.linha, r.apoio, r.alerta) == (linha, apoio, alerta)


@pytest.mark.parametrize("voz", ESTADOS_DA_VOZ)
def test_cada_estado_da_voz_tem_a_sua_palavra(voz):
    painel = estado.resumir(leitura(voz=voz), AGORA)
    assert painel.voz == voz
    assert painel.palavra == estado.PALAVRA[voz]


@pytest.mark.parametrize("voz", ["", "Falando", "dormindo", Fora("a ponte não respondeu")])
def test_voz_desconhecida_ou_fora_e_sem_sinal_nunca_um_estado_inventado(voz):
    painel = estado.resumir(leitura(voz=voz), AGORA)
    assert (painel.voz, painel.palavra) == ("desligado", estado.SEM_SINAL)


@pytest.mark.parametrize("chave", ["agenda", "lembretes", "casa", "aparelho"])
def test_secao_fora_do_ar_aparece_alto_com_o_motivo(chave):
    painel = estado.resumir(leitura(**{chave: Fora("a agenda não respondeu")}), AGORA)
    r = resumo(painel, chave)
    assert (r.linha, r.apoio, r.alerta, r.itens) == (
        "Fora do ar",
        "a agenda não respondeu",
        True,
        (),
    )


class _Quebrada(Demo):
    def agenda(self, dia):
        raise FonteFora("a agenda não respondeu")

    def casa(self):
        raise RuntimeError("segredo-que-nao-pode-aparecer")


def test_ler_isola_cada_secao_e_nao_mostra_o_texto_de_um_erro_inesperado(caplog):
    lida = estado.ler(_Quebrada(lambda: AGORA), AGORA.date())
    assert lida.agenda == Fora("a agenda não respondeu")
    assert lida.casa == Fora("erro inesperado (ver o log do painel)")
    assert isinstance(lida.lembretes, list) and isinstance(lida.aparelho, Aparelho)
    assert lida.voz in ESTADOS_DA_VOZ
    # o log leva só o tipo do erro: a mensagem pode ter dado da fonte
    assert "RuntimeError" in caplog.text
    assert "segredo-que-nao-pode-aparecer" not in caplog.text


def test_fonte_fora_sem_texto_ganha_um_motivo():
    class Muda(Demo):
        def lembretes(self):
            raise FonteFora()

    lida = estado.ler(Muda(lambda: AGORA), AGORA.date())
    assert lida.lembretes == Fora("lembretes: sem resposta")


def test_demo_passa_pelos_seis_estados_da_voz():
    segundos = [0.0]
    demo = Demo(lambda: AGORA, segundos=lambda: segundos[0])
    vistos = []
    for passo in range(len(ESTADOS_DA_VOZ)):
        segundos[0] = passo * PASSO_DA_VOZ_S + 0.1
        vistos.append(demo.voz())
    assert vistos == list(ESTADOS_DA_VOZ)


def test_demo_monta_um_dia_plausivel_em_volta_de_agora():
    painel = estado.resumir(estado.ler(Demo(lambda: AGORA), AGORA.date()), AGORA)
    linhas = {r.chave: (r.linha, r.apoio, r.alerta) for r in painel.resumos}
    assert linhas == {
        "agenda": ("16:30 Dentista", "daqui a 2 h 04", False),
        "lembretes": ("2 hoje · 1 nos próximos 7 dias", "1 atrasado", True),
        "casa": ("2 aparelhos ligados", "1 sem resposta", True),
        "aparelho": ("Estúdio ligado", "Wi-Fi ok", False),
    }
