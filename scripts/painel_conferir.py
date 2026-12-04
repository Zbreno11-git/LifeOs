"""A conferência renderizada do painel (D77, P1 C4): o que só se vê com um navegador de verdade.

Roda **fora** do `uv.lock`: o Playwright mora numa venv própria (`~/viking-painel/venv` no PC) e
dirige o Chrome do Windows pela porta de depuração em 127.0.0.1 (o Chromium do Playwright pede
bibliotecas do sistema que o WSL não tem; medido em 2026-12-03). Com o painel no ar
(`viking painel --demo`) e o Chrome aberto com `--remote-debugging-port=9333`:

    ~/viking-painel/venv/bin/python scripts/painel_conferir.py ~/viking-painel/capturas

Mede e imprime, sem julgar por amostra:
- os 6 estados da esfera (a voz fixada pelo `route` do `/agora`), numa folha de contato;
- a tela larga (1920×1080) e a de celular (390×844), com um detalhe aberto;
- o teclado: o primeiro Tab chega ao primeiro botão da faixa (o "Aprovar" de um pedido, D83, quando
  há pedido; senão o primeiro resumo), com o contorno de foco visível; o Tab segue até o primeiro
  resumo, e o Enter o abre;
- o movimento reduzido: a esfera desenhada e parada;
- o contraste WCAG de cada texto sobre o fundo **composto** de onde ele está (pisos: 4,5:1 texto,
  3:1 componente);
- a faixa a cada 30 s no relógio de verdade (61 s; `--sem-faixa` pula): troca e mantém o aberto;
- erros e avisos do console.
Saída 0 = tudo dentro; 1 = algo fora (a linha diz o quê).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from playwright.sync_api import Browser, Page, Route, sync_playwright

URL = "http://127.0.0.1:8771/"  # o demo numa porta de teste; a 8770 é o painel de verdade (D81)
CDP = "http://127.0.0.1:9333"
ESTADOS = ["pronto", "ouvindo", "pensando", "falando", "erro", "desligado"]
PALAVRAS = {e: e.capitalize() for e in ESTADOS}

# Texto: o seletor, e o piso (4,5 texto; 3 componente)
TEXTOS = [
    (".marca", 4.5),
    (".demo", 4.5),
    (".hora", 4.5),
    (".data", 4.5),
    (".palavra", 4.5),
    (".rotulo", 4.5),
    (".linha", 4.5),
    (".apoio", 4.5),
    (".itens li > span:not(.switch)", 4.5),
    (".switch", 3.0),
]

# No navegador: a cor de um elemento e a do primeiro fundo opaco atrás dele, em rgb.
MEDIR_JS = """
(sel) => {
  const c = document.createElement('canvas'); c.width = c.height = 1;
  const x = c.getContext('2d', {willReadFrequently: true});
  const rgb = (cor) => { x.clearRect(0,0,1,1); x.fillStyle = cor; x.fillRect(0,0,1,1);
                         return Array.from(x.getImageData(0,0,1,1).data); };
  const fundo = (el) => {
    for (let n = el; n; n = n.parentElement) {
      const b = getComputedStyle(n).backgroundColor;
      const v = rgb(b); if (v[3] === 255) return v;
    }
    return rgb(getComputedStyle(document.body).backgroundColor);
  };
  return [...document.querySelectorAll(sel)]
    .filter((el) => el.offsetParent !== null && el.textContent.trim())
    .map((el) => ({texto: el.textContent.trim().slice(0, 30),
                   cor: rgb(getComputedStyle(el).color), fundo: fundo(el),
                   px: parseFloat(getComputedStyle(el).fontSize)}));
}
"""


def _lum(rgb: list[int]) -> float:
    def canal(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = (canal(v) for v in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a: list[int], b: list[int]) -> float:
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def esperar_voz(page: Page, voz: str, prazo_s: float = 5.0) -> None:
    """Espera a página mostrar `voz`. Sem `wait_for_function`: ele avalia texto como JS, e a CSP do
    painel (sem 'unsafe-eval') o recusa, o que é a régua funcionando."""
    for _ in range(int(prazo_s / 0.1)):
        if page.evaluate("document.body.dataset.voz") == voz:
            return
        page.wait_for_timeout(100)
    raise TimeoutError(f"a página não mostrou {voz!r} em {prazo_s} s")


def fixar_voz(page: Page, voz: str) -> None:
    corpo = json.dumps({"voz": voz, "palavra": PALAVRAS[voz], "hora": "14:26", "data": "demo"})
    page.unroute("**/agora")
    page.route(
        "**/agora", lambda r: r.fulfill(status=200, content_type="application/json", body=corpo)
    )


def conferir_faixa(navegador: Browser) -> list[str]:
    problemas: list[str] = []
    ctx = navegador.new_context(viewport={"width": 1920, "height": 1080})
    page = ctx.new_page()
    pedidos: list[float] = []
    page.on("request", lambda r: pedidos.append(time.monotonic()) if "/faixa" in r.url else None)
    # a demonstração diz "daqui a 1 h 50", que muda com o minuto: a 2ª resposta repete a 1ª, senão
    # "não troca com o mesmo HTML" dependeria do relógio (falhou assim em 2026-12-03)
    primeira: list[str] = []

    def mesma_faixa(rota: Route) -> None:
        if not primeira:
            primeira.append(rota.fetch().text())
        rota.fulfill(status=200, content_type="text/html; charset=utf-8", body=primeira[0])

    page.route("**/faixa", mesma_faixa)
    page.goto(URL)
    inicio = time.monotonic()
    page.click("details[data-chave=casa] summary")
    # a marca vive só no nó velho: se ele for trocado, ela some
    marcar = "document.querySelector('#faixa details').dataset.velho = '1'"
    page.evaluate(marcar)
    for volta in (1, 2):
        alvo = inicio + 30 * volta + 1.5
        while time.monotonic() < alvo:
            page.wait_for_timeout(250)
        trocou = page.evaluate("!document.querySelector('#faixa details').dataset.velho")
        aberto = page.evaluate("document.querySelector('details[data-chave=casa]').open")
        print(
            f"faixa, volta {volta}: pedidos={len(pedidos)}"
            f" (em {[round(t - inicio, 1) for t in pedidos]} s) trocou={trocou} casa aberta={aberto}"
        )
        if len(pedidos) != volta:
            problemas.append(f"a faixa foi pedida {len(pedidos)} vezes em {30 * volta} s")
        if volta == 1 and not trocou:
            problemas.append("a 1ª atualização da faixa não trocou os resumos")
        if volta == 2 and trocou:
            problemas.append("a 2ª atualização trocou os resumos com o mesmo HTML")
        if not aberto:
            problemas.append(f"o detalhe aberto fechou na volta {volta} da faixa")
        page.evaluate(marcar)
    ctx.close()
    return problemas


def main(saida: Path) -> int:
    saida.mkdir(parents=True, exist_ok=True)
    problemas: list[str] = []
    with sync_playwright() as p:
        navegador = p.chromium.connect_over_cdp(CDP)

        # 1. tela larga: os 6 estados e o contraste
        ctx = navegador.new_context(viewport={"width": 1920, "height": 1080})
        page = ctx.new_page()
        console: list[str] = []
        page.on(
            "console",
            lambda m: (
                console.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None
            ),
        )
        page.on("pageerror", lambda e: console.append(f"pageerror: {e}"))
        page.route("**/agora", lambda r: r.continue_())
        page.goto(URL)
        quadros = []
        for voz in ESTADOS:
            fixar_voz(page, voz)
            esperar_voz(page, voz)
            page.wait_for_timeout(400)
            caminho = saida / f"esfera-{voz}.png"
            page.locator(".palco").screenshot(path=str(caminho))
            quadros.append(caminho)
            palavra = page.inner_text("#palavra")
            if palavra.strip().lower() != voz:
                problemas.append(f"a palavra do estado {voz} é {palavra!r}")
        page.screenshot(path=str(saida / "larga.png"))
        for seletor, piso in TEXTOS:
            for medida in page.evaluate(MEDIR_JS, seletor):
                razao = contraste(medida["cor"], medida["fundo"])
                if razao < piso:
                    problemas.append(
                        f"contraste {razao:.2f} < {piso} em {seletor} ({medida['texto']!r})"
                    )
                if seletor != ".switch" and medida["px"] < 13:
                    problemas.append(
                        f"texto de {medida['px']} px em {seletor} ({medida['texto']!r})"
                    )
        # o contraste da palavra de cada estado, que muda de cor
        for voz in ESTADOS:
            fixar_voz(page, voz)
            esperar_voz(page, voz)
            (medida,) = page.evaluate(MEDIR_JS, ".palavra")
            razao = contraste(medida["cor"], medida["fundo"])
            print(f"palavra {voz:10s} {razao:5.2f}:1")
            if razao < 4.5:
                problemas.append(f"a palavra {voz} tem {razao:.2f}:1")
        # um detalhe aberto: o contraste dentro dele
        page.click("details[data-chave=casa] summary")
        page.wait_for_timeout(200)
        page.screenshot(path=str(saida / "larga-casa-aberta.png"))
        for seletor, piso in TEXTOS[-2:]:
            for medida in page.evaluate(MEDIR_JS, f".resumo[open] {seletor}"):
                razao = contraste(medida["cor"], medida["fundo"])
                if razao < piso:
                    problemas.append(
                        f"contraste {razao:.2f} < {piso} no detalhe ({medida['texto']!r})"
                    )

        # 2. o teclado
        page.goto(URL)
        page.wait_for_timeout(500)
        focado = (
            "(() => { const a = document.activeElement; const s = getComputedStyle(a);"
            " return {tag: a.tagName, classe: a.className, chave: a.parentElement.dataset.chave,"
            " contorno: s.outlineStyle + ' ' + s.outlineWidth}; })()"
        )
        com_pedido = page.evaluate("!!document.querySelector('#faixa > .pedidos button.aprovar')")
        page.keyboard.press("Tab")
        foco = page.evaluate(focado)
        print("foco no primeiro Tab:", foco, "(com pedido)" if com_pedido else "")
        esperado = ("BUTTON", "aprovar") if com_pedido else ("SUMMARY", "")
        if (foco["tag"], foco["classe"] if com_pedido else "") != esperado or foco[
            "contorno"
        ].startswith("none"):
            problemas.append(f"o primeiro Tab não chega a {esperado} com contorno visível: {foco}")
        page.screenshot(path=str(saida / "foco.png"))
        for _ in range(8):  # os botões dos pedidos, até o primeiro resumo
            if foco["tag"] == "SUMMARY":
                break
            page.keyboard.press("Tab")
            foco = page.evaluate(focado)
        if foco["tag"] != "SUMMARY" or foco["contorno"].startswith("none"):
            problemas.append(f"o Tab não chega a um resumo com contorno visível: {foco}")
        page.keyboard.press("Enter")
        if not page.evaluate("document.activeElement.parentElement.open"):
            problemas.append("o Enter não abre o resumo")
        ctx.close()

        # 3. o celular
        ctx = navegador.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(URL)
        page.wait_for_timeout(800)
        largura = page.evaluate("document.documentElement.scrollWidth")
        if largura > 390:
            problemas.append(f"no celular a página tem {largura} px de largura (rola de lado)")
        caixa = page.locator("#esfera").bounding_box()
        topo = page.locator(".topo").bounding_box()
        print("esfera no celular:", caixa)
        if not caixa or caixa["height"] < 200 or caixa["y"] < topo["y"] + topo["height"]:
            problemas.append(f"no celular a esfera some ou fica atrás do topo: {caixa}")
        page.click("details[data-chave=lembretes] summary")
        page.screenshot(path=str(saida / "celular.png"), full_page=True)
        ctx.close()

        # 4. o movimento reduzido: desenhada e parada
        ctx = navegador.new_context(
            viewport={"width": 1280, "height": 800}, reduced_motion="reduce"
        )
        page = ctx.new_page()
        page.route("**/agora", lambda r: r.continue_())
        page.goto(URL)
        fixar_voz(page, "falando")
        esperar_voz(page, "falando")
        page.wait_for_timeout(300)
        a = page.evaluate("document.getElementById('esfera').toDataURL()")
        page.wait_for_timeout(700)
        b = page.evaluate("document.getElementById('esfera').toDataURL()")
        vazio = page.evaluate(
            "(() => { const c = document.getElementById('esfera');"
            " const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;"
            " for (let i = 3; i < d.length; i += 4) if (d[i]) return false; return true; })()"
        )
        print(f"movimento reduzido: parada={a == b} desenhada={not vazio}")
        if a != b or vazio:
            problemas.append("com movimento reduzido a esfera se mexe ou não aparece")
        ctx.close()

        # 5. a faixa a cada 30 s, no relógio de verdade (61 s): a 1ª pergunta troca os resumos e
        # mantém aberto o que estava aberto; a 2ª, com o mesmo HTML, não troca nada.
        if "--sem-faixa" not in sys.argv:
            problemas += conferir_faixa(navegador)

    # a folha de contato dos 6 estados
    from PIL import Image

    imagens = [Image.open(q) for q in quadros]
    w, h = imagens[0].size
    folha = Image.new("RGB", (w * 3, h * 2))
    for i, img in enumerate(imagens):
        folha.paste(img, ((i % 3) * w, (i // 3) * h))
    folha.thumbnail((1800, 1800))
    folha.save(saida / "esfera-6-estados.png")

    print("console:", console or "sem erros nem avisos")
    problemas += console
    print("problemas:", len(problemas))
    for linha in problemas:
        print("  -", linha)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "capturas")))
