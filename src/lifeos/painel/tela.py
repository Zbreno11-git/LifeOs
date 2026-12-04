"""O HTML do painel (D77), montado no servidor a partir do `Painel` de `estado.py`.

Todo texto que vem de uma fonte passa por `_e` (o `html.escape`, aspas incluídas) antes de entrar no
HTML: um lembrete chamado `<script>` aparece como texto. As únicas tags são as escritas aqui. O JS da
página só troca a faixa inteira pelo que `/faixa` devolve (já escapado aqui) e muda a esfera.

Desde a D81 um item com `id` age: o interruptor da casa é um `<button role="switch">` e o lembrete
ganha o botão de concluir. O id vai num `data-id` escapado, e o servidor o confere de novo.

Desde a D83 a faixa começa pelos pedidos de aprovação, quando há algum: cada um com "Aprovar" e
"Recusar". O botão leva só o id da proposta; **o código de aprovação nunca chega aqui**.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from html import escape

from lifeos.painel.estado import Item, Painel, Pedidos, Resumo


def _e(texto: str) -> str:
    return escape(texto, quote=True)


def _switch(item: Item) -> str:
    ligado = item.ligado
    estado = "ligado" if ligado else ("desligado" if ligado is False else "sem-resposta")
    marca = "ON" if ligado else ("OFF" if ligado is False else "?")
    if not item.id or ligado is None:
        # Sem id, ou sem resposta do HA: só mostra, e o leitor de tela lê o texto ao lado.
        return f'<span class="switch" data-estado="{estado}" aria-hidden="true">{marca}</span>'
    return (
        f'<button type="button" class="switch" role="switch" data-estado="{estado}" '
        f'aria-checked="{"true" if ligado else "false"}" aria-label="{_e(item.texto)}" '
        f'data-acao="casa" data-id="{_e(item.id)}">{marca}</button>'
    )


def _concluir(item: Item) -> str:
    return (
        f'<button type="button" class="concluir" data-acao="lembrete" data-id="{_e(item.id)}" '
        f'aria-label="Concluir: {_e(item.texto)}" title="Concluir"></button>'
    )


def _item(item: Item, chave: str) -> str:
    classe = ' class="alerta"' if item.alerta else ""
    switch = _switch(item) if chave == "casa" else ""
    apoio = f'<span class="apoio">{_e(item.apoio)}</span>' if item.apoio else ""
    botao = _concluir(item) if chave == "lembretes" and item.id else ""
    return f"<li{classe}>{switch}<span>{_e(item.texto)}</span>{apoio}{botao}</li>"


def _resumo(resumo: Resumo) -> str:
    alerta = " data-alerta" if resumo.alerta else ""
    atencao = '<span class="so-leitor">Atenção: </span>' if resumo.alerta else ""
    if resumo.itens:
        corpo = (
            '<ul class="itens">' + "".join(_item(i, resumo.chave) for i in resumo.itens) + "</ul>"
        )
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


def _pedido(item: Item) -> str:
    ident = _e(item.id)
    return (
        f"<li><span>{_e(item.texto)}</span>"
        f'<span class="apoio">{_e(item.apoio)}</span>'
        f'<span class="decidir">'
        f'<button type="button" class="aprovar" data-acao="aprovar" data-id="{ident}" '
        f'aria-label="Aprovar: {_e(item.texto)}">Aprovar</button>'
        f'<button type="button" class="recusar" data-acao="recusar" data-id="{ident}" '
        f'aria-label="Recusar: {_e(item.texto)}">Recusar</button>'
        "</span></li>"
    )


def _pedidos(pedidos: Pedidos) -> str:
    """A faixa dos pedidos (D83), em cima dos resumos. Sem pedido e sem falha, nada."""
    titulo = '<p class="rotulo">Pedidos esperando você</p>'
    if pedidos.fora:
        return (
            '<div class="pedidos" role="region" aria-label="Pedidos de aprovação" data-alerta>'
            f'{titulo}<p class="apoio"><span class="so-leitor">Atenção: </span>Fora do ar: '
            f"{_e(pedidos.fora)}</p></div>"
        )
    if not pedidos.itens:
        return ""
    return (
        '<div class="pedidos" role="region" aria-label="Pedidos de aprovação">'
        f'{titulo}<ul class="itens">{"".join(_pedido(i) for i in pedidos.itens)}</ul></div>'
    )


def faixa(painel: Painel) -> str:
    """Os pedidos (se houver) e os 4 resumos: o miolo da `<section id="faixa">`, que o JS troca a
    cada meio minuto."""
    return _pedidos(painel.pedidos) + "".join(_resumo(r) for r in painel.resumos)


def pagina(painel: Painel, *, demo: bool, ficha: str = "", versao: str = "") -> str:
    """`ficha`: o segredo deste processo que a página devolve em cada ação (a guarda do servidor).
    `versao`: a impressão do JS e do CSS, no endereço deles: um arquivo novo é outro endereço, e o
    recarregar comum não reusa a cópia velha do cache (o app do dono ficou com o JS de antes da D81,
    sem clique, e o botão novo não fazia nada)."""
    aviso = '<span class="demo">dados de demonstração</span>' if demo else ""
    v = f"?v={_e(versao)}" if versao else ""
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Viking</title>
<meta name="theme-color" content="#101207">
<meta name="viking-ficha" content="{_e(ficha)}">
<link rel="icon" href="/estatico/icone.svg" type="image/svg+xml">
<link rel="manifest" href="/estatico/painel.webmanifest">
<link rel="stylesheet" href="/estatico/tokens.css{v}">
<link rel="stylesheet" href="/estatico/painel.css{v}">
<script src="/estatico/painel.js{v}" defer></script>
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
<p id="aviso" class="aviso" role="status" aria-live="polite" hidden></p>
</main>
</body>
</html>
"""
