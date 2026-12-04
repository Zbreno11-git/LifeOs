"""Redação e limpeza do texto de páginas (§6 da auditoria). Unitário + adversarial: cada caso
aqui é uma forma de vazar dado ou de enganar o terminal/o modelo, testada sem rede nem navegador.
"""

import re
import sys
from pathlib import Path

import pytest
from tests import crescimento

from lifeos.browser import _redacao as r

# --- caracteres de controle ----------------------------------------------------------------


@pytest.mark.parametrize(
    "malicioso",
    [
        "\x1b[2J\x1b[31mlimpa a tela e pinta de vermelho",
        "\x9b31mCSI em C1",
        "fatura\u202egpj.exe",
        "nul\x00no meio",
        "\x07sino\x7f",
        "isolado\u2066bidi\u2069",
    ],
)
def test_controles_somem(malicioso):
    limpo = r.limpar_controles(malicioso)
    assert not any(ord(c) < 0x20 and c not in "\t\n" for c in limpo)
    assert not any(0x7F <= ord(c) <= 0x9F for c in limpo)
    assert "\u202e" not in limpo and "\u2066" not in limpo


def test_tab_e_quebra_de_linha_ficam():
    assert r.limpar_controles("a\tb\nc") == "a\tb\nc"


def test_limpar_controles_e_idempotente():
    texto = "\x1b[2Jx\u202ey"
    assert r.limpar_controles(r.limpar_controles(texto)) == r.limpar_controles(texto)


def test_vazio_e_none_passam_direto():
    assert r.limpar_controles("") == ""
    assert r.limpar_controles(None) is None
    assert r.redigir(None) is None
    assert r.redigir_url(None) is None


# --- documentos e cartão ---------------------------------------------------------------------


@pytest.mark.parametrize("cpf", ["529.982.247-25", "52998224725"])
def test_cpf_valido_e_redigido(cpf):
    assert r.redigir(f"meu cpf é {cpf}.") == "meu cpf é [CPF]."


@pytest.mark.parametrize("cnpj", ["11.222.333/0001-81", "11222333000181"])
def test_cnpj_valido_e_redigido(cnpj):
    assert r.redigir(f"CNPJ {cnpj}") == "CNPJ [CNPJ]"


@pytest.mark.parametrize(
    "inofensivo",
    [
        "529.982.247-24",  # dígito verificador errado
        "111.111.111-11",  # todos iguais passam na conta, mas não são CPF
        "11987654321",  # celular com DDD: 11 dígitos, não é CPF
        "11.222.333/0001-82",
        "1234 5678 1234 5678",  # 16 dígitos que não passam no Luhn
    ],
)
def test_numero_sem_digito_verificador_valido_fica(inofensivo):
    assert r.redigir(inofensivo) == inofensivo


@pytest.mark.parametrize(
    "cartao", ["4111 1111 1111 1111", "4111-1111-1111-1111", "4111111111111111"]
)
def test_cartao_luhn_valido_e_redigido(cartao):
    assert r.redigir(f"cartão {cartao} ok") == "cartão [cartão] ok"


# O UUID que o CI sorteou em 2026-10-09 (`7d3ca2a`): "4154-8003-04256" passa no Luhn, e o id de um
# lembrete saiu do registro como "05ba68a4-7f8d-[cartão]e8a91b7" (erros, classe 4 e 6).
UUID_DO_CI = "05ba68a4-7f8d-4154-8003-04256e8a91b7"


@pytest.mark.parametrize(
    "uuid", [UUID_DO_CI, UUID_DO_CI.upper(), "abcdef12-3456-7890-1234-411111111111"]
)
def test_uuid_fica_intacto(uuid):
    """Um UUID não carrega cartão (32 hex em 8-4-4-4-12): ele é o id de lembrete, fato, receita e
    documento no registro, e redigido não se acha de volta."""
    assert r.redigir(uuid) == uuid
    assert r.redigir(f"id {uuid}, ok") == f"id {uuid}, ok"


def test_cartao_ao_lado_de_um_uuid_continua_redigido():
    assert r.redigir(f"{UUID_DO_CI} cartão 4111111111111111") == f"{UUID_DO_CI} cartão [cartão]"
    assert r.redigir(f"4111111111111111 {UUID_DO_CI}") == f"[cartão] {UUID_DO_CI}"


def test_uuid_dentro_de_um_token_nao_parte_o_token():
    """Um UUID colado a letra ou `_` não fica de fora: partido, o token escaparia da regra dele."""
    # inventado e montado em pedaços: o literal inteiro seria um achado do gitleaks
    jwt = "eyJ" + "hbGciOiJIUzI1NiJ9." + "eyJ" + "zdWIiOiIxMjM0NTY3ODkwIn0.x" + UUID_DO_CI
    assert r.redigir(f"token {jwt} fim") == "token [token] fim"
    assert r.redigir(f"sk-{UUID_DO_CI}") == "[token]"


