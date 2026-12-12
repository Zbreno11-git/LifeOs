"""T1b (D90): os lembretes do Tasker pela voz. O cérebro do PC com as 12 ferramentas do perfil `viking`.

O Haiku é o falso de `test_casa_v2` (roteiros de resposta); o Tasker é uma sessão falsa que devolve os
textos reais da spec do dono (`docs/integracoes/viking.md` do repo do Tasker). O caminho de verdade,
contra o servidor do Tasker com banco de teste, está em `test_tasker_real.py`.
"""

import json
from pathlib import Path
from typing import Any, ClassVar

import pytest
from tests.test_casa_v2 import _cerebro, _uso
from tests.test_tasker import CRIADO, PAUSADO, _Cliente, _resultado, _sessao

from lifeos import registro
from lifeos.casa import cerebro, terminal
from lifeos.casa.cerebro import MAX_VOLTAS
from lifeos.registro import FALHOU, FEITA, INCERTA
from lifeos.tasker import contrato, ferramentas, sessao
from lifeos.tasker.ferramentas import Tasker
from lifeos.tasker.sessao import Resposta, TaskerFora

# a recusa real do Tasker a um cartão sem data (`mcp/server.py` dele, lido em 2026-12-12), com
# um título inventado
CARTAO = "O cartão 'Comprar tinta' não é um lembrete (não tem data); esse não é seu."
HOJE = "Hoje:\n- Ligar pro contador · 10h [c7]\nPróximos 7 dias:\n- Academia · seg 7h [c1]"
MUDADO = "Lembrete mudado: Ligar pro contador · 11h [c7] (ação a9)"
ULTIMAS = "- a9 · mudar_lembrete · Ligar pro contador · 11h"


class _SessaoFalsa:
    def __init__(self, respostas: list[Any]):
        self.respostas = respostas
        self.chamadas: list[tuple[str, dict]] = []

    def chamar(self, nome, argumentos):
        self.chamadas.append((nome, argumentos))
        r = self.respostas.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def _registrar(operacao: str, parametros: dict[str, Any]):
    registro.ORIGEM.set("voz")
    return registro.acao(operacao, parametros)


def _com_tasker(roteiros, respostas):
    s = _SessaoFalsa(respostas)
    c, cliente, _, _ = _cerebro(roteiros, tasker=Tasker(s, _registrar))  # type: ignore[arg-type]
    return c, cliente, s


def _resultados(pedido: dict) -> list[dict]:
    """Os resultados de ferramenta que o pedido levou ao modelo (a última mensagem)."""
    conteudo = pedido["messages"][-1]["content"]
    return [json.loads(b["content"]) for b in conteudo if b.get("type") == "tool_result"]


def test_as_12_vao_ao_modelo_depois_da_casa_numa_ordem_fixa():
    c, cliente, _ = _com_tasker([(["Feito."], [], "end_turn"), (["De novo."], [], "end_turn")], [])
    list(c.responder("oi"))
    list(c.responder("e agora?"))
    nomes = [t["name"] for t in cliente.pedidos[0]["tools"]]
    assert nomes == ["casa_agir", "agenda", *contrato.FERRAMENTAS]
    assert len(nomes) == 14
    # o começo da conversa do Haiku não muda: as ferramentas e o texto de sistema iguais entre falas
    assert cliente.pedidos[0]["tools"] == cliente.pedidos[1]["tools"]
    assert cliente.pedidos[0]["system"] == cliente.pedidos[1]["system"]


def test_o_texto_de_sistema_diz_as_regras_do_tasker():
    texto = cerebro.sistema(())
    assert "Tasker" in texto
    assert "nunca se falam" in texto  # os ids
    assert "como veio" in texto  # a recusa
    assert "ultimas_acoes antes de repetir" in texto
    assert "ultimas_acoes" in contrato.FERRAMENTAS  # o nome que o texto cita existe


def test_criar_pela_voz_passa_pelo_registro_e_o_modelo_ve_o_bloco():
    c, cliente, s = _com_tasker(
        [
            (
                [],
                [
                    _uso(
                        "t1",
                        "criar_lembrete",
                        {"titulo": "Ligar pro contador", "quando": "amanhã 10h"},
                    )
                ],
                "tool_use",
            ),
            (["Pronto, te lembro amanhã às dez."], [], "end_turn"),
        ],
        [Resposta(CRIADO, False)],
    )
    frases = list(c.responder("me lembra de ligar pro contador amanhã às 10"))
    assert frases == ["Pronto, te lembro amanhã às dez."]
    assert s.chamadas == [
        ("criar_lembrete", {"titulo": "Ligar pro contador", "quando": "amanhã 10h"})
    ]
    (resultado,) = _resultados(cliente.pedidos[1])
    assert resultado["ok"] is True
    assert resultado["dados"].startswith(ferramentas.CABECALHO)
    assert CRIADO.split(" [")[0] in resultado["dados"]
    acao = registro.recentes(limite=1)[0]
    assert (acao.operacao, acao.estado, acao.origem) == ("tasker.criar_lembrete", FEITA, "voz")


