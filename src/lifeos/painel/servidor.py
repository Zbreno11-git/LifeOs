"""O servidor do painel (D77): uma página local, **só em 127.0.0.1**. Lê, e desde a D81 age em
duas coisas (um interruptor da Casa, concluir um lembrete), só pelo clique do dono na página.

Desde a D83, uma terceira rota de ação, `POST /acao/pedido`: aprovar ou recusar um pedido do MCP,
pela mesma guarda; a página manda só o id da proposta, nunca o código.

As réguas, testadas em `tests/test_painel_servidor.py`:
- **escuta só em `HOST`** (127.0.0.1). Escutando em todas as interfaces, a rede de casa alcançaria a agenda e, na P4, as
  ações; o mesmo vale para a porta 4000 da placa;
- **recusa um `Host` que não seja local** (403), como primeira coisa de todo pedido: uma página de
  fora que aponte um nome de DNS para 127.0.0.1 (DNS rebinding) não lê nada;
- **as rotas de leitura são só `GET`**; as duas de ação são só `POST` e passam pela `_guarda`
  antes de qualquer coisa: a `Origin` tem de ser a do próprio painel (o navegador a põe em todo
  `POST`, e uma página de fora não a forja), o corpo tem de ser JSON (um formulário de outro site
  não manda `application/json` sem pedir licença), e o cabeçalho `X-Viking-Ficha` tem de trazer o
  segredo deste processo, que só a página servida aqui conhece. Sem os três, 403 e nada acontece.

As rotas são funções **síncronas** de propósito (P2): o Starlette as roda numa thread, e uma fonte
lenta (o Google, o motor, o HA) não trava o laço que atende os outros pedidos.

Todo pedido sai com a CSP `script-src 'self'` (nada inline, nada de CDN), `nosniff`, sem referrer e
sem frame; o que muda a cada pedido sai com `no-store`. Os estáticos saem com `no-cache` (o
navegador confere com o servidor antes de reusar) e a página os pede com a impressão do conteúdo
no endereço (`?v=`): sem isso, o recarregar comum do Chrome reaproveita o JS velho.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from starlette.applications import Starlette
from starlette.datastructures import Headers, MutableHeaders
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from lifeos.painel import estado, tela
from lifeos.painel.acoes import AcaoRecusada, Acoes
from lifeos.painel.fonte import Fonte

HOST = "127.0.0.1"
PORTA = 8770
HOSTS_LOCAIS = frozenset({"127.0.0.1", "localhost"})
MAX_CORPO = 512  # bytes: um id e um booleano
ESTATICO = Path(__file__).parent / "estatico"
CSP = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; "
    "connect-src 'self'; manifest-src 'self'; base-uri 'none'; form-action 'none'; "
    "frame-ancestors 'none'"
)
CABECALHOS = {
    "content-security-policy": CSP,
    "x-content-type-options": "nosniff",
    "referrer-policy": "no-referrer",
    "x-frame-options": "DENY",
}


def host_local(host: str) -> bool:
    """O nome do `Host` (sem a porta) é um dos locais. IPv6 e vazio são recusados: o painel só
    escuta em 127.0.0.1."""
    nome = host.strip().lower()
    if not nome or nome.startswith("["):
        return False
    return nome.rsplit(":", 1)[0] in HOSTS_LOCAIS


class SoLocal:
    """A primeira camada de todo pedido: o `Host` local, ou 403; e os cabeçalhos de segurança em
    toda resposta (inclusive no 403 e no 404)."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def com_cabecalhos(message: Message) -> None:
            if message["type"] == "http.response.start":
                cabecalhos = MutableHeaders(scope=message)
                for nome, valor in CABECALHOS.items():
                    cabecalhos[nome] = valor
            await send(message)

        if not host_local(Headers(scope=scope).get("host", "")):
            recusa = PlainTextResponse("O painel só abre no próprio PC (127.0.0.1).", 403)
            await recusa(scope, receive, com_cabecalhos)
            return
        await self.app(scope, receive, com_cabecalhos)


def _painel(request: Request) -> estado.Painel:
    agora: datetime = request.app.state.relogio()
    fonte: Fonte = request.app.state.fonte
    return estado.resumir(estado.ler(fonte, agora.date()), agora)


def versao_dos_estaticos(pasta: Path = ESTATICO) -> str:
    """A impressão do JS e dos dois CSS, que a página põe no endereço deles."""
    impressao = hashlib.sha256()
    for nome in ("tokens.css", "painel.css", "painel.js"):
        impressao.update((pasta / nome).read_bytes())
    return impressao.hexdigest()[:12]


class Estaticos(StaticFiles):
    """Os arquivos de `estatico/`, sempre conferidos antes de reusar (o 304 é de graça aqui)."""

    def file_response(self, *args: Any, **kwargs: Any) -> Response:
        resposta = super().file_response(*args, **kwargs)
        resposta.headers["cache-control"] = "no-cache"
        return resposta


def _sem_cache(resposta: Response) -> Response:
    resposta.headers["cache-control"] = "no-store"
    return resposta


def inicio(request: Request) -> Response:
    do_app = request.app.state
    html = tela.pagina(_painel(request), demo=do_app.demo, ficha=do_app.ficha, versao=do_app.versao)
    return _sem_cache(HTMLResponse(html))


def faixa(request: Request) -> Response:
    return _sem_cache(HTMLResponse(tela.faixa(_painel(request))))


