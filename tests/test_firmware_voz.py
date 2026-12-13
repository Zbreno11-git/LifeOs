"""O firmware do aparelho (`firmware/viking-voz/src/main.cpp`) contra os tetos do Python (H1, D70).

O teto da gravação mora no C++ e o do WAV na ponte e no motor: nada os ligava. No E2E de
2026-11-22 o teto subiu de 15 para 30 s (o ditado de um endereço era cortado sem aviso); se um
dia subir além do que o motor aceita, toda fala longa voltaria 413 e nenhum teste diria. Este teste
lê as constantes do firmware e confere o WAV que ele monta contra `voz.MAX_WAV` e o da ponte.
"""

import re
from pathlib import Path

from lifeos.assistant import voz
from lifeos.casa import servidor

FIRMWARE = Path(__file__).resolve().parents[1] / "firmware" / "viking-voz" / "src" / "main.cpp"
CABECALHO_WAV = 44  # o `montarWav`: RIFF + fmt + data


def _constante(nome: str) -> int:
    achados = re.findall(rf"constexpr \w+ {nome} = (\d+);", FIRMWARE.read_text())
    assert len(achados) == 1, f"{nome}: {achados}"
    return int(achados[0])


def test_a_gravacao_mais_longa_do_firmware_cabe_no_motor_e_na_ponte():
    taxa, segundos = _constante("TAXA"), _constante("MAX_GRAVACAO_S")
    maior_wav = CABECALHO_WAV + taxa * segundos * 2  # 16 bits, mono
    assert taxa == voz.TAXA_DE_ENTRADA
    assert maior_wav <= voz.MAX_WAV
    assert maior_wav <= servidor.MAX_WAV


def test_o_aviso_do_fim_da_gravacao_vem_antes_do_fim():
    assert 0 < _constante("AVISO_S") < _constante("MAX_GRAVACAO_S")


def test_a_fala_aberta_pela_palavra_tem_o_teto_do_dono_e_cabe_na_ponte():
    """V3 (D89): com música o silêncio não chega, e o dono escolheu 15 s; o botão segue com 30."""
    segundos = _constante("MAX_PALAVRA_S")
    assert segundos == 15
    assert segundos <= _constante("MAX_GRAVACAO_S")
    assert CABECALHO_WAV + _constante("TAXA") * segundos * 2 <= servidor.MAX_WAV


def test_o_bipe_de_ouvi_sozinho_nao_conta_como_fala():
    """O microfone ouve o bipe da ponte: a fala só começa com mais som do que ele (e folga)."""
    from lifeos.casa import palavra

    assert _constante("FIM_FALA_MS") >= 2 * palavra.BIPE_S * 1000
    assert _constante("FIM_NINGUEM_MS") > _constante("FIM_FALA_MS")
    assert 0 < _constante("FIM_SILENCIO_MS") < _constante("FIM_NINGUEM_MS")


def test_so_o_som_depois_do_bipe_comeca_a_fala():
    """C5 da V3 (2026-12-12): antes do bipe, a cauda da palavra e o bipe somavam 256 a 512 ms, e um
    "Hey Viking" sem nada depois ia ao Viking. O som só conta dentro do `if (bipeTocou)`, e é o único
    lugar que soma `somMs` (lido do código: o C++ não roda aqui; a placa se confere na bancada)."""
    fonte = FIRMWARE.read_text()
    assert fonte.count("somMs += BLOCO_MS;") == 1
    bloco = re.search(r"if \(bipeTocou\) \{\n\s*somMs \+= BLOCO_MS;\n\s*if \(somMs >= ", fonte)
    assert bloco is not None


# --- H2r (D93): o registro das quase-ativações -------------------------------------------------

ESCUTA_H = FIRMWARE.with_name("escuta.h")


def _da_escuta(nome: str) -> int:
    achados = re.findall(rf"constexpr \w+ {nome} = (\d+);", ESCUTA_H.read_text())
    assert len(achados) == 1, f"{nome}: {achados}"
    return int(achados[0])


def _funcao(nome: str) -> str:
    """O corpo de uma função do `main.cpp` (até a chave que fecha na coluna 0)."""
    fonte = FIRMWARE.read_text()
    inicio = re.search(rf"^\S[^\n]*[ *]{nome}\([^)]*\) \{{\n", fonte, re.MULTILINE)
    assert inicio is not None, nome
    fim = fonte.index("\n}\n", inicio.end())
    return fonte[inicio.end() : fim]


def test_o_clipe_do_anel_cabe_na_regua_da_ponte():
    from lifeos.casa import registro

    taxa, bloco, anel = _constante("TAXA"), _constante("BLOCO"), _constante("ANEL_BLOCOS")
    assert taxa == registro.TAXA
    segundos = anel * bloco / taxa
    assert registro.MIN_CLIPE_S <= segundos <= registro.MAX_CLIPE_S
    assert CABECALHO_WAV + anel * bloco * 2 <= registro.MAX_CLIPE
    assert anel >= _constante("PRE_BLOCOS")  # a fala da palavra sai do fim do anel


