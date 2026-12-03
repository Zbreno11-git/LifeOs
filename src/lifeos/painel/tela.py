"""O HTML do painel (D77), montado no servidor a partir do `Painel` de `estado.py`.

Todo texto que vem de uma fonte passa por `_e` (o `html.escape`, aspas incluídas) antes de entrar no
HTML: um lembrete chamado `<script>` aparece como texto. As únicas tags são as escritas aqui. O JS da
página só troca a faixa inteira pelo que `/faixa` devolve (já escapado aqui) e muda a esfera.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from html import escape

from lifeos.painel.estado import Item, Painel, Resumo


def _e(texto: str) -> str:
    return escape(texto, quote=True)


def _switch(ligado: bool | None) -> str:
    estado = "ligado" if ligado else ("desligado" if ligado is False else "sem-resposta")
    marca = "ON" if ligado else ("OFF" if ligado is False else "?")
    # Na V1 o switch só mostra (D77): não é um controle, e o leitor de tela lê o texto ao lado.
    return f'<span class="switch" data-estado="{estado}" aria-hidden="true">{marca}</span>'


def _item(item: Item, com_switch: bool) -> str:
    classe = ' class="alerta"' if item.alerta else ""
    switch = _switch(item.ligado) if com_switch else ""
    apoio = f'<span class="apoio">{_e(item.apoio)}</span>' if item.apoio else ""
    return f"<li{classe}>{switch}<span>{_e(item.texto)}</span>{apoio}</li>"


def _resumo(resumo: Resumo) -> str:
    alerta = " data-alerta" if resumo.alerta else ""
    atencao = '<span class="so-leitor">Atenção: </span>' if resumo.alerta else ""
    if resumo.itens:
        com_switch = resumo.chave == "casa"
        corpo = '<ul class="itens">' + "".join(_item(i, com_switch) for i in resumo.itens) + "</ul>"
    else:
        corpo = f'<p class="vazio">{_e(resumo.vazio or resumo.apoio)}</p>'
    return (
        f'<details class="resumo" data-chave="{_e(resumo.chave)}"{alerta}>'
        "<summary>"
        f'<span class="rotulo">{_e(resumo.rotulo)}</span>'
        f'<strong class="linha">{_e(resumo.linha)}</strong>'
        f'<span class="apoio">{atencao}{_e(resumo.apoio)}</span>'
        "</summary>"
        f'<div class="detalhe">{corpo}</div>'
        "</details>"
    )


def faixa(painel: Painel) -> str:
    """Os 4 resumos: o miolo da `<section id="faixa">`, que o JS troca a cada meio minuto."""
    return "".join(_resumo(r) for r in painel.resumos)


def pagina(painel: Painel, *, demo: bool) -> str:
    aviso = '<span class="demo">dados de demonstração</span>' if demo else ""
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Viking</title>
<meta name="theme-color" content="#101207">
<link rel="icon" href="/estatico/icone.svg" type="image/svg+xml">
<link rel="manifest" href="/estatico/painel.webmanifest">
<link rel="stylesheet" href="/estatico/tokens.css">
<link rel="stylesheet" href="/estatico/painel.css">
<script src="/estatico/painel.js" defer></script>
</head>
<body data-voz="{_e(painel.voz)}">
<header class="topo">
<p class="marca">VIKING {aviso}</p>
<p class="relogio"><time id="hora" class="hora">{_e(painel.hora)}</time>
<span id="data" class="data">{_e(painel.data)}</span></p>
</header>
<main>
<section class="palco" aria-label="A voz do Viking">
<canvas id="esfera" class="esfera" role="img" aria-label="Esfera da voz"></canvas>
<p id="palavra" class="palavra" aria-live="polite">{_e(painel.palavra)}</p>
</section>
<section id="faixa" class="faixa" aria-label="O dia">{faixa(painel)}</section>
</main>
</body>
</html>
"""