def test_quase_uuid_nao_escapa_da_redacao():
    """Só a forma exata fica: um cartão com hífens de 4 em 4 continua cartão."""
    assert r.redigir("x-4111-1111-1111-1111") == "x-[cartão]"
    assert r.redigir("05ba68a4-7f8d-4154-8003-04256") == "05ba68a4-7f8d-[cartão]"


def test_cnpj_que_passa_no_luhn_vira_cnpj_e_nao_cartao():
    """Este CNPJ também é Luhn-válido: se o cartão fosse aplicado antes, viraria `[cartão]`."""
    assert r._luhn("11222333003520")
    assert r.redigir("11222333003520") == "[CNPJ]"


def test_ssn():
    assert r.redigir("SSN 123-45-6789") == "SSN [SSN]"


# --- tokens e chaves -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "segredo",
    [
        "sk-or-v1-" + "a" * 40,
        "sk-" + "B" * 30,
        "ghp_" + "c" * 36,
        "github_pat_" + "d" * 50,
        "AIza" + "e" * 35,
        "xoxb-1234567890-abc",
        "AKIA" + "F" * 16,
        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N",
    ],
)
def test_tokens_conhecidos_sao_redigidos(segredo):
    assert r.redigir(f"chave: {segredo} fim") == "chave: [token] fim"


def test_bloco_de_chave_privada():
    bloco = "-----BEGIN RSA PRIVATE KEY-----\nMIIEow\nabc\n-----END RSA PRIVATE KEY-----"
    assert r.redigir(f"x {bloco} y") == "x [chave] y"


def test_email_fica_visivel():
    """Decisão do dono (2026-09-26): e-mail numa página costuma ser contato e é útil."""
    assert r.redigir("fale com contato@empresa.com") == "fale com contato@empresa.com"


def test_redigir_e_idempotente():
    texto = "cpf 529.982.247-25 cartão 4111111111111111 sk-" + "x" * 30
    uma = r.redigir(texto)
    assert r.redigir(uma) == uma


# --- URL ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("url", "esperado"),
    [
        ("https://x.com/r?token=abc", "https://x.com/r?token=[redigido]"),
        ("https://x.com/r?access_token=abc&a=1", "https://x.com/r?access_token=[redigido]&a=1"),
        (
            "https://x.com/cb#access_token=abc&t=bearer",
            "https://x.com/cb#access_token=[redigido]&t=bearer",
        ),
        ("https://x.com/r?api_key=abc", "https://x.com/r?api_key=[redigido]"),
        ("https://x.com/cb?code=abc&state=s", "https://x.com/cb?code=[redigido]&state=s"),
    ],
)
def test_parametros_sensiveis_da_url(url, esperado):
    assert r.redigir_url(url) == esperado


@pytest.mark.parametrize(
    "url",
    [
        "https://x.com/s?q=a%20b&keyword=sapatos",
        "https://x.com/doc#secao-2",
        "https://www.youtube.com/results?search_query=spider+man",
    ],
)
def test_url_sem_parametro_sensivel_volta_identica(url):
    assert r.redigir_url(url) == url


# --- texto digitado --------------------------------------------------------------------------


@pytest.mark.parametrize(
    "rotulo", ["Senha", "API key", "Código de verificação", "Card number", "PIN", "Token"]
)
def test_digitado_em_campo_sensivel_some(rotulo):
    assert r.mascarar_digitado(rotulo, "valor-secreto-123") == r.OCULTO


def test_digitado_em_campo_comum_so_e_redigido():
    assert r.mascarar_digitado("Buscar", "viagem pra sp") == "viagem pra sp"
    assert r.mascarar_digitado("Buscar", "cpf 529.982.247-25") == "cpf [CPF]"


# --- página ---------------------------------------------------------------------------------


def test_pagina_nao_muta_o_original():
    original = {
        "url": "https://x.com/?token=abc",
        "title": "CPF 529.982.247-25",
        "text": "cartão 4111111111111111",
        "fingerprint": "fp",
    }
    copia = dict(original)
    redigida = r.pagina(original)
    assert original == copia
    assert redigida["text"] == "cartão [cartão]"
    assert redigida["title"] == "CPF [CPF]"
    assert redigida["url"] == "https://x.com/?token=[redigido]"
    assert redigida["fingerprint"] == "fp"


def test_pagina_preserva_titulo_none():
    assert r.pagina({"url": "https://x.com", "title": None, "text": ""})["title"] is None


# --- domínios bloqueados (adversarial) ------------------------------------------------------

_BLOQ = ("itau.com.br", "mail.google.com")


