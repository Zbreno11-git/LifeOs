"""Redação e limpeza de texto vindo de páginas — SÓ stdlib.

Importado dos dois lados da fronteira do subprocesso: por `_jev_subprocess.py` (dentro do
ambiente do Jev, como módulo irmão, antes de o texto da página ir ao OpenRouter) e pelo Viking
(`jev_runner`, antes de ir ao Gemini/terminal). Por isso não pode importar `lifeos` nem nada fora
da stdlib — é a única cópia da regra, e os dois lados precisam dela.
"""

import ipaddress
import re
import unicodedata
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

# C0 menos \t e \n, DEL, C1, e os controles bidi que reordenam o que o terminal mostra.
_CONTROLES = dict.fromkeys(
    [
        *range(0x09),
        *range(0x0B, 0x20),
        0x7F,
        *range(0x80, 0xA0),
        *range(0x202A, 0x202F),
        *range(0x2066, 0x206A),
    ]
)

# Tamanho do bloco de chave privada é limitado de propósito: `.*?` com DOTALL faria cada `BEGIN`
# sem `END` varrer o resto do texto — custo quadrático com uma página cheia deles.
_TOKENS = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----.{0,5000}?-----END [A-Z ]*PRIVATE KEY-----"
    r"|\bsk-[A-Za-z0-9_-]{20,}"
    r"|\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}"
    r"|\bgithub_pat_[A-Za-z0-9_]{40,}"
    r"|\bAIza[0-9A-Za-z_-]{35}"
    r"|\bxox[abprs]-[A-Za-z0-9-]{10,}"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}",
    re.DOTALL,
)
_CNPJ = re.compile(r"(?<!\d)\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}(?!\d)")
_CPF = re.compile(r"(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)")
_CARTAO = re.compile(r"(?<!\d)\d(?:[ -]?\d){12,18}(?!\d)")
_SSN = re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)")
# Um UUID (8-4-4-4-12 hex) é id nosso (lembrete, fato, receita, documento), nunca cartão: 32 hex não
# cabem num cartão de até 19 dígitos. Sem isto, "4154-8003-04256" dentro de um id passava no Luhn
# e o registro guardava "05ba68a4-7f8d-[cartão]e8a91b7" (o CI de 2026-10-09). Só a forma exata e
# solta: colado a letra, `_` ou hífen, pode ser o meio de um token, e partir o token o deixaria passar.
_UUID = re.compile(
    r"(?<![\w-])[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
    r"(?![\w-])"
)
_NAO_DIGITO = re.compile(r"\D")

_PARAM_SENSIVEL = re.compile(
    r"^(?:.*token|.*key|.*secret|code|api_?key|senha|password|passwd|pwd|sig|signature"
    r"|auth.*|.*session.*)$",
    re.IGNORECASE,
)
_CAMPO_SENSIVEL = re.compile(
    r"senha|password|passcode|passwd|token|otp|2fa|mfa|cvv|cvc|cart[aã]o|card|\bpin\b|secret"
    r"|segredo|c[oó]digo|code|verifica|api.?key|chave",
    re.IGNORECASE,
)
OCULTO = "[digitado — oculto]"


def limpar_controles(texto):
    """Remove caracteres de controle que um terminal interpretaria (cor, limpar tela, reordenar
    texto). `\\t` e `\\n` ficam: são estrutura legítima do texto da página."""
    return texto.translate(_CONTROLES) if texto else texto


def _luhn(digitos):
    total = 0
    for i, c in enumerate(reversed(digitos)):
        n = int(c)
        if i % 2:
            n = n * 2 - 9 if n > 4 else n * 2
        total += n
    return total % 10 == 0


def _cpf_valido(d):
    if len(d) != 11 or d == d[0] * 11:
        return False
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if soma * 10 % 11 % 10 != int(d[n]):
            return False
    return True