def agora(request: Request) -> Response:
    """O que muda a cada segundo: a esfera e a hora. A P3 troca a voz por um canal da ponte."""
    instante: datetime = request.app.state.relogio()
    voz, palavra = estado.esfera(estado.ler_voz(request.app.state.fonte))
    painel_hora = instante.strftime("%H:%M")
    return _sem_cache(
        JSONResponse(
            {"voz": voz, "palavra": palavra, "hora": painel_hora, "data": estado.data(instante)}
        )
    )


# --- agir (D81) ----------------------------------------------------------------------------------


def _guarda(request: Request) -> bool:
    """O pedido veio da página deste painel, neste processo. É a primeira instrução das rotas de
    ação: o `Host` local já foi conferido pela `SoLocal`."""
    cabecalhos = request.headers
    if cabecalhos.get("origin", "") != f"http://{cabecalhos.get('host', '')}":
        return False
    if cabecalhos.get("sec-fetch-site", "same-origin") != "same-origin":
        return False
    if cabecalhos.get("content-type", "").split(";")[0].strip().lower() != "application/json":
        return False
    ficha: str = request.app.state.ficha
    return hmac.compare_digest(cabecalhos.get("x-viking-ficha", "").encode(), ficha.encode())


async def _pedido(request: Request) -> dict[str, Any] | None:
    try:
        if int(request.headers.get("content-length", "0")) > MAX_CORPO:
            return None
        cru = await request.body()
        dados = json.loads(cru) if len(cru) <= MAX_CORPO else None
    except ValueError:
        return None
    return dados if isinstance(dados, dict) else None


def _recusa(codigo: int, motivo: str) -> Response:
    return _sem_cache(JSONResponse({"ok": False, "motivo": motivo}, codigo))


async def _agir(
    request: Request, secoes: tuple[str, ...], fazer: Callable[[Acoes, dict[str, Any]], None]
):
    if not _guarda(request):
        return _recusa(403, "pedido recusado: recarregue o painel")
    acoes: Acoes | None = request.app.state.acoes
    dados = await _pedido(request)
    if acoes is None or dados is None or not isinstance(dados.get("id"), str):
        return _recusa(400, "pedido inválido")
    from starlette.concurrency import run_in_threadpool

    try:
        await run_in_threadpool(fazer, acoes, dados)
    except AcaoRecusada as exc:
        return _recusa(409, str(exc))
    finally:
        esquecer = getattr(request.app.state.fonte, "esquecer", None)
        if esquecer is not None:
            for secao in secoes:
                esquecer(secao)  # feita ou não, a próxima leitura dessa seção é de verdade
    return _sem_cache(JSONResponse({"ok": True}))


async def acao_casa(request: Request) -> Response:
    def fazer(acoes: Acoes, dados: dict[str, Any]) -> None:
        if not isinstance(dados.get("ligar"), bool):
            raise AcaoRecusada("pedido inválido")
        acoes.acionar(dados["id"], dados["ligar"])

    return await _agir(request, ("casa",), fazer)


async def acao_lembrete(request: Request) -> Response:
    return await _agir(request, ("lembretes",), lambda acoes, dados: acoes.concluir(dados["id"]))


async def acao_pedido(request: Request) -> Response:
    """Aprovar ou recusar um pedido do MCP (D83). A página manda só o id da proposta; o código é
    relido no `acoes.py`, e nunca passa por aqui."""

    def fazer(acoes: Acoes, dados: dict[str, Any]) -> None:
        if not isinstance(dados.get("aprovar"), bool):
            raise AcaoRecusada("pedido inválido")
        if dados["aprovar"] is True:
            acoes.aprovar(dados["id"])
        else:
            acoes.recusar(dados["id"])

    return await _agir(request, ("pedidos", "agenda"), fazer)


ROTAS = [
    Route("/", inicio, methods=["GET"]),
    Route("/faixa", faixa, methods=["GET"]),
    Route("/agora", agora, methods=["GET"]),
    Route("/acao/casa", acao_casa, methods=["POST"]),
    Route("/acao/lembrete", acao_lembrete, methods=["POST"]),
    Route("/acao/pedido", acao_pedido, methods=["POST"]),
    Mount("/estatico", app=Estaticos(directory=ESTATICO), name="estatico"),
]


def app(
    fonte: Fonte, relogio: Callable[[], datetime], *, demo: bool, acoes: Acoes | None = None
) -> Starlette:
    aplicacao = Starlette(routes=ROTAS, middleware=[Middleware(SoLocal)])
    aplicacao.state.fonte = fonte
    aplicacao.state.acoes = acoes
    aplicacao.state.ficha = secrets.token_urlsafe(32)  # nova a cada partida do painel
    aplicacao.state.versao = versao_dos_estaticos()  # lida uma vez, na partida
    aplicacao.state.relogio = relogio
    aplicacao.state.demo = demo
    return aplicacao


def servir(
    fonte: Fonte,
    relogio: Callable[[], datetime],
    *,
    demo: bool,
    porta: int = PORTA,
    acoes: Acoes | None = None,
) -> None:
    import uvicorn

    print(f"Painel do Viking em http://{HOST}:{porta}  (Ctrl-C desliga)", flush=True)
    uvicorn.run(
        app(fonte, relogio, demo=demo, acoes=acoes),
        host=HOST,
        port=porta,
        log_level="warning",
        access_log=False,
    )
