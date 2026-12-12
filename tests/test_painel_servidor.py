"""O servidor do painel (D77, P1): só 127.0.0.1, só `Host` local, só leitura, e todo texto escapado.

As réguas que importam aqui (`painel/servidor.py`):
- o bind em 127.0.0.1 (lido no `uvicorn.run` de verdade, e nenhum `0.0.0.0` no pacote);
- um `Host` que não seja local leva 403 em toda rota, inclusive nos estáticos;
- só `GET` (a V1 não age; a P4 é outra decisão);
- a CSP sem inline e sem CDN, e nenhum endereço de fora nos estáticos;
- o texto de uma fonte nunca vira HTML.
"""

from __future__ import annotations

import hashlib
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
from starlette.routing import Mount, Route
from starlette.testclient import TestClient

from lifeos.painel import servidor
from lifeos.painel.demo import Demo
from lifeos.painel.fonte import (
    PEDIDO_APAGAR,
    Aparelho,
    Compromisso,
    Dispositivo,
    FonteFora,
    Lembrete,
    Pedido,
)

RAIZ = Path(__file__).resolve().parents[1]
PACOTE = RAIZ / "src" / "lifeos" / "painel"
SP = ZoneInfo("America/Sao_Paulo")
AGORA = datetime(2026, 12, 2, 14, 26, tzinfo=SP)
INJECAO = "<script>alert(1)</script>\"'&"


def cliente(fonte=None, *, demo=True, host="127.0.0.1:8770") -> TestClient:
    aplicacao = servidor.app(fonte or Demo(lambda: AGORA), lambda: AGORA, demo=demo)
    return TestClient(aplicacao, base_url=f"http://{host}")


class Maliciosa(Demo):
    """Uma fonte cujos textos tentam virar HTML (um e-mail, um evento de outra pessoa)."""

    def agenda(self, dia):
        return [Compromisso(INJECAO, AGORA.replace(hour=16))]

    def lembretes(self):
        return [Lembrete(INJECAO, "hoje")]

    def casa(self):
        return [Dispositivo(INJECAO, True)]

    def aparelho(self):
        return Aparelho(INJECAO, ponte=True, detalhe=INJECAO)

    def voz(self):
        return INJECAO

    def pedidos(self):
        expira = AGORA.replace(hour=17)
        return [Pedido("7", PEDIDO_APAGAR, INJECAO, INJECAO, "", expira)]


# --- o bind e o Host -----------------------------------------------------------------------------


def test_servir_escuta_so_em_127_0_0_1(monkeypatch):
    chamado = {}
    import uvicorn

    monkeypatch.setattr(uvicorn, "run", lambda app, **kw: chamado.update(kw))
    servidor.servir(Demo(lambda: AGORA), lambda: AGORA, demo=True, porta=8771)
    assert chamado["host"] == "127.0.0.1"
    assert chamado["port"] == 8771


def test_nenhum_0_0_0_0_no_pacote_do_painel():
    for arquivo in PACOTE.rglob("*.py"):
        assert "0.0.0.0" not in arquivo.read_text(), arquivo


@pytest.mark.parametrize(
    "host",
    ["127.0.0.1", "127.0.0.1:8770", "localhost", "localhost:8770", "LOCALHOST:8770"],
)
def test_host_local_passa(host):
    assert servidor.host_local(host)


@pytest.mark.parametrize(
    "host",
    [
        "",
        "evil.example",
        "evil.example:8770",
        "192.168.0.10:8770",
        "100.67.0.1:8770",
        "127.0.0.1.evil.example",
        "localhost.evil.example:8770",
        "[::1]:8770",
        "0.0.0.0:8770",
    ],
)
def test_host_de_fora_e_recusado(host):
    assert not servidor.host_local(host)


@pytest.mark.parametrize("rota", ["/", "/faixa", "/agora", "/estatico/painel.js", "/nao-existe"])
def test_host_de_fora_leva_403_em_toda_rota(rota):
    resposta = cliente(host="evil.example").get(rota)
    assert resposta.status_code == 403
    assert "Dentista" not in resposta.text and "tarefas" not in resposta.text
    assert resposta.headers["content-security-policy"] == servidor.CSP