def _cnpj_valido(d):
    if len(d) != 14 or d == d[0] * 14:
        return False
    pesos = (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    for n in (12, 13):
        soma = sum(int(d[i]) * pesos[i + 13 - n] for i in range(n))
        resto = soma % 11
        if (0 if resto < 2 else 11 - resto) != int(d[n]):
            return False
    return True


def _cartao_valido(d):
    return 13 <= len(d) <= 19 and _luhn(d)


def _se_valido(valido, marca):
    """Troca o trecho por `marca` só se o dígito verificador bater — é isso que impede um
    telefone de 11 dígitos de virar "CPF"."""

    def trocar(m):
        return marca if valido(_NAO_DIGITO.sub("", m.group())) else m.group()

    return trocar


def redigir(texto):
    """Apaga tokens/chaves, CNPJ, CPF, cartão e SSN. A ordem importa: um CNPJ sem pontuação tem
    14 dígitos e poderia passar no Luhn como cartão se o cartão viesse antes. E-mails ficam
    visíveis (decisão do dono, 2026-09-26)."""
    if not texto:
        return texto
    # O UUID fica de fora: cada pedaço entre dois UUIDs é redigido sozinho.
    pedacos = _UUID.split(texto)
    if len(pedacos) > 1:
        uuids = _UUID.findall(texto)
        return "".join(
            _redigir(p) + (uuids[i] if i < len(uuids) else "") for i, p in enumerate(pedacos)
        )
    return _redigir(texto)


def _redigir(texto):
    if not texto:
        return texto
    texto = _TOKENS.sub(lambda m: "[chave]" if m.group().startswith("-----") else "[token]", texto)
    texto = _CNPJ.sub(_se_valido(_cnpj_valido, "[CNPJ]"), texto)
    texto = _CPF.sub(_se_valido(_cpf_valido, "[CPF]"), texto)
    texto = _CARTAO.sub(_se_valido(_cartao_valido, "[cartão]"), texto)
    return _SSN.sub("[SSN]", texto)


def _limpar_parametros(parte):
    pares = parse_qsl(parte, keep_blank_values=True)
    if not any(_PARAM_SENSIVEL.match(chave) for chave, _ in pares):
        return parte
    return urlencode(
        [(k, "[redigido]" if _PARAM_SENSIVEL.match(k) else v) for k, v in pares], safe="[]"
    )


def redigir_url(url):
    """Troca o valor de parâmetros sensíveis (token, key, code, senha...) na query e no
    fragmento — `#access_token=` é onde o OAuth implícito entrega o token. Sem parâmetro sensível,
    a URL volta intocada (re-serializar mudaria `%20` para `+` sem necessidade)."""
    if not url:
        return url
    try:
        partes = urlsplit(url)
    except ValueError:
        return redigir(url)
    query = _limpar_parametros(partes.query)
    fragmento = _limpar_parametros(partes.fragment)
    if query == partes.query and fragmento == partes.fragment:
        return url
    return urlunsplit(partes._replace(query=query, fragment=fragmento))


def mascarar_digitado(rotulo, texto):
    """O que o executor digitou num campo cujo rótulo parece sensível (senha, token, código 2FA,
    cartão...) some por inteiro; nos demais campos, só a redação normal."""
    if not texto:
        return texto
    if rotulo and _CAMPO_SENSIVEL.search(rotulo):
        return OCULTO
    return redigir(texto)


# As marcas que `redigir` escreve, na ordem em que o texto para o dono as lista.
_MARCAS = {
    "[token]": "token",
    "[chave]": "chave",
    "[CNPJ]": "CNPJ",
    "[CPF]": "CPF",
    "[cartão]": "cartão",
    "[SSN]": "SSN",
}
TIPOS_ESCONDIDOS = tuple(_MARCAS.values())


def escondidos(original, redigida):
    """Quantos de cada tipo a redação trocou no texto e no título de uma página (Sessão 8b): a
    diferença entre as marcas depois e antes, porque a página pode já ter escrito `[CPF]`. É a
    prova de que o modelo não viu o dado, que a saída não dá: ela é redigida de novo na volta."""
    contagem = {}
    for campo in ("text", "title"):
        antes = str((original or {}).get(campo) or "")
        depois = str((redigida or {}).get(campo) or "")
        for marca, tipo in _MARCAS.items():
            trocados = depois.count(marca) - antes.count(marca)
            if trocados > 0:
                contagem[tipo] = contagem.get(tipo, 0) + trocados
    return contagem


def pagina(page):
    """Cópia rasa da página com texto, título e URL redigidos. Nunca muta o original: o Jev usa
    esse dict (fingerprint) para conferir se a página ainda é a mesma antes de clicar."""
    return {
        **page,
        "text": redigir(page.get("text")),
        "title": redigir(page.get("title")),
        "url": redigir_url(page.get("url")),
    }


# O host como o Chrome o entende (regra de URL da WHATWG, que o Chrome segue; não medido no
# Chrome, 2026-09-28). Sem isto, um endereço embrulhado (`view-source:https://banco/`) ou escrito
# de outro jeito (`https:banco`, `https:\\banco`, `%69tau`, letras de largura dupla, hífen
# invisível) passava pelo bloqueio e abria o banco com os cookies do dono.
_ESQUEMA = re.compile(r"([A-Za-z][A-Za-z0-9+.-]*):")
_EMBRULHOS = frozenset({"view-source", "blob", "filesystem"})  # o endereço de dentro é o que abre
_ESPECIAIS = frozenset(
    {"http", "https", "ws", "wss", "ftp", "file"}
)  # "\\" vale "/"; barras opcionais
_MAX_CAMADAS = 8
_C0_OU_ESPACO = "".join(chr(c) for c in range(0x21))
_PONTOS = {chr(0x3002): "."}  # o ponto ideográfico; os de largura total o NFKC já converte
_EMBRULHADO_DEMAIS = "(endereço embrulhado demais)"


def _limpo(url):
    """Como o navegador lê o texto: sem C0/espaço nas pontas e sem tab/quebra de linha no meio."""
    url = str(url or "").strip(_C0_OU_ESPACO)
    return url.replace("\t", "").replace("\n", "").replace("\r", "")


def _desembrulhar(url):
    """O endereço de dentro de `view-source:`/`blob:`/`filesystem:` (em laço); `None` se há
    camadas demais."""
    for _ in range(_MAX_CAMADAS + 1):
        achado = _ESQUEMA.match(url)
        if not achado or achado.group(1).lower() not in _EMBRULHOS:
            return url
        url = url[achado.end() :].strip(_C0_OU_ESPACO)
    return None


def _canonico(host):
    host = unicodedata.normalize("NFKC", unquote(host, errors="replace")).casefold()
    host = "".join(
        _PONTOS.get(c, c) for c in host if c != chr(0x34F) and unicodedata.category(c) != "Cf"
    )
    return host.rstrip(".")


def _host(url):
    """O host canônico; `None` se o endereço está embrulhado além do teto."""
    url = _desembrulhar(_limpo(url))
    if url is None:
        return None
    achado = _ESQUEMA.match(url)
    if achado and achado.group(1).lower() in _ESPECIAIS:
        resto = url[achado.end() :].replace("\\", "/").lstrip("/")
        url = f"{achado.group(1).lower()}://{resto}"
    try:
        partes = urlsplit(url)
        if not partes.scheme and not url.startswith("//"):
            # "itau.com.br/x" sem esquema: sem isso o host sai vazio e o bloqueio é contornado.
            partes = urlsplit("//" + url.replace("\\", "/"))
        return _canonico(partes.hostname or "")
    except ValueError:
        return ""


def esquema_permitido(url):
    """O endereço INICIAL de uma tarefa só pode ser web (`http`/`https`, ou sem esquema), `data:`
    (as páginas de teste e a D38 usam) ou `about:blank`. `file:` levaria um arquivo do Mac ao
    OpenRouter e ao Gemini; `view-source:` e afins abrem o de dentro com os cookies do dono."""
    url = _limpo(url)
    if not url:
        return False
    achado = _ESQUEMA.match(url)
    if not achado:
        return True
    esquema = achado.group(1).lower()
    if esquema == "about":
        return url[achado.end() :].strip().lower() == "blank"
    if esquema not in {"http", "https", "data"}:
        return False
    try:
        urlsplit(url)
    except ValueError:
        return False
    return True


# Endereço local (D83, 2026-12-04): o navegador do Viking é guiado pelo modelo, e uma página com
# injeção o levaria ao painel do PC (127.0.0.1:8770, que entrega a página com a ficha e clicaria
# como o dono), ao HA (8124), à ponte da voz (8765), à própria porta de depuração do Chrome ou ao
# roteador. Um `fetch` de uma página de fora não alcança isso (a `Origin` é outra); o agente
# navegando até lá, sim. Nenhuma lista libera: abrir um endereço local é uma mudança de código.
_LOCAL = "(endereço local)"
_CGNAT = ipaddress.ip_network("100.64.0.0/10")  # a rede compartilhada (Tailscale também usa)
_NAT64 = ipaddress.ip_network("64:ff9b::/96")
# As partes de um IPv4 escrito do jeito antigo, que o Chrome aceita (WHATWG): decimal, octal com
# `0` na frente, ou hexadecimal com `0x`. Regex, não `int()`: o `int` aceita `_`, `+` e espaço.
_PARTE_DECIMAL = re.compile(r"[0-9]+")
_PARTE_OCTAL = re.compile(r"0[0-7]+")
_PARTE_HEX = re.compile(r"0[xX][0-9a-fA-F]*")


def _numero_da_parte(parte):
    if _PARTE_HEX.fullmatch(parte):
        return int(parte[2:] or "0", 16)
    if _PARTE_OCTAL.fullmatch(parte):
        return int(parte, 8)
    if _PARTE_DECIMAL.fullmatch(parte) and not (len(parte) > 1 and parte[0] == "0"):
        return int(parte, 10)
    return None


def _ipv4_antigo(host):
    """`127.1`, `2130706433`, `0x7f.1`, `0177.0.0.1`: o IPv4 que o Chrome lê nessas formas, ou
    `None` se o host não é um IPv4 escrito assim. A última parte cobre os bytes que faltam."""
    partes = host.split(".")
    if not 1 <= len(partes) <= 4:
        return None
    numeros = [_numero_da_parte(p) for p in partes]
    if any(n is None for n in numeros):
        return None
    *inicio, ultimo = numeros
    if any(n > 255 for n in inicio) or ultimo >= 256 ** (5 - len(numeros)):
        return None
    valor = ultimo
    for posicao, n in enumerate(inicio):
        valor += n << (8 * (3 - posicao))
    return ipaddress.IPv4Address(valor)


def endereco_local(host):
    """O host canônico é este computador, a rede de casa ou outro endereço que não é da internet:
    `localhost` e `*.localhost`, e IP de loopback, privado, link-local, não especificado ou da rede
    compartilhada (também um IPv4 dentro de um IPv6)."""
    if host == "localhost" or host.endswith(".localhost"):
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = _ipv4_antigo(host)
    if ip is None:
        return False
    if isinstance(ip, ipaddress.IPv6Address):
        if ip.is_site_local:  # fec0::/10, obsoleto mas da rede de dentro
            return True
        if ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        elif ip in _NAT64 or 1 < int(ip) < 2**32:
            # o do NAT64 (`64:ff9b::/96`) e o IPv4 "compatível" (`::7f00:1`, obsoleto) levam o IPv4
            # nos 32 bits de baixo; `::` e `::1` ficam como estão (não especificado e loopback)
            ip = ipaddress.IPv4Address(int(ip) & 0xFFFFFFFF)
    return (
        ip.is_loopback
        or ip.is_private
        or ip.is_link_local
        or ip.is_unspecified
        or (isinstance(ip, ipaddress.IPv4Address) and ip in _CGNAT)
    )


def dominio_bloqueado(url, bloqueados):
    """Devolve o domínio bloqueado que `url` atinge, ou None. Casa o domínio exato ou qualquer
    subdomínio dele — nunca um sufixo solto (`notitau.com.br` não é `itau.com.br`). Um endereço
    embrulhado além do teto é bloqueado sem olhar o host, e um endereço local (D83) sempre."""
    host = _host(url or "")
    if host is None:
        return _EMBRULHADO_DEMAIS
    if not host:
        return None
    if endereco_local(host):
        return _LOCAL
    for dominio in bloqueados:
        if host == dominio or host.endswith("." + dominio):
            return dominio
    return None
