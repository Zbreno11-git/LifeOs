"""O teste de cliques do painel (D77, P1): cada resumo clicado, em 9 tamanhos de tela.

Como `painel_conferir.py`, roda fora do `uv.lock` (`~/viking-painel/venv`) e dirige o Chrome do
Windows pela porta de depuração 9333; o painel no ar (`viking painel --demo`):

    ~/viking-painel/venv/bin/python scripts/painel_cliques.py ~/viking-painel/capturas/cliques

Em cada tela, do celular (390) à larga (1920), passando pela janela na metade do monitor (960):
- o clique abre e o 2º fecha cada resumo; o alvo tem pelo menos 44 px de altura;
- com o detalhe aberto, todo item dele chega à tela (rolando, se preciso) e não fica coberto, a
  palavra do estado não fica coberta, e **a esfera não se mexe** (nem de lado: a barra de rolagem);
- com os 4 abertos, nenhum detalhe cobre outro;
- o Esc fecha tudo e devolve o foco ao resumo; na tela larga, um clique fora fecha; no estreito,
  não (um toque para rolar não pode fechar); clicar dentro do detalhe não o fecha;
- 3 cliques seguidos terminam aberto; o Tab passa pelos 4 na ordem (depois dos botões dos pedidos,
  quando há algum) e o Espaço abre;
- o console sem erro nem aviso.
O teste de 2026-12-03 achou em 960 e 1024 px a esfera empurrada para fora da tela e a palavra
coberta. Saída 0 = tudo dentro; 1 = algo fora (a linha diz o quê).
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

URL = "http://127.0.0.1:8771/"  # o demo numa porta de teste; a 8770 é o painel de verdade (D81)
CDP = "http://127.0.0.1:9333"
LARGA = 1101  # a partir daqui o detalhe flutua por cima da esfera (painel.css)
TELAS = [
    (1920, 1080),
    (1366, 768),
    (1280, 720),
    (1280, 600),
    (1100, 900),
    (1024, 768),
    (1024, 600),
    (960, 1040),
    (390, 844),
]

CAIXA = """(s) => { const r = document.querySelector(s).getBoundingClientRect();
  return {x: r.x, y: r.y, h: r.height, b: r.bottom}; }"""
FORA_DA_TELA = """(chave) => {
  const d = document.querySelector(`details[data-chave=${chave}] .detalhe`);
  const fora = [];
  for (const li of d.querySelectorAll('li')) {
    li.scrollIntoView({block: 'nearest'});
    const r = li.getBoundingClientRect();
    const el = document.elementFromPoint(r.x + Math.min(r.width / 2, 40), r.y + r.height / 2);
    const na_tela = r.top >= 0 && r.bottom <= innerHeight + 1 && r.left >= 0 && r.right <= innerWidth;
    if (!na_tela || !el || !d.contains(el)) fora.push(li.textContent.slice(0, 30));
  }
  return fora;
}"""
PALAVRA_VISIVEL = """(() => { const p = document.getElementById('palavra');
  p.scrollIntoView({block: 'nearest'}); const r = p.getBoundingClientRect();
  const el = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2);
  return el === p || p.contains(el); })()"""
ABERTOS = "document.querySelectorAll('#faixa details[open]').length"
SOBREPOSTOS = """[...document.querySelectorAll('#faixa details[open] .detalhe')].map((d) => {
  const r = d.getBoundingClientRect();
  return [d.parentElement.dataset.chave, r.left, r.top, r.right, r.bottom]; })"""


def aberto(page: Page, chave: str) -> bool:
    return bool(page.evaluate(f"document.querySelector('details[data-chave={chave}]').open"))


def resumo(chave: str) -> str:
    return f"details[data-chave={chave}] summary"


def uma_tela(page: Page, w: int, h: int, saida: Path) -> list[str]:
    nome = f"{w}x{h}"
    problemas: list[str] = []
    page.goto(URL)
    page.wait_for_timeout(600)
    chaves = page.evaluate(
        "[...document.querySelectorAll('#faixa details')].map(d => d.dataset.chave)"
    )
    esfera0 = page.evaluate(CAIXA, "#esfera")
    print(f"== {nome}: esfera y={esfera0['y']:.0f} lado={esfera0['h']:.0f}")
    if esfera0["y"] < 0:
        problemas.append(f"{nome}: a esfera começa fora da tela ({esfera0['y']:.0f})")

    # cada resumo: abre, o que abriu chega à tela, a esfera e a palavra ficam, e fecha
    for chave in chaves:
        alvo = page.evaluate(CAIXA, resumo(chave))
        if alvo["h"] < 44:
            problemas.append(f"{nome}/{chave}: alvo de {alvo['h']:.0f} px de altura (< 44)")
        page.click(resumo(chave))
        page.wait_for_timeout(150)
        if not aberto(page, chave):
            problemas.append(f"{nome}/{chave}: o clique não abriu")
            continue
        if fora := page.evaluate(FORA_DA_TELA, chave):
            problemas.append(f"{nome}/{chave}: itens fora da tela ou cobertos: {fora}")
        esfera1 = page.evaluate(CAIXA, "#esfera")
        rolagem = page.evaluate("scrollY")
        if abs(esfera1["y"] + rolagem - esfera0["y"]) > 1 or abs(esfera1["x"] - esfera0["x"]) > 1:
            problemas.append(f"{nome}/{chave}: a esfera se mexeu ao abrir")
        if not page.evaluate(PALAVRA_VISIVEL):
            problemas.append(f"{nome}/{chave}: a palavra do estado fica coberta")
        page.screenshot(path=str(saida / f"{nome}-{chave}.png"))
        page.evaluate("scrollTo(0, 0)")
        page.click(resumo(chave))
        page.wait_for_timeout(150)
        if aberto(page, chave):
            problemas.append(f"{nome}/{chave}: o 2º clique não fechou")

    # os 4 abertos: nenhum cobre outro
    for chave in chaves:
        page.click(resumo(chave))
    page.wait_for_timeout(200)
    caixas = page.evaluate(SOBREPOSTOS)
    for i, a in enumerate(caixas):
        for b in caixas[i + 1 :]:
            if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]:
                problemas.append(f"{nome}: com tudo aberto, {a[0]} e {b[0]} se sobrepõem")
    page.screenshot(path=str(saida / f"{nome}-todos.png"), full_page=w < LARGA)

    # o clique fora: fecha na tela larga, não fecha no estreito
    if w >= LARGA:
        page.mouse.click(esfera0["x"] + 10, esfera0["y"] + 10)
        page.wait_for_timeout(150)
        if n := page.evaluate(ABERTOS):
            problemas.append(f"{nome}: o clique fora deixou {n} abertos")
    else:
        page.mouse.click(5, 5)
        if (n := page.evaluate(ABERTOS)) != len(chaves):
            problemas.append(f"{nome}: no estreito o clique fora fechou (sobraram {n})")

    # o Esc fecha tudo e devolve o foco ao resumo
    for chave in chaves:
        page.evaluate(f"document.querySelector('details[data-chave={chave}]').open = true")
    page.focus(resumo(chaves[2]))
    page.keyboard.press("Escape")
    page.wait_for_timeout(100)
    foco = page.evaluate("document.activeElement.parentElement.dataset.chave")
    if (n := page.evaluate(ABERTOS)) or foco != chaves[2]:
        problemas.append(f"{nome}: o Esc deixou {n} abertos, foco em {foco}")

    # clicar dentro do detalhe não o fecha (começa com tudo fechado, haja o Esc fechado ou não)
    page.evaluate("for (const d of document.querySelectorAll('#faixa details')) d.open = false")
    page.click(resumo(chaves[0]))
    page.click(f"details[data-chave={chaves[0]}] .detalhe li")
    if not aberto(page, chaves[0]):
        problemas.append(f"{nome}: clicar dentro do detalhe o fechou")

    # 3 cliques seguidos terminam aberto
    page.goto(URL)
    page.wait_for_timeout(300)
    for _ in range(3):
        page.click(resumo(chaves[1]))
    page.wait_for_timeout(150)
    if not aberto(page, chaves[1]):
        problemas.append(f"{nome}: 3 cliques seguidos não terminam aberto")

    # o teclado: o Tab passa pelos 4 na ordem, o Espaço abre. Com um pedido aberto (D83), a faixa
    # dele vem antes e o Tab passa primeiro pelos botões dela: pula-os sem apertar nada
    page.goto(URL)
    page.wait_for_timeout(300)
    for _ in range(page.evaluate("document.querySelectorAll('#faixa .decidir button').length")):
        page.keyboard.press("Tab")
    ordem = []
    for _ in chaves:
        page.keyboard.press("Tab")
        ordem.append(page.evaluate("document.activeElement.parentElement.dataset.chave"))
    page.keyboard.press("Space")
    abriu = page.evaluate("document.activeElement.parentElement.open")
    if ordem != chaves or not abriu:
        problemas.append(f"{nome}: o Tab deu {ordem}, o Espaço abriu={abriu}")
    return problemas


def main(saida: Path) -> int:
    saida.mkdir(parents=True, exist_ok=True)
    problemas: list[str] = []
    with sync_playwright() as p:
        navegador = p.chromium.connect_over_cdp(CDP)
        for w, h in TELAS:
            ctx = navegador.new_context(viewport={"width": w, "height": h}, has_touch=w < 600)
            page = ctx.new_page()
            console: list[str] = []
            page.on(
                "console",
                lambda m, c=console: c.append(m.text) if m.type in ("error", "warning") else None,
            )
            page.on("pageerror", lambda e, c=console: c.append(str(e)))
            problemas += uma_tela(page, w, h, saida)
            problemas += [f"{w}x{h}: console {linha}" for linha in console]
            ctx.close()
    print("problemas:", len(problemas))
    for linha in problemas:
        print("  -", linha)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else "capturas/cliques")))