def test_rebinding_com_o_host_de_outro_nome_nao_le_nada():
    """Uma página de fora que aponta o próprio nome para 127.0.0.1 chega com o Host dela."""
    resposta = cliente().get("/agora", headers={"host": "ataque.example:8770"})
    assert resposta.status_code == 403


# --- só leitura ----------------------------------------------------------------------------------


ACOES = {"/acao/casa", "/acao/lembrete", "/acao/pedido"}  # D81, D83


def test_so_as_rotas_de_acao_escrevem_e_elas_nao_leem():
    """D77, D81 e D83: toda rota é só de leitura, menos as três de ação, que são só `POST`."""
    vistas = set()
    for rota in servidor.ROTAS:
        if isinstance(rota, Mount):
            assert rota.path == "/estatico"
            continue
        assert isinstance(rota, Route)
        if rota.path in ACOES:
            vistas.add(rota.path)
            assert rota.methods == {"POST"}, rota.path
        else:
            assert rota.methods <= {"GET", "HEAD"}, rota.path
    assert vistas == ACOES


@pytest.mark.parametrize("metodo", ["post", "put", "patch", "delete"])
@pytest.mark.parametrize("rota", ["/", "/faixa", "/agora", "/estatico/painel.js"])
def test_escrever_e_recusado(metodo, rota):
    resposta = getattr(cliente(), metodo)(rota)
    assert resposta.status_code == 405


# --- os cabeçalhos -------------------------------------------------------------------------------


@pytest.mark.parametrize("rota", ["/", "/faixa", "/agora", "/estatico/painel.css", "/nao-existe"])
def test_cabecalhos_de_seguranca_em_toda_resposta(rota):
    resposta = cliente().get(rota)
    for nome, valor in servidor.CABECALHOS.items():
        assert resposta.headers[nome] == valor


def test_csp_sem_inline_sem_eval_e_sem_outro_endereco():
    diretivas = dict(d.strip().split(" ", 1) for d in servidor.CSP.split(";"))
    assert diretivas["default-src"] == "'none'"
    assert diretivas["script-src"] == "'self'"
    assert diretivas["frame-ancestors"] == "'none'"
    assert diretivas["manifest-src"] == "'self'"  # o app instalado no Chrome lê o ícone daqui
    for valor in diretivas.values():
        assert "unsafe" not in valor and "http" not in valor and "*" not in valor


@pytest.mark.parametrize("rota", ["/", "/faixa", "/agora"])
def test_o_que_muda_a_cada_pedido_nao_fica_em_cache(rota):
    assert cliente().get(rota).headers["cache-control"] == "no-store"


# --- o HTML --------------------------------------------------------------------------------------


@pytest.mark.parametrize("rota", ["/", "/faixa"])
def test_texto_das_fontes_e_escapado(rota):
    html = cliente(Maliciosa(lambda: AGORA)).get(rota).text
    assert "<script>alert" not in html
    assert "&lt;script&gt;alert(1)&lt;/script&gt;&quot;&#x27;&amp;" in html


def test_a_pagina_nao_tem_script_nem_estilo_inline():
    html = cliente().get("/").text
    v = servidor.versao_dos_estaticos()
    assert re.findall(r"<script\b[^>]*>", html) == [
        f'<script src="/estatico/painel.js?v={v}" defer>'
    ]
    assert "<style" not in html and " style=" not in html
    assert not re.search(r"\son[a-z]+\s*=", html)


def test_voz_maliciosa_vira_sem_sinal_e_nao_vai_ao_atributo():
    pagina = cliente(Maliciosa(lambda: AGORA)).get("/").text
    assert '<body data-voz="desligado">' in pagina
    assert cliente(Maliciosa(lambda: AGORA)).get("/agora").json()["voz"] == "desligado"


def test_demo_avisa_que_os_dados_sao_de_demonstracao():
    assert "dados de demonstração" in cliente(demo=True).get("/").text
    assert "dados de demonstração" not in cliente(demo=False).get("/").text


