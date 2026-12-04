"""Os cliques que **agem** (D81, D83), no navegador, contra o `viking painel --demo` (nunca o de verdade:
este script liga, desliga e conclui).

    viking painel --demo --porta 8771
    ~/viking-painel/venv/bin/python scripts/painel_agir.py http://127.0.0.1:8771/ PASTA

Pelo Chrome do Windows na porta de depuração 9333, como o `painel_conferir.py`. Confere, em 390 e
1920 px: o interruptor liga e desliga pelo clique e pelo teclado; o "sem resposta" não é botão; o
lembrete concluído mostra "Desfazer", o desfazer o devolve, e sem desfazer ele sai em ~5 s; um
pedido recusado mostra o aviso; o console fica limpo. Desde a D83, os pedidos da demonstração: a
faixa fica em cima dos resumos; em 390 px o "Aprovar" mostra "Desfazer", o desfazer o devolve, e o
"Recusar" tira o outro na hora; em 1920 px, um interruptor clicado durante a espera do "Aprovar" não
apaga o "Desfazer" (a corrida da revisão), o pedido sai em ~5 s, e sem pedido a faixa some. Saída 0 =
tudo certo.
"""

from __future__ import annotations

import sys
from pathlib import Path

from painel_conferir import CDP
from playwright.sync_api import sync_playwright

TELAS = [(390, 844), (1920, 1080)]


