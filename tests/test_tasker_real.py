"""O Tasker de verdade, pelo interop do WSL, com banco de teste (T1, D90; a spec do dono, §5.1 e §5.2).

Pulado sem o `python.exe` do Tasker (o CI e qualquer máquina sem o Windows). Todo banco aqui nasce numa
pasta temporária do Windows (`TASKER_DADOS`, pelo `WSLENV`) e é apagado no fim: nenhum teste toca o
banco do dono. O Viking fala só pelo perfil `viking`; a preparação (um projeto pausado, um cartão do
quadro) usa o perfil `claude` do próprio Tasker, no banco temporário, como os testes dele fazem.
"""

from __future__ import annotations

import re
import shutil
import tempfile
from collections.abc import Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import anyio
import pytest

from lifeos import registro
from lifeos.registro_interface import FEITA
from lifeos.tasker import contrato
from lifeos.tasker.ferramentas import Tasker
from lifeos.tasker.sessao import TENTATIVAS, Sessao, python_do_tasker

_PYTHON = python_do_tasker()
# Pulado só fora do PC (o CI). No PC (há o disco do Windows), sem o Tasker é falha, não pulo calado.
pytestmark = pytest.mark.skipif(
    not Path("/mnt/c/Users").is_dir(), reason="sem o Windows (só no PC)"
)


def test_no_pc_o_python_do_tasker_e_achado():
    assert _PYTHON is not None and _PYTHON.exists()


def _preparar(python: Path, dados: Path, chamadas: list[tuple[str, dict[str, Any]]]) -> list[str]:
    """Chamadas pelo perfil `claude` do Tasker, no banco de teste: só para montar o cenário."""
    from mcp import Client
    from mcp.client.stdio import StdioServerParameters

    parametros = StdioServerParameters(
        command=str(python),
        args=["-m", "tasker.mcp", "--perfil", "claude"],
        env={"TASKER_DADOS": str(dados), "WSLENV": "TASKER_DADOS/p"},
    )

    async def rodar() -> list[str]:
        textos = []
        async with Client(parametros, read_timeout_seconds=30) as cliente:
            for nome, args in chamadas:
                r = await cliente.call_tool(nome, args)
                assert not r.is_error, r.content[0].text
                textos.append(r.content[0].text)
        return textos

    for _ in range(TENTATIVAS - 1):  # o interop às vezes não sobe o processo (como na sessão)
        try:
            return anyio.run(rodar)
        except Exception:  # noqa: BLE001, S112 - a próxima tentativa diz o erro, se houver
            continue
    return anyio.run(rodar)


@pytest.fixture(scope="module")
def dados() -> Iterator[Path]:
    assert _PYTHON is not None
    temp = _PYTHON.parents[3] / "AppData" / "Local" / "Temp"
    if not temp.is_dir():
        pytest.skip("sem a pasta temporária do Windows")
    pasta = Path(tempfile.mkdtemp(prefix="viking-teste-tasker-", dir=temp))
    yield pasta
    shutil.rmtree(pasta, ignore_errors=True)


@pytest.fixture(scope="module")
def quadro(dados: Path) -> str:
    """Um projeto pausado (Hatan) e um cartão com prazo num projeto que o Viking não criou (Awen)."""
    assert _PYTHON is not None
    textos = _preparar(
        _PYTHON,
        dados,
        [
            ("criar_projeto", {"nome": "Hatan"}),
            (
                "atualizar_projeto",
                {"projeto": "hatan", "pausado": True, "pausado_ate": "2027-02-01"},
            ),
            ("criar_projeto", {"nome": "Awen"}),
            ("criar_cartao", {"titulo": "Entregar MVP", "projeto": "awen", "quando": "sexta"}),
        ],
    )
    return _id(textos[-1])


@pytest.fixture(scope="module")
def sessao(dados: Path) -> Iterator[Sessao]:
    assert _PYTHON is not None
    s = Sessao(_PYTHON, dados=dados)
    yield s
    s.fechar()


@pytest.fixture
def tasker(sessao: Sessao) -> Tasker:
    def registrar(operacao: str, parametros: dict[str, Any]):
        registro.ORIGEM.set("voz")
        return registro.acao(operacao, parametros)

    return Tasker(sessao, registrar)


def _id(texto: str) -> str:
    return re.search(r"\[([0-9a-f-]{8,})\]", texto).group(1)  # type: ignore[union-attr]


def _acao(texto: str) -> str:
    return re.search(r"\(ação ([0-9a-f-]{8,})", texto).group(1)  # type: ignore[union-attr]


def _ok(r: dict[str, Any]) -> str:
    assert r.get("ok") is True, r
    return r["dados"]


# --- §5.1: o contrato ------------------------------------------------------------------------------


def test_o_contrato_bate_com_o_tasker_de_verdade(sessao: Sessao):
    """A sessão confere o `tools/list` ao abrir: divergiu, não abre (o teste unitário prova isso)."""
    assert not sessao.chamar("hoje", {}).erro
    assert sessao.aberta


def test_ferramenta_fora_do_perfil_e_unknown_tool(sessao: Sessao):
    r = sessao.chamar("apagar_cartao", {"cartao_id": "x"})
    assert r.erro and r.texto.startswith("Unknown tool")