def test_a_pagina_mostra_o_dia_da_demonstracao():
    html = cliente().get("/").text
    assert "16:30 Dentista" in html
    assert "2 hoje · 1 nos próximos 7 dias" in html
    assert 'data-chave="casa" data-alerta' in html
    assert (
        '<button type="button" class="switch" role="switch" data-estado="ligado" '
        'aria-checked="true" aria-label="Luzes de Natal" data-acao="casa" data-id="light.natal">ON'
        "</button>"
    ) in html
    # sem resposta do HA: só mostra, não é botão
    assert '<span class="switch" data-estado="sem-resposta" aria-hidden="true">?</span>' in html
    assert 'data-acao="lembrete" data-id="demo-4" aria-label="Concluir: Trocar o filtro' in html


def test_secao_fora_do_ar_aparece_na_pagina():
    class SemAgenda(Demo):
        def agenda(self, dia):
            raise FonteFora("a agenda não respondeu")

    html = cliente(SemAgenda(lambda: AGORA)).get("/").text
    assert "Fora do ar" in html and "a agenda não respondeu" in html


def test_agora_devolve_a_voz_e_a_hora():
    dados = cliente().get("/agora").json()
    assert set(dados) == {"voz", "palavra", "hora", "data"}
    assert (dados["hora"], dados["data"]) == ("14:26", "quarta, 2 de dezembro")


# --- os estáticos --------------------------------------------------------------------------------


def test_tokens_do_painel_sao_a_copia_exata_dos_da_marca():
    """`docs/painel/tokens.css` é a fonte única (D77); o painel serve uma cópia, que não diverge."""
    assert (PACOTE / "estatico" / "tokens.css").read_bytes() == (
        RAIZ / "docs" / "painel" / "tokens.css"
    ).read_bytes()


def test_estaticos_nao_chamam_nada_de_fora():
    for arquivo in (PACOTE / "estatico").glob("*.*"):
        if arquivo.suffix in {".js", ".css", ".html", ".webmanifest"}:
            texto = arquivo.read_text()
            assert not re.search(r"https?://", texto), arquivo
            assert "@import" not in texto, arquivo


def test_o_js_nao_usa_eval_nem_monta_html_com_dado():
    js = (PACOTE / "estatico" / "painel.js").read_text()
    assert "eval(" not in js and "new Function" not in js
    # o único innerHTML é a faixa que o servidor já escapou
    assert js.count("innerHTML") == 1 and "faixa.innerHTML = html;" in js


FONTES = {
    "Saira-wdth-wght.ttf": (
        "9d050fc5a01c85f74c4257c207d50b55d1e40c37308c642f974a2c5003231dde",
        "OFL-Saira.txt",
    ),
    "AtkinsonHyperlegible-Regular.ttf": (
        "7fb917c89019896d0b52ee84b7cbb3304c18cb90b19a62f5e32712bd23e97669",
        "OFL-AtkinsonHyperlegible.txt",
    ),
    "AtkinsonHyperlegible-Bold.ttf": (
        "5a3b0c8cc8ca545155150b4512a1fa248298df121c50d6557e651e61fbdab92f",
        "OFL-AtkinsonHyperlegible.txt",
    ),
}


@pytest.mark.parametrize("nome", sorted(FONTES))
def test_cada_fonte_e_a_baixada_e_tem_a_licenca_ao_lado(nome):
    pasta = PACOTE / "estatico" / "fontes"
    sha, licenca = FONTES[nome]
    assert hashlib.sha256((pasta / nome).read_bytes()).hexdigest() == sha
    texto = (pasta / licenca).read_text()
    assert "SIL Open Font License, Version 1.1" in texto


def test_toda_fonte_da_pasta_esta_na_lista():
    pasta = PACOTE / "estatico" / "fontes"
    assert {p.name for p in pasta.glob("*.ttf")} == set(FONTES)


def test_o_css_so_carrega_as_fontes_da_pasta():
    css = (PACOTE / "estatico" / "painel.css").read_text()
    assert set(re.findall(r'url\("fontes/([^"]+)"\)', css)) == set(FONTES)


def test_estatico_e_servido_com_o_tipo_certo():
    c = cliente()
    assert c.get("/estatico/painel.js").headers["content-type"].startswith("text/javascript")
    assert c.get("/estatico/painel.css").headers["content-type"].startswith("text/css")
    assert c.get("/estatico/../servidor.py").status_code == 404


