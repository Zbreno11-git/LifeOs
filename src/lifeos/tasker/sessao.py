"""A conversa com o servidor MCP do Tasker: o `python.exe` da venv dele, por stdio (T1, D90).

O SDK `mcp` (a mesma versão do Tasker) é assíncrono e a ponte e o painel não: a sessão roda num laço
do `anyio` numa thread própria (o portal), e cada chamada espera ali, **uma de cada vez**. Uma sessão
aberta se reaproveita: subir o Tasker leva ~1,8 s, e uma chamada ~130 ms (medido em 2026-12-12).

Ao abrir, o `tools/list` real se compara com `contrato.FERRAMENTAS`: divergiu, a sessão não abre e o log
diz o que mudou (o Tasker pode mudar com um `git pull` do lado de lá). Uma chamada que cai no meio (o
processo morreu, o prazo de 15 s passou) derruba a sessão; a próxima abre outra. Se a chamada chegou
ou não, daqui não se sabe: `TaskerFora(incerta=True)`, e quem chamou decide (uma escrita não se repete).

**Nenhum teste abre o banco do dono:** sob o pytest, a sessão só abre com `dados` (a pasta de teste,
`TASKER_DADOS`, que só chega ao Windows pelo `WSLENV`). Sem `dados`, o Tasker abre o banco real.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import logging
import os
import sys
import threading
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from lifeos.tasker import contrato

log = logging.getLogger("viking.tasker")

PRAZO_S = 15.0  # cada chamada (e o `initialize`); o Tasker responde em ms (subir: ~1,8 s)
_USUARIOS = Path("/mnt/c/Users")
# O interop do WSL às vezes não sobe o processo do Windows ("UtilAcceptVsock: accept4 failed 110",
# em rajadas: 2 seguidas em 6 rodadas de 2026-12-12, ~10 s cada): abrir (e achar o python) tenta 3 vezes.
TENTATIVAS = 3


class TaskerFora(RuntimeError):
    """Não deu para falar com o Tasker. O texto é para o modelo; o motivo cru fica no log (a classe).
    `incerta`: a chamada pode ter chegado ao Tasker antes de cair."""

    def __init__(self, texto: str, *, incerta: bool = False):
        super().__init__(texto)
        self.incerta = incerta


class SemBancoDeTeste(RuntimeError):
    """Um teste tentou abrir o Tasker sem `TASKER_DADOS`: abriria o banco do dono."""


@dataclass(frozen=True)
class Resposta:
    texto: str
    erro: bool  # o Tasker recusou (o `isError` do MCP); o texto é a frase dele, como veio


def python_do_tasker() -> Path | None:
    """O `python.exe` da venv do Tasker: `VIKING_TASKER_PYTHON`, ou o único
    `/mnt/c/Users/*/tasker/.venv/Scripts/python.exe`. None fora do WSL, sem nenhum ou com mais de um.

    Sem abrir processo: o `cmd.exe` pelo interop travou 1 vez em 12 (medido em 2026-12-12, só soltou no
    prazo de 10 s). Nem `glob`: ele engole o erro de disco, e o `/mnt/c` cai junto com o interop (o mesmo
    vsock). "Não existe" é ausência; outro erro do disco, tenta-se de novo. O caminho nunca vai ao log."""
    if valor := os.getenv("VIKING_TASKER_PYTHON"):
        return Path(valor).expanduser()
    if not _USUARIOS.is_dir():
        return None
    for _tentativa in range(TENTATIVAS):
        try:
            achados = _procurar()
        except OSError as exc:
            log.error("tasker: o disco do Windows falhou: %s", type(exc).__name__)
            continue
        if len(achados) == 1:
            return achados[0]
        log.error("tasker: achei %d python.exe do Tasker (use VIKING_TASKER_PYTHON)", len(achados))
        return None
    return None


_AUSENTE = (FileNotFoundError, NotADirectoryError, PermissionError)


def _procurar() -> list[Path]:
    achados = []
    with os.scandir(_USUARIOS) as entradas:
        for entrada in entradas:
            python = Path(entrada.path) / "tasker" / ".venv" / "Scripts" / "python.exe"
            try:
                python.stat()
            except _AUSENTE:  # "All Users", "Public": não é aqui
                continue
            achados.append(python)
    return sorted(achados)


def _sob_teste() -> bool:
    return "pytest" in sys.modules


def _cliente_padrao(python: Path, dados: Path | None, prazo_s: float) -> Any:
    from mcp import Client
    from mcp.client.stdio import StdioServerParameters

    env = {"TASKER_DADOS": str(dados), "WSLENV": "TASKER_DADOS/p"} if dados is not None else None
    parametros = StdioServerParameters(
        command=str(python), args=["-m", "tasker.mcp", "--perfil", "viking"], env=env
    )
    return Client(parametros, read_timeout_seconds=prazo_s)


class Sessao:
    """Uma sessão com o Tasker, aberta na primeira chamada e reaproveitada. `fechar` no fim."""

    def __init__(
        self,
        python: Path,
        *,
        dados: Path | None = None,
        prazo_s: float = PRAZO_S,
        cliente: Callable[[Path, Path | None, float], Any] = _cliente_padrao,
    ):
        self.python = python
        self.dados = dados
        self.prazo_s = prazo_s
        self._fazer_cliente = cliente
        self._vez = threading.Lock()
        self._portal_cm: AbstractContextManager[Any] | None = None
        self._portal: Any = None
        self._cliente_cm: AbstractContextManager[Any] | None = None
        self._cliente: Any = None

    # --- abrir e fechar ------------------------------------------------------------------------

    def _abrir(self) -> None:
        if _sob_teste() and self.dados is None:
            raise SemBancoDeTeste("teste sem TASKER_DADOS: abriria o banco do dono")
        for tentativa in range(1, TENTATIVAS + 1):
            try:
                lista = self._subir()
                break
            except Exception as exc:  # noqa: BLE001 - o processo, o interop, o SDK: só a classe no log
                self._derrubar()
                log.error(
                    "tasker: não abriu (%d de %d): %s", tentativa, TENTATIVAS, type(exc).__name__
                )
        else:
            raise TaskerFora("o Tasker não abriu")
        diferencas = contrato.divergencias((f.name, f.input_schema) for f in lista.tools)
        if diferencas:
            self._derrubar()
            # Alto e com o que mudou: os nomes e os tipos são do contrato, nada do dono.
            log.error(
                "tasker: o contrato mudou, os lembretes ficam fora: %s", "; ".join(diferencas)
            )
            raise TaskerFora("o Tasker mudou e o Viking ainda não sabe usar a versão nova")
        log.info("tasker: aberto")

    def _subir(self) -> Any:
        """Sobe o processo e devolve o `tools/list`. Até aqui nenhuma ferramenta foi chamada."""
        from anyio.from_thread import start_blocking_portal

        self._portal_cm = start_blocking_portal()
        self._portal = self._portal_cm.__enter__()
        cliente = self._fazer_cliente(self.python, self.dados, self.prazo_s)
        # O mesmo task entra e sai do contexto do cliente (o `anyio` exige): o portal cuida disso.
        self._cliente_cm = self._portal.wrap_async_context_manager(cliente)
        self._cliente = self._cliente_cm.__enter__()
        return self._portal.call(self._cliente.list_tools)

    def _derrubar(self) -> None:
        cliente_cm, portal_cm = self._cliente_cm, self._portal_cm
        self._cliente_cm = self._cliente = self._portal_cm = self._portal = None
        for cm in (cliente_cm, portal_cm):
            if cm is None:
                continue
            try:
                cm.__exit__(None, None, None)
            except Exception as exc:  # noqa: BLE001 - fechar o que já caiu: só a classe no log
                log.warning("tasker: fechar falhou: %s", type(exc).__name__)

    def abrir(self) -> None:
        """Abre já, se fechada (a partida da ponte, numa thread: a 1ª fala não paga a subida nem
        as tentativas do interop). `TaskerFora` se não abriu; a próxima chamada tenta de novo."""
        with self._vez:
            if self._cliente is None:
                self._abrir()

    def fechar(self) -> None:
        with self._vez:
            self._derrubar()

    @property
    def aberta(self) -> bool:
        return self._cliente is not None

    # --- uma chamada ---------------------------------------------------------------------------

    def chamar(self, nome_no_tasker: str, argumentos: dict[str, Any]) -> Resposta:
        """A resposta do Tasker (a recusa dele também). `TaskerFora` se ele não abriu ou caiu."""
        with self._vez:
            if self._cliente is None:
                self._abrir()
            try:
                resultado = self._portal.call(self._cliente.call_tool, nome_no_tasker, argumentos)
            except Exception as exc:  # noqa: BLE001 - caiu no meio: só a classe no log
                self._derrubar()
                log.error("tasker: %s caiu no meio: %s", nome_no_tasker, type(exc).__name__)
                raise TaskerFora("o Tasker não respondeu", incerta=True) from None
        textos = [getattr(c, "text", "") for c in resultado.content or []]
        texto, erro = "\n".join(t for t in textos if t), bool(resultado.is_error)
        # A recusa chega como "Error executing tool <nome>: <a frase do Tasker>" (o SDK do servidor
        # embrulha; medido em 2026-12-12). Sai só o embrulho, e a frase fica byte a byte (a spec, §3.4).
        embrulho = f"Error executing tool {nome_no_tasker}: "
        if erro and texto.startswith(embrulho):
            texto = texto[len(embrulho) :]
        return Resposta(texto, erro)
