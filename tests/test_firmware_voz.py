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