def test_o_clipe_tem_2s_antes_e_1s_depois():
    taxa, bloco = _constante("TAXA"), _constante("BLOCO")
    depois = _constante("DEPOIS_BLOCOS") * bloco / taxa
    antes = (_constante("ANEL_BLOCOS") - _constante("DEPOIS_BLOCOS")) * bloco / taxa
    assert 0.95 <= depois <= 1.05
    assert 1.95 <= antes <= 2.05
    assert "constexpr int ANTES_BLOCOS = ANEL_BLOCOS - DEPOIS_BLOCOS;" in FIRMWARE.read_text()


def test_o_registro_padrao_e_0_5_e_nunca_passa_do_menor_limiar():
    assert _da_escuta("ESCUTA_REGISTRO_PADRAO") == 500  # D93: a média passou de 0,5
    assert _da_escuta("ESCUTA_REGISTRO_MIN") < _da_escuta("ESCUTA_REGISTRO_PADRAO")
    assert _da_escuta("ESCUTA_REGISTRO_PADRAO") <= _da_escuta("ESCUTA_LIMIAR_MIN")


def test_as_horas_ouvindo_vao_a_cada_minuto_no_maximo():
    """D93 (6): num reinício da placa perde-se no máximo o último envio."""
    assert 0 < _constante("OUVINDO_A_CADA_MS") <= 60_000


def test_toda_rota_que_a_placa_chama_existe_na_ponte():
    from lifeos.casa import servidor

    fonte = FIRMWARE.read_text()
    chamadas = set(re.findall(r'pedirPonte\((?:\w+, )?"(/[a-z]+)', fonte))
    chamadas |= {m.split("?")[0] for m in re.findall(r'"(/[a-z]+\?)[a-z=%&_]+"', fonte)}
    assert {"/quase", "/ouvindo", "/acordou", "/falar", "/toque", "/estado", "/saude"} <= chamadas
    assert chamadas <= {rota.path for rota in servidor.ROTAS}


def test_a_query_do_clipe_e_a_que_a_ponte_le():
    from lifeos.casa import registro

    (formato,) = re.findall(r'"/quase\?([^"]+)"', FIRMWARE.read_text())
    nomes = {par.split("=")[0] for par in formato.split("&")}
    assert set(registro.ler_quase.__code__.co_consts) >= nomes  # os seis nomes da ponte
    params = {nome: "0" for nome in nomes} | {"desfecho": "nenhum"}
    assert registro.ler_quase(params).desfecho == "nenhum"


def test_os_desfechos_da_placa_sao_a_lista_fechada_da_ponte():
    from lifeos.casa import registro

    da_palavra = set(re.findall(r'return "([a-z0-9_]+)";', _funcao("desfechoDaPalavra")))
    fonte = FIRMWARE.read_text()
    avulsos = set(re.findall(r'registrarAtivacao\([^;]*"([a-z]+)"\);', fonte))
    avulsos |= set(re.findall(r'fecharNaFila\([^;]*"([a-z]+)", \w+\);', fonte))
    assert avulsos == {"ignorada", "nenhum"}
    assert da_palavra | avulsos == set(registro.DESFECHOS)


def test_a_placa_tira_da_fila_so_o_que_a_ponte_disse_que_chegou():
    from lifeos.casa import registro

    corpo = _funcao("tarefaDoRegistro")
    (linha,) = re.findall(r"bool chegou = ([^;]+);", corpo)
    assert set(re.findall(r'"([a-z_]+)"', linha)) == {
        registro.GUARDADO,
        registro.SEM_CLIPE,
        registro.DESLIGADO,
    }


def test_o_registro_nunca_disputa_a_rede_com_uma_palavra_ou_o_botao():
    """Nunca três TLS juntos: a tarefa não começa com `atendendo`, e o cliente principal espera a
    entrega que estiver no meio (lido do código: a placa se confere na bancada, C3)."""
    corpo = _funcao("tarefaDoRegistro")
    assert corpo.count("if (atendendo) continue;") == 1
    assert corpo.index("registroEnviando = true;") < corpo.index("if (atendendo) {")
    assert "clienteDoRegistro" in corpo and "cliente," not in corpo
    principal = re.search(
        r"String pedirPonte\(const char \*rota, const uint8_t \*corpo, size_t tamanho\) \{\n"
        r"(.*?)\n\}\n",
        FIRMWARE.read_text(),
        re.DOTALL,
    )
    assert principal is not None and "while (registroEnviando" in principal.group(1)
    fonte = FIRMWARE.read_text()
    assert fonte.count("Atendendo emCurso;") == 2  # a palavra e o botão


def test_os_segundos_ouvidos_nao_estouram_em_49_dias():
    # a revisão da H2r: `blocosOuvidos * BLOCO_MS` em 32 bits estoura em 2^32 ms (~49,7 dias ligada),
    # e a ponte pararia de somar as horas daquele boot (`max(0, s - anterior)`)
    fonte = FIRMWARE.read_text()
    moldes = re.findall(r"(\(\w+\))?blocosOuvidos \* BLOCO_MS", fonte)
    assert moldes == ["(uint64_t)", "(uint64_t)"]  # o /ouvindo e o /acordou
