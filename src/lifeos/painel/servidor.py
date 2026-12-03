"""O servidor do painel (D77): uma página local, **só em 127.0.0.1**, e na V1 só lê.

Três réguas, testadas em `tests/test_painel_servidor.py`:
- **escuta só em `HOST`** (127.0.0.1). Escutando em todas as interfaces, a rede de casa alcançaria a agenda e, na P4, as
  ações; o mesmo vale para a porta 4000 da placa;
- **recusa um `Host` que não seja local** (403), como primeira coisa de todo pedido: uma página de
  fora que aponte um nome de DNS para 127.0.0.1 (DNS rebinding) não lê nada;
- **só rotas `GET`** na V1; agir pela tela é a P4, com outra decisão.

As rotas são funções **síncronas** de propósito (P2): o Starlette as roda numa thread, e uma fonte
lenta (o Google, o motor, o HA) não trava o laço que atende os outros pedidos.

Todo pedido sai com a CSP `script-src 'self'` (nada inline, nada de CDN), `nosniff`, sem referrer e
sem frame; o que muda a cada pedido sai com `no-store`.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

from starlette.applications import Starlette
from starlette.datastructures import Headers, MutableHeaders
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import HTMLResponse, JSONResponse, PlainTextResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from lifeos.painel import estado, tela
from lifeos.painel.fonte import Fonte

HOST = "127.0.0.1"
PORTA = 8770
HOSTS_LOCAIS = frozenset({"127.0.0.1", "localhost"})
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


def _sem_cache(resposta: Response) -> Response:
    resposta.headers["cache-control"] = "no-store"
    return resposta


def inicio(request: Request) -> Response:
    html = tela.pagina(_painel(request), demo=request.app.state.demo)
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


ROTAS = [
    Route("/", inicio, methods=["GET"]),
    Route("/faixa", faixa, methods=["GET"]),
    Route("/agora", agora, methods=["GET"]),
    Mount("/estatico", app=StaticFiles(directory=ESTATICO), name="estatico"),
]


def app(fonte: Fonte, relogio: Callable[[], datetime], *, demo: bool) -> Starlette:
    aplicacao = Starlette(routes=ROTAS, middleware=[Middleware(SoLocal)])
    aplicacao.state.fonte = fonte
    aplicacao.state.relogio = relogio
    aplicacao.state.demo = demo
    return aplicacao


def servir(
    fonte: Fonte, relogio: Callable[[], datetime], *, demo: bool, porta: int = PORTA
) -> None:
    import uvicorn

    print(f"Painel do Viking em http://{HOST}:{porta}  (Ctrl-C desliga)", flush=True)
    uvicorn.run(
        app(fonte, relogio, demo=demo),
        host=HOST,
        port=porta,
        log_level="warning",
        access_log=False,
    )