@pytest.mark.parametrize(
    "url",
    [
        "https://itau.com.br",
        "https://www.itau.com.br/login",
        "https://ITAU.COM.BR./",
        "https://itau.com.br:443/x",
        "https://evil.com@itau.com.br/",
        "itau.com.br/conta",
        "//www.itau.com.br",
        "https://mail.google.com/mail/u/0",
    ],
)
def test_dominio_bloqueado(url):
    assert r.dominio_bloqueado(url, _BLOQ) is not None


@pytest.mark.parametrize(
    "url",
    [
        "https://notitau.com.br",
        "https://itau.com.br.evil.com",
        "https://itau.com.br@evil.com/",
        "https://google.com",
        "https://example.com/?next=https://itau.com.br",
        "",
        "http://[::1",
    ],
)
def test_dominio_nao_bloqueado(url):
    assert r.dominio_bloqueado(url, _BLOQ) is None


# Disfarces medidos em 2026-09-28 (revisão do roteiro): um endereço embrulhado ou escrito de um
# jeito que o Chrome canoniza para o banco passava pelo `urlsplit`. A regra de host é a da
# especificação de URL que o Chrome segue (WHATWG); não medido no Chrome. Caracteres especiais por
# `chr`, nunca como escape no código-fonte (docs/erros.md, classe 5).
_BARRA_INVERTIDA = chr(92)
_LARGURA_DUPLA = "".join(chr(0xFF00 + ord(c) - 0x20) for c in "itau")


@pytest.mark.parametrize(
    "url",
    [
        "view-source:https://itau.com.br/",
        "VIEW-SOURCE:https://www.itau.com.br/",
        "view-source:view-source:https://itau.com.br/",
        "blob:https://itau.com.br/1f0c-uuid",
        "filesystem:https://itau.com.br/temporary/x",
        "view-source:blob:https://itau.com.br/x",
        "https:itau.com.br",
        "https:/itau.com.br/conta",
        f"https:{_BARRA_INVERTIDA * 2}itau.com.br{_BARRA_INVERTIDA}x",
        f"https://www.itau.com.br{_BARRA_INVERTIDA}x",
        "https://%69tau.com.br/",
        "https://itau%2Ecom%2Ebr/",
        f"https://{_LARGURA_DUPLA}.com.br",
        f"https://it{chr(0xAD)}au.com.br",
        f"https://it{chr(0x200B)}au.com.br",
        f"https://itau{chr(0x3002)}com{chr(0x3002)}br",
        f"https://itau{chr(0xFF0E)}com.br",
        " https://itau.com.br",
        "\thttps://itau.com.br",
        "HTTPS://Mail.Google.COM/mail",
    ],
)
def test_dominio_disfarcado_bloqueado(url):
    assert r.dominio_bloqueado(url, _BLOQ) is not None


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/view-source:https://itau.com.br",
        "https://example.com/?u=blob:https://itau.com.br/x",
        "data:text/html,itau.com.br",
        "about:blank",
        "view-source:https://example.com/",
        "blob:https://example.com/uuid",
        "https://evil.com%40itau.com.br/",
        "https://%6eotitau.com.br/",
        f"https://example.com{_BARRA_INVERTIDA}itau.com.br",
    ],
)
def test_vizinho_legitimo_de_disfarce_nao_bloqueado(url):
    assert r.dominio_bloqueado(url, _BLOQ) is None


# Endereço local (D83): o Jev, guiado pelo modelo, chegava ao painel do PC (8770), ao HA (8124), à
# ponte (8765) e à porta de depuração do Chrome. As formas antigas do IPv4 são as que o Chrome lê
# (WHATWG); não medido no Chrome. Endereços de exemplo, nunca da casa do dono.
@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1:8770/",
        "http://127.0.0.1:8770/acao/casa",
        "127.0.0.1:8124/api/states",
        "http://localhost:8770",
        "http://LOCALHOST./",
        "http://painel.localhost/",
        "http://[::1]:8770/",
        "http://[::ffff:127.0.0.1]/",
        "http://[::ffff:7f00:1]/",
        "http://0.0.0.0:8770/",
        "http://0/",
        "http://127.1/",
        "http://2130706433/",
        "http://0x7f000001/",
        "http://0x7f.1/",
        "http://0177.0.0.1/",
        "http://127.000.000.001/",
        "http://%31%32%37.0.0.1/",
        f"http://127{chr(0x3002)}0{chr(0x3002)}0{chr(0x3002)}1/",
        "view-source:http://127.0.0.1:8770/",
        "http://192.168.0.1/",
        "http://10.0.0.1/",
        "http://172.16.5.4/",
        "http://169.254.169.254/latest/meta-data",
        "http://100.64.0.1/",
        "http://[::ffff:100.64.0.1]/",
        "http://[::7f00:1]/",  # o IPv4 "compatível", obsoleto (a revisão da D83)
        "http://[64:ff9b::7f00:1]/",  # o NAT64
        "http://[64:ff9b::c0a8:101]/",
        "http://[fec0::1]/",  # site-local, obsoleto
        "http://[fd00::1]/",
        "http://[fe80::1]/",
        "http://evil.com@127.0.0.1:8770/",
    ],
)
def test_endereco_local_bloqueado(url):
    assert r.dominio_bloqueado(url, ()) == "(endereço local)"


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/",
        "https://example.com/?next=http://127.0.0.1:8770/",
        "https://127.0.0.1.example.com/",
        "https://localhost.example.com/",
        "https://notlocalhost/",
        "http://8.8.8.8/",
        "http://93.184.216.34/",
        "http://[2001:4860:4860::8888]/",
        "http://[::ffff:8.8.8.8]/",
        "http://[64:ff9b::808:808]/",  # o NAT64 de um IP da internet
        "http://[::808:808]/",
        "http://1.2.3.4.5/",
        "http://127.0.0.1_/",
        "http://+127.0.0.1/",
        "data:text/html,http://127.0.0.1:8770/",
        "about:blank",
    ],
)
def test_endereco_da_internet_nao_e_local(url):
    assert r.dominio_bloqueado(url, ()) is None