@pytest.mark.parametrize(
    ("nome", "args", "recusa"),
    [
        ("criar_lembrete", {"titulo": "X", "quando": "hoje 15h", "projeto": "hatan"}, PAUSADO),
        ("concluir_lembrete", {"cartao_id": "c9"}, CARTAO),
    ],
)
def test_a_recusa_do_tasker_chega_ao_modelo_byte_a_byte(nome, args, recusa):
    c, cliente, _ = _com_tasker(
        [([], [_uso("t1", nome, args)], "tool_use"), (["Não deu."], [], "end_turn")],
        [Resposta(recusa, True)],
    )
    list(c.responder("faz isso"))
    assert _resultados(cliente.pedidos[1]) == [{"erro": recusa}]
    assert registro.recentes(limite=1)[0].estado == FALHOU


def test_fora_do_formato_nao_chama_o_tasker_e_o_modelo_ve_por_que():
    c, cliente, s = _com_tasker(
        [
            ([], [_uso("t1", "criar_lembrete", {"titulo": "X"})], "tool_use"),
            (["Para quando?"], [], "end_turn"),
        ],
        [],
    )
    list(c.responder("me lembra de X"))
    assert s.chamadas == []
    assert _resultados(cliente.pedidos[1]) == [{"erro": "falta quando"}]


def test_sem_tasker_neste_pc_as_ferramentas_dizem_isso():
    c, cliente, _, _ = _cerebro(
        [
            ([], [_uso("t1", "ver_hoje", {})], "tool_use"),
            (["O Tasker não está aqui."], [], "end_turn"),
        ]
    )
    assert c.tasker is None
    list(c.responder("o que eu tenho hoje?"))
    assert _resultados(cliente.pedidos[1]) == [{"erro": ferramentas.SEM_TASKER}]


def test_a_escrita_incerta_manda_o_modelo_a_ultimas_acoes_e_nao_repete():
    c, cliente, s = _com_tasker(
        [
            ([], [_uso("t1", "mudar_lembrete", {"cartao_id": "c7", "quando": "11h"})], "tool_use"),
            ([], [_uso("t2", "ultimas_acoes", {})], "tool_use"),
            (["Já mudei para as onze."], [], "end_turn"),
        ],
        [TaskerFora("o Tasker não respondeu", incerta=True), Resposta(ULTIMAS, False)],
    )
    frases = list(c.responder("muda pra 11"))
    assert frases == ["Já mudei para as onze."]
    (incerta,) = _resultados(cliente.pedidos[1])
    assert incerta == {
        "erro": "o Tasker não respondeu",
        "incerta": True,
        "diga": ferramentas.DIGA_INCERTA,
    }
    assert [n for n, _ in s.chamadas] == ["mudar_lembrete", "ultimas_acoes"]  # nunca repetiu
    # só a escrita entra no registro (a leitura ultimas_acoes não)
    assert registro.recentes(limite=1)[0].estado == INCERTA


def test_buscar_mudar_e_desfazer_cabem_nas_voltas_de_uma_fala():
    """O caminho mais longo previsto: a dúvida (ultimas_acoes), ver, mudar, desfazer, e a fala."""
    passos = [
        ("ultimas_acoes", {}, ULTIMAS),
        ("ver_hoje", {}, HOJE),
        ("mudar_lembrete", {"cartao_id": "c7", "quando": "11h"}, MUDADO),
        ("desfazer_no_tasker", {"acao_id": "a9"}, "Desfeito: a9"),
    ]
    roteiros: list[Any] = [
        ([], [_uso(f"t{i}", nome, args)], "tool_use") for i, (nome, args, _) in enumerate(passos)
    ]
    roteiros.append((["Desfiz."], [], "end_turn"))
    assert len(roteiros) <= MAX_VOLTAS
    c, _, s = _com_tasker(roteiros, [Resposta(t, False) for *_, t in passos])
    assert list(c.responder("muda pra 11 e depois desfaz")) == ["Desfiz."]
    assert [n for n, _ in s.chamadas] == ["ultimas_acoes", "hoje", "mudar_lembrete", "desfazer"]
    assert c.historico  # a conversa foi guardada: a fala chegou ao fim dentro das voltas