def test_a_pagina_pede_o_js_e_o_css_pela_impressao_do_conteudo():
    """O app do dono ficou com o JS de antes da D81 (sem clique) depois de recarregar: o Chrome
    reusava o subrecurso em cache. Com a impressão no endereço, um arquivo novo é outro endereço."""
    html = cliente().get("/").text
    v = servidor.versao_dos_estaticos()
    assert re.fullmatch(r"[0-9a-f]{12}", v)
    for nome in ("tokens.css", "painel.css", "painel.js"):
        assert f'"/estatico/{nome}?v={v}"' in html, nome
        assert cliente().get(f"/estatico/{nome}?v={v}").status_code == 200


@pytest.mark.parametrize("nome", ["tokens.css", "painel.css", "painel.js"])
def test_a_impressao_muda_quando_um_dos_arquivos_muda(tmp_path, nome):
    for arquivo in ("tokens.css", "painel.css", "painel.js"):
        (tmp_path / arquivo).write_bytes((servidor.ESTATICO / arquivo).read_bytes())
    antes = servidor.versao_dos_estaticos(tmp_path)
    assert antes == servidor.versao_dos_estaticos()
    (tmp_path / nome).write_bytes((tmp_path / nome).read_bytes() + b"\n")
    assert servidor.versao_dos_estaticos(tmp_path) != antes


@pytest.mark.parametrize("nome", ["painel.js", "painel.css", "tokens.css", "painel.webmanifest"])
def test_o_estatico_e_conferido_antes_de_reusar(nome):
    c = cliente()
    resposta = c.get(f"/estatico/{nome}")
    assert resposta.headers["cache-control"] == "no-cache"
    de_novo = c.get(f"/estatico/{nome}", headers={"if-none-match": resposta.headers["etag"]})
    assert de_novo.status_code == 304
    assert de_novo.headers["cache-control"] == "no-cache"


def _lado_do_png(dados: bytes) -> tuple[int, int]:
    assert dados[:8] == b"\x89PNG\r\n\x1a\n" and dados[12:16] == b"IHDR"
    return int.from_bytes(dados[16:20], "big"), int.from_bytes(dados[20:24], "big")


def test_o_app_instalado_tem_manifesto_e_icones_do_tamanho_declarado():
    """O Chrome tira o ícone da janela instalada do manifesto (o dono instalou e ficou sem ícone)."""
    c = cliente()
    assert '<link rel="manifest" href="/estatico/painel.webmanifest">' in c.get("/").text
    resposta = c.get("/estatico/painel.webmanifest")
    assert resposta.headers["content-type"].startswith("application/manifest+json")
    manifesto = resposta.json()
    assert manifesto["start_url"] == "/" and manifesto["display"] == "standalone"
    # o id próprio dá ao app outra pasta e outro .ico: o Windows guardava, pelo caminho, o "V" da
    # 1ª instalação (sem manifesto), e o atalho da área de trabalho não pegava o capacete
    assert manifesto["id"] == "/painel"
    pngs = [i for i in manifesto["icons"] if i["type"] == "image/png"]
    assert {i["sizes"] for i in pngs} >= {"192x192", "512x512"}
    for icone in manifesto["icons"]:
        assert icone["src"].startswith("/estatico/")
        servido = c.get(icone["src"])
        assert servido.status_code == 200, icone["src"]
        if icone["type"] == "image/png":
            largura, altura = _lado_do_png(servido.content)
            assert f"{largura}x{altura}" == icone["sizes"], icone["src"]


# --- o comando -----------------------------------------------------------------------------------


def test_comando_demo_serve_em_127_0_0_1(monkeypatch):
    from lifeos import cli

    chamado = {}
    import uvicorn

    monkeypatch.setattr(uvicorn, "run", lambda app, **kw: chamado.update(kw))
    monkeypatch.setattr("sys.argv", ["viking", "painel", "--demo", "--porta", "8799"])
    with pytest.raises(SystemExit) as saida:
        cli.main()
    assert saida.value.code == 0
    assert (chamado["host"], chamado["port"]) == ("127.0.0.1", 8799)
