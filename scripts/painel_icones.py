"""Gera os PNGs do app do painel (D77) a partir de `estatico/icone.svg`, pelo Chrome do Windows.

Como `painel_conferir.py`, roda fora do `uv.lock` (`~/viking-painel/venv`), com o Chrome aberto com
`--remote-debugging-port=9333`. O SVG é a fonte (`docs/painel/marca.md`, "O ícone"); quem o muda roda:

    ~/viking-painel/venv/bin/python scripts/painel_icones.py

e confere os PNGs olhando (`icone-192.png`, `icone-512.png`) antes de comitar.
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ESTATICO = Path(__file__).resolve().parent.parent / "src" / "lifeos" / "painel" / "estatico"
CDP = "http://127.0.0.1:9333"
LADOS = (192, 512)


def main() -> int:
    svg = (ESTATICO / "icone.svg").read_text()
    with sync_playwright() as p:
        navegador = p.chromium.connect_over_cdp(CDP)
        for lado in LADOS:
            ctx = navegador.new_context(viewport={"width": lado, "height": lado})
            page = ctx.new_page()
            dimensionado = svg.replace("<svg ", f'<svg width="{lado}" height="{lado}" ', 1)
            page.set_content(f"<body style='margin:0'><div>{dimensionado}</div></body>")
            destino = ESTATICO / f"icone-{lado}.png"
            page.locator("div").screenshot(path=str(destino), omit_background=True)
            ctx.close()
            print(destino)
    return 0


if __name__ == "__main__":
    sys.exit(main())