def esperar(page, js: str, ms: int = 9000) -> bool:
    """`wait_for_function` com texto não roda sob a CSP do painel: um laço de `evaluate`."""
    for _ in range(ms // 150):
        if page.evaluate(js):
            return True
        page.wait_for_timeout(150)
    return False


def main(url: str, saida: Path) -> int:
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
                lambda m, c=console: c.append(m.text) if m.type in ("error", "warning") else None,
            )
            page.on("pageerror", lambda e, c=console: c.append(f"pageerror: {e}"))
            page.goto(url)
            page.wait_for_timeout(800)

            def falta(texto: str, w: int = w) -> None:
                problemas.append(f"{w}: {texto}")

            # --- os pedidos (D83): a demonstração tem dois, um decidido por tela ---
            faixa = "document.getElementById('faixa')"
            if not page.evaluate(f"{faixa}.firstElementChild?.classList.contains('pedidos')"):
                falta("a faixa dos pedidos não está em cima dos resumos")
            if page.evaluate("document.documentElement.scrollWidth") > w:
                falta("com os pedidos, a página rola de lado")
            page.screenshot(path=str(saida / f"agir-{w}-pedidos.png"), full_page=True)
            aprovar = "button.aprovar[data-id='901']"
            recusar = "button.recusar[data-id='902']"
            if w < 1000:
                page.click(aprovar)
                if not page.locator(".pedidos button.desfazer").count():
                    falta("aprovar não mostrou o Desfazer")
                if page.locator(f"{aprovar}:visible").count():
                    falta("o Aprovar continuou visível durante a espera")
                page.screenshot(path=str(saida / f"agir-{w}-aprovado.png"), full_page=True)
                page.click(".pedidos button.desfazer")
                page.wait_for_timeout(5800)
                if not page.locator(f"{aprovar}:visible").count():
                    falta("o Desfazer não devolveu o pedido")
                page.click(recusar)
                if not esperar(page, f'!document.querySelector("{recusar}:not([hidden] *)")'):
                    falta("o pedido recusado não saiu da faixa")
            else:
                # a corrida da revisão da D83: outro clique durante a espera do Aprovar trocava a
                # faixa inteira, o Desfazer sumia e o pedido era aprovado sem volta
                page.click(aprovar)
                page.click("details[data-chave=casa] summary")
                sala = "button.switch[data-id='light.sala']"
                antes = page.get_attribute(sala, "aria-checked")
                page.click(sala)
                outro = "false" if antes == "true" else "true"
                if not esperar(
                    page, f"document.querySelector(\"{sala}\").ariaChecked === '{outro}'", 3000
                ):
                    falta("durante a espera, o interruptor não mostrou o clique")
                if not page.locator(".pedidos button.desfazer").count():
                    falta("outro clique durante a espera apagou o Desfazer do pedido")
                page.click("details[data-chave=casa] summary")
                if not esperar(page, f'!document.querySelector("{aprovar}")'):
                    falta("o pedido aprovado não saiu da faixa")
                if page.locator(".pedidos").count():
                    falta("sem pedido aberto, a faixa dos pedidos continuou na tela")
            if page.evaluate("!document.getElementById('aviso').hidden"):
                falta("decidir um pedido mostrou um aviso de erro")

            # --- a casa ---
            page.click("details[data-chave=casa] summary")
            sala = "button.switch[data-id='light.sala']"
            antes = page.get_attribute(sala, "aria-checked")
            page.click(sala)
            outro = "false" if antes == "true" else "true"
            if not esperar(page, f"document.querySelector(\"{sala}\").ariaChecked === '{outro}'"):
                falta("o clique não trocou o interruptor")
            if not page.evaluate("document.querySelector('details[data-chave=casa]').open"):
                falta("o detalhe da casa fechou depois do clique")
            page.focus(sala)
            page.keyboard.press("Space")
            if not esperar(page, f"document.querySelector(\"{sala}\").ariaChecked === '{antes}'"):
                falta("a barra de espaço não trocou o interruptor de volta")
            if page.evaluate("document.activeElement?.dataset?.id") != "light.sala":
                falta("o foco não voltou ao interruptor")
            if page.locator("button.switch[data-estado='sem-resposta']").count():
                falta("um aparelho sem resposta virou botão")
            alvo = page.eval_on_selector(sala, "e => getComputedStyle(e, '::after').inset")
            page.screenshot(path=str(saida / f"agir-{w}-casa.png"), full_page=True)

            # --- os lembretes ---
            page.click("details[data-chave=lembretes] summary")
            # a demonstração guarda o que foi concluído: uma tarefa por tela
            um = f"button.concluir[data-id='demo-{4 if w < 1000 else 5}']"
            page.click(um)
            if not page.locator("button.desfazer").count():
                falta("concluir não mostrou o Desfazer")
            page.screenshot(path=str(saida / f"agir-{w}-desfazer.png"), full_page=True)
            page.click("button.desfazer")
            page.wait_for_timeout(5800)
            if not page.locator(um).count() or page.locator("button.desfazer").count():
                falta("o Desfazer não devolveu o lembrete")
            page.click(um)
            if not esperar(page, f'!document.querySelector("{um}")'):
                falta("o lembrete concluído não saiu da lista")
            if page.evaluate("!document.getElementById('aviso').hidden"):
                falta("apareceu um aviso de erro sem erro")

            # --- uma recusa aparece alta ---
            page.evaluate(
                "document.querySelector(\"button.switch[data-id='light.sala']\").dataset.id = "
                "'light.nao-existe'"
            )
            page.click("button.switch[data-id='light.nao-existe']")
            if not esperar(page, "!document.getElementById('aviso').hidden"):
                falta("a recusa não mostrou o aviso")
            page.screenshot(path=str(saida / f"agir-{w}-aviso.png"), full_page=True)
            if page.evaluate("document.documentElement.scrollWidth") > w:
                falta("a página rola de lado")
            ruido = [c for c in console if "409" not in c]
            if ruido:
                falta(f"console: {ruido}")
            print(f"{w:5d} px: alvo do interruptor (inset) {alvo} · console {len(ruido)}")
            ctx.close()
    print("problemas:", len(problemas))
    for linha in problemas:
        print("  -", linha)
    return 1 if problemas else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("uso: painel_agir.py URL PASTA")
    sys.exit(main(sys.argv[1], Path(sys.argv[2])))