@pytest.mark.parametrize(
    ("host", "esperado"),
    [
        ("127.1", "127.0.0.1"),
        ("2130706433", "127.0.0.1"),
        ("0x7f.1", "127.0.0.1"),
        ("0177.0.0.1", "127.0.0.1"),
        ("10.1", "10.0.0.1"),
        ("192.168.257", "192.168.1.1"),
        ("0x", "0.0.0.0"),
        ("256.1", None),
        ("1.2.3.256", None),
        ("4294967296", None),
        ("08.1", None),
        ("1_0.0.0.1", None),
        ("example", None),
        ("", None),
    ],
)
def test_ipv4_antigo_como_o_chrome_le(host, esperado):
    ip = r._ipv4_antigo(host)
    assert (str(ip) if ip is not None else None) == esperado


def test_endereco_local_vale_tambem_a_cada_passo():
    """O mesmo `dominio_bloqueado` é o do início (`jev_runner`) e o de cada passo
    (`_jev_subprocess._checar`): um link no meio da tarefa que leva ao painel para ali."""
    import inspect

    from lifeos.browser import _jev_subprocess, jev_runner

    assert "_redacao.dominio_bloqueado(" in inspect.getsource(_jev_subprocess.instalar_protecao)
    assert "_redacao.dominio_bloqueado(url" in inspect.getsource(jev_runner)


def test_desembrulho_tem_fim():
    """Mil camadas de `view-source:` não travam nem estouram a pilha: além do teto, bloqueia."""
    url = "view-source:" * 1000 + "https://example.com/"
    assert r.dominio_bloqueado(url, _BLOQ) is not None


@pytest.mark.parametrize(
    "url",
    [
        "https://example.com/",
        "http://example.com/",
        "HTTPS://example.com",
        "data:text/html,<p>oi</p>",
        "about:blank",
        "example.com/x",
    ],
)
def test_esquema_do_endereco_inicial_permitido(url):
    assert r.esquema_permitido(url)


@pytest.mark.parametrize(
    "url",
    [
        "file:///etc/hosts",
        "FILE:///Users/x/.env",
        "chrome://settings",
        "javascript:alert(1)",
        "view-source:https://example.com/",
        "blob:https://example.com/x",
        "filesystem:https://example.com/x",
        "about:config",
        "ftp://example.com/",
        "",
    ],
)
def test_esquema_do_endereco_inicial_recusado(url):
    assert not r.esquema_permitido(url)


# --- robustez -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("pedaco", "vezes"),
    [("1-", 25_000), ("-----BEGIN PRIVATE KEY-----\n", 1_250), ("9", 50_000)],
    ids=["traços", "chave privada", "dígitos"],
)
def test_texto_gigante_nao_explode(pedaco, vezes):
    """Detector de custo quadrático (ReDoS), não benchmark: mede o crescimento, não os segundos
    (`tests/crescimento.py`; o limite fixo de 2 s caiu no Mac do dono em 2026-10-08)."""

    def executar(k):
        gigante = pedaco * (vezes * k)
        return lambda: (r.redigir(gigante), r.limpar_controles(gigante))

    crescimento.cresce_linear(executar)


def test_redacao_so_usa_stdlib():
    """Roda dentro do ambiente do Jev, onde `lifeos` não existe."""
    fonte = Path(r.__file__).read_text()
    assert re.findall(r"^\s*(?:from|import)\s+lifeos", fonte, re.MULTILINE) == []
    modulos = re.findall(r"^\s*(?:from|import)\s+([a-zA-Z_][\w]*)", fonte, re.MULTILINE)
    assert set(modulos) <= set(sys.stdlib_module_names)