def test_o_modelo_nao_alcanca_o_que_nao_esta_no_contrato(tasker: Tasker):
    assert tasker.executar("apagar_cartao", {"cartao_id": "x"}) == {
        "erro": "ferramenta desconhecida: apagar_cartao"
    }
    assert set(contrato.FERRAMENTAS) == {d["name"] for d in contrato.para_o_modelo()}


# --- §5.2: de ponta a ponta ------------------------------------------------------------------------


def test_criar_aparece_no_hoje_e_concluir(tasker: Tasker):
    criado = _ok(
        tasker.executar("criar_lembrete", {"titulo": "Ligar pro contador", "quando": "amanhã 10h"})
    )
    assert "Lembrete criado: Ligar pro contador · amanhã 10h · Rotina" in criado
    assert registro.recentes(limite=1)[0].estado == FEITA
    cartao = _id(criado)
    assert f"Ligar pro contador · amanhã 10h · Rotina [{cartao}]" in _ok(
        tasker.executar("ver_hoje", {})
    )
    mudado = _ok(tasker.executar("mudar_lembrete", {"cartao_id": cartao, "quando": "11h"}))
    assert "Lembrete mudado: Ligar pro contador · amanhã 11h" in mudado
    assert "Concluído: Ligar pro contador" in _ok(
        tasker.executar("concluir_lembrete", {"cartao_id": cartao})
    )


def test_criar_com_repeticao_e_pular_so_o_que_tem_vez_hoje(tasker: Tasker):
    criado = _ok(
        tasker.executar(
            "criar_lembrete", {"titulo": "Remédio", "quando": "amanhã 8h", "repeticao": "todo dia"}
        )
    )
    assert "todo dia" in criado
    r = tasker.executar("pular_hoje", {"cartao_id": _id(criado)})
    assert "não tem vez hoje" in r["erro"]


def test_adiar_so_o_que_ja_chegou(tasker: Tasker):
    futuro = _ok(tasker.executar("criar_lembrete", {"titulo": "Futuro", "quando": "amanhã 9h"}))
    r = tasker.executar("adiar_lembrete", {"cartao_id": _id(futuro)})
    assert "ainda não chegou" in r["erro"] and "mudar_lembrete" in r["erro"]
    passou = (datetime.now(UTC) - timedelta(minutes=2)).strftime("%Y-%m-%dT%H:%M:%SZ")
    chegou = _ok(tasker.executar("criar_lembrete", {"titulo": "Chegou", "quando": passou}))
    assert "Adiado 10 min: Chegou" in _ok(
        tasker.executar("adiar_lembrete", {"cartao_id": _id(chegou)})
    )


def test_desfazer_o_que_o_viking_fez(tasker: Tasker):
    criado = _ok(tasker.executar("criar_lembrete", {"titulo": "Desfazível", "quando": "amanhã 9h"}))
    desfeito = _ok(tasker.executar("desfazer_no_tasker", {"acao_id": _acao(criado)}))
    assert "Desfeito" in desfeito
    assert "Desfazível" not in _ok(tasker.executar("ver_hoje", {}))
    assert "você" in _ok(tasker.executar("ultimas_acoes", {"limite": 3}))


def test_projeto_pausado_e_recusado_com_a_frase_do_tasker(tasker: Tasker, quadro: str):
    r = tasker.executar("criar_lembrete", {"titulo": "X", "quando": "hoje 15h", "projeto": "hatan"})
    assert r["erro"] == (
        "O projeto Hatan está pausado até 2027-02-01: o lembrete não avisaria. Crie sem projeto."
    )


def test_cartao_do_quadro_e_do_dono(tasker: Tasker, quadro: str):
    r = tasker.executar("concluir_lembrete", {"cartao_id": quadro})
    assert "erro" in r and "projeto" in r["erro"]
    assert "Entregar MVP" in _ok(tasker.executar("buscar_no_tasker", {"texto": "entregar"}))


def test_o_painel_le_o_hoje_de_verdade_e_conclui_pelo_tasker(
    tasker: Tasker, sessao: Sessao, quadro
):
    """T1c: o leitor do painel contra a saída real do `hoje` (a forma não é a que eu imaginei), e o
    concluir do painel pela mesma sessão. O cartão do quadro é do dono: a recusa vem do Tasker."""
    from zoneinfo import ZoneInfo

    from lifeos.painel import acoes, real
    from lifeos.painel.acoes import AcaoRecusada

    criado = _ok(tasker.executar("criar_lembrete", {"titulo": "Comprar pão", "quando": "hoje 23h"}))
    cartao = _id(criado)
    lidos = real.de_verdade(ZoneInfo("America/Sao_Paulo"), sessao).lembretes()
    meu = next(lem for lem in lidos if lem.id == cartao)
    assert (meu.titulo, meu.secao) == ("Comprar pão", "hoje")
    assert meu.quando.startswith("hoje 23h")
    assert any(lem.id == quadro and lem.titulo == "Entregar MVP" for lem in lidos)
    painel = acoes.de_verdade(sessao)
    painel.concluir(cartao)
    assert cartao not in {lem.id for lem in real.de_verdade(ZoneInfo("UTC"), sessao).lembretes()}
    concluiu = registro.recentes(limite=1)[0]
    assert (concluiu.operacao, concluiu.origem) == ("tasker.concluir_lembrete", "painel")
    with pytest.raises(AcaoRecusada) as erro:
        painel.concluir(quadro)
    assert "projeto" in str(erro.value)