def test_a_ultima_volta_nao_executa_e_o_dono_ouve_que_nao_terminou():
    """A revisão do C4: com as voltas acabando numa ferramenta pedida, ela não se executa (o modelo não
    poderia dizer o que fez), e o dono ouve que não terminou, nunca "não entendi" com o lembrete mudado."""
    roteiros: list[Any] = [
        ([], [_uso(f"t{i}", "ver_hoje", {})], "tool_use") for i in range(MAX_VOLTAS)
    ]
    c, cliente, s = _com_tasker(roteiros, [Resposta(HOJE, False)] * MAX_VOLTAS)
    assert list(c.responder("o que eu tenho hoje?")) == [cerebro.NAO_TERMINEI]
    assert len(s.chamadas) == MAX_VOLTAS - 1
    assert len(cliente.pedidos) == MAX_VOLTAS
    assert c.historico == []  # uma ferramenta sem resultado não entra na conversa


def test_o_id_entre_colchetes_vai_ao_modelo_so_dentro_do_bloco():
    c, cliente, _ = _com_tasker(
        [
            ([], [_uso("t1", "ver_hoje", {})], "tool_use"),
            (["Às dez, ligar pro contador."], [], "end_turn"),
        ],
        [Resposta(HOJE, False)],
    )
    list(c.responder("o que eu tenho hoje?"))
    (r,) = _resultados(cliente.pedidos[1])
    assert "[c7]" in r["dados"]
    assert r["dados"].startswith(ferramentas.CABECALHO)


# --- a sessão aberta na partida da ponte -------------------------------------------------------------


def test_abrir_na_partida_reaproveita_a_sessao_na_primeira_fala():
    cliente = _Cliente([_resultado(HOJE)])
    s = _sessao(cliente)
    s.abrir()
    s.abrir()  # já aberta: não sobe outra
    assert s.aberta and cliente.abertos == 1
    assert s.chamar("hoje", {}).texto == HOJE
    assert cliente.abertos == 1
    s.fechar()


def test_abrir_sem_tasker_que_responde_e_tasker_fora_e_a_fala_tenta_de_novo():
    cliente = _Cliente([_resultado(HOJE)])
    cliente.falhas_ao_abrir = [OSError("vsock")] * sessao.TENTATIVAS
    s = _sessao(cliente)
    with pytest.raises(TaskerFora):
        s.abrir()
    assert not s.aberta
    assert s.chamar("hoje", {}).texto == HOJE  # a primeira fala abre
    s.fechar()


class _SessaoDaPartida:
    criadas: ClassVar[list["_SessaoDaPartida"]] = []

    def __init__(self, python: Path):
        self.python = python
        self.aberturas = 0
        _SessaoDaPartida.criadas.append(self)

    def abrir(self):
        self.aberturas += 1
        raise TaskerFora("o Tasker não abriu")  # a partida não cai por isso

    def fechar(self):
        pass


def test_a_ponte_monta_o_tasker_e_abre_numa_thread(monkeypatch):
    import atexit

    fechar_no_fim: list[Any] = []
    monkeypatch.setattr(atexit, "register", fechar_no_fim.append)
    monkeypatch.setattr(sessao, "python_do_tasker", lambda: Path("python.exe"))
    monkeypatch.setattr(sessao, "Sessao", _SessaoDaPartida)
    _SessaoDaPartida.criadas = []
    t = terminal._tasker(_registrar)
    (criada,) = _SessaoDaPartida.criadas
    assert t.sessao is criada and criada.python == Path("python.exe")
    import threading

    for th in threading.enumerate():
        if th.name == "tasker-abrir":
            th.join(5)
    assert criada.aberturas == 1
    assert fechar_no_fim == [criada.fechar]


def test_a_ponte_sem_tasker_neste_pc_monta_sem_sessao(monkeypatch):
    monkeypatch.setattr(sessao, "python_do_tasker", lambda: None)
    t = terminal._tasker(_registrar)
    assert t.sessao is None
    assert t.executar("ver_hoje", {}) == {"erro": ferramentas.SEM_TASKER}


def test_a_ponte_do_pc_entrega_o_tasker_ao_cerebro():
    """`_ponte_do_pc` não se monta em teste (o Whisper, as chaves): lê-se o código."""
    import ast
    import inspect

    arvore = ast.parse(inspect.getsource(terminal._ponte_do_pc))
    chamadas = [
        n
        for n in ast.walk(arvore)
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Cerebro"
    ]
    (cerebro_montado,) = chamadas
    (tasker,) = [k.value for k in cerebro_montado.keywords if k.arg == "tasker"]
    assert isinstance(tasker, ast.Call) and tasker.func.id == "_tasker"  # type: ignore[attr-defined]
