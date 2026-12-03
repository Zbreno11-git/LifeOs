"""A conferência renderizada do painel **em cada largura** (D77, P2 C3): os textos cabem?

Serve ao painel com a fonte de verdade, que mostra textos que a demonstração não tem (uma seção
"Fora do ar" com o motivo, os nomes que o dono deu aos aparelhos). Como o `painel_conferir.py`,
roda fora do `uv.lock`, pelo Chrome do Windows na porta de depuração 9333:

    ~/viking-painel/venv/bin/python scripts/painel_larguras.py http://127.0.0.1:8771/ PASTA --fora

Em 390, 560, 960, 1100 e 1920 px (os extremos, a meia tela e os dois pontos de quebra), mede:
- a página não rola de lado;
- nenhum texto de resumo ou de detalhe passa da caixa dele (cortado ou vazando);
- o contraste WCAG de cada texto sobre o fundo composto (os pisos do `painel_conferir.py`);
- com `--fora`: as 4 seções dizem "Fora do ar", com o motivo, marcadas como alerta;
- erros e avisos do console.
Grava uma captura por largura, com os 4 detalhes abertos, e **não imprime texto nenhum da página**
(com os dados de verdade, seriam os compromissos do dono): só seletor, seção e números.
Saída 0 = tudo dentro; 1 = algo fora.
"""

from __future__ import annotations

import sys
from pathlib import Path

from painel_conferir import CDP, MEDIR_JS, TEXTOS, contraste
from playwright.sync_api import sync_playwright

TELAS = [(390, 844), (560, 900), (960, 1080), (1100, 900), (1920, 1080)]
SECOES = ["agenda", "lembretes", "casa", "aparelho"]

# Um texto que passa da própria caixa (cortado) ou da caixa do resumo (vazando).
SOBRAS_JS = """
() => [...document.querySelectorAll(
        '.resumo .rotulo, .resumo .linha, .resumo .apoio, .detalhe p, .detalhe li, .palavra')]
  .filter((el) => el.offsetParent !== null)
  .map((el) => {
    const r = el.getBoundingClientRect();
    const dono = (el.closest('.resumo') || document.body).getBoundingClientRect();
    return {sel: el.className || el.tagName, secao: (el.closest('.resumo') || {dataset: {}})
              .dataset.chave || '-',
            corta: el.scrollWidth > el.clientWidth + 1,
            vaza: r.right > dono.right + 1 || r.left < dono.left - 1};
  })
  .filter((m) => m.corta || m.vaza)
"""

SECOES_JS = """
() => [...document.querySelectorAll('details.resumo')].map((d) => ({
  chave: d.dataset.chave, alerta: d.hasAttribute('data-alerta'),
  linha: d.querySelector('.linha').textContent.trim(),
  apoio: d.querySelector('.apoio').textContent.trim().length}))
"""


def main(url: str, saida: Path, fora: bool) -> int:
    saida.mkdir(parents=True, exist_ok=True)
    problemas: list[str] = []
    with sync_playwright() as p:
        navegador = p.chromium.connect_over_cdp(CDP)
        for w, h in TELAS:
            ctx = navegador.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            console: list[str] = []
            page.on(
                "console",
                lambda m, c=console: c.append(m.type) if m.type in ("error", "warning") else None,
            )
            page.on("pageerror", lambda e, c=console: c.append("pageerror"))
            page.goto(url)
            page.wait_for_timeout(1200)

            secoes = page.evaluate(SECOES_JS)
            if [s["chave"] for s in secoes] != SECOES:
                problemas.append(f"{w}: as seções são {[s['chave'] for s in secoes]}")
            if fora:
                for s in secoes:
                    if s["linha"] != "Fora do ar" or not s["alerta"] or not s["apoio"]:
                        problemas.append(f"{w}: {s['chave']} não aparece fora do ar, alta")
            for chave in SECOES:
                page.click(f"details[data-chave={chave}] summary")
            page.wait_for_timeout(300)

            largura = page.evaluate("document.documentElement.scrollWidth")
            if largura > w:
                problemas.append(f"{w}: a página tem {largura} px (rola de lado)")
            sobras = page.evaluate(SOBRAS_JS)
            for m in sobras:
                tipo = "cortado" if m["corta"] else "vazando"
                problemas.append(f"{w}: texto {tipo} em {m['secao']} ({m['sel']})")
            menor = 99.0
            for seletor, piso in TEXTOS:
                for medida in page.evaluate(MEDIR_JS, seletor):
                    razao = contraste(medida["cor"], medida["fundo"])
                    menor = min(menor, razao)
                    if razao < piso:
                        problemas.append(f"{w}: contraste {razao:.2f} < {piso} em {seletor}")
            if console:
                problemas.append(f"{w}: console com {console}")
            page.screenshot(path=str(saida / f"largura-{w}.png"), full_page=True)
            print(
                f"{w:5d} px: página {largura} px · sobras {len(sobras)} · "
                f"menor contraste {menor:.2f}:1 · console {len(console)} · "
                f"voz {page.evaluate('document.body.dataset.voz')}"
            )
            ctx.close()
    print("problemas:", len(problemas))
    for linha in problemas:
        print("  -", linha)
    return 1 if problemas else 0


if __name__ == "__main__":
    argumentos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(argumentos) != 2:
        sys.exit("uso: painel_larguras.py URL PASTA [--fora]")
    sys.exit(main(argumentos[0], Path(argumentos[1]), "--fora" in sys.argv))
