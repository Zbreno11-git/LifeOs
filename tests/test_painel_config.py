"""A pasta do painel (D77, P2; D79): 700/600 ou recusa, e só uma lista fechada de aparelhos.

O token guardado ali é o do usuário do dono no HA e vale como administrador: outro usuário do PC que
lesse o arquivo mandaria na casa. Por isso a pasta aberta é recusada, e o token nunca aparece num
`repr` nem numa mensagem de erro.
"""

from __future__ import annotations

import json
import os
import stat

import pytest

from lifeos.painel import config

MARCA = "marca-falsa-do-ha"
BOM = {
    "ha_url": "http://127.0.0.1:8124/",
    "ha_token": MARCA,
    "entidades": [{"id": "light.sala", "nome": "Luz da sala"}, {"id": "switch.aquecedor"}],
    "ponte_url": "https://ponte.exemplo:8765",
    "ponte_certificado": "~/cert.pem",
}


def pasta_com(tmp_path, dados=BOM, *, modo_pasta=0o700, modo_arquivo=0o600):
    base = tmp_path / "viking-painel"
    base.mkdir()
    arquivo = base / config.ARQUIVO
    arquivo.write_text(json.dumps(dados))
    os.chmod(arquivo, modo_arquivo)
    os.chmod(base, modo_pasta)
    return base


def test_carrega_o_que_foi_gravado_fechado(tmp_path):
    cfg = config.carregar(pasta_com(tmp_path))
    assert cfg.ha_url == "http://127.0.0.1:8124"  # sem a barra do fim
    assert cfg.ha_token == MARCA
    assert cfg.entidades == (
        config.Entidade("light.sala", "Luz da sala"),
        config.Entidade("switch.aquecedor", "switch.aquecedor"),  # sem nome: o id
    )
    assert cfg.interruptor == "input_boolean.viking_voz"
    assert cfg.ponte_url == "https://ponte.exemplo:8765"
    assert cfg.ponte_certificado == os.path.expanduser("~/cert.pem")


@pytest.mark.parametrize(
    ("modo_pasta", "modo_arquivo"),
    [(0o755, 0o600), (0o710, 0o600), (0o700, 0o644), (0o700, 0o640), (0o700, 0o604)],
)
def test_pasta_ou_arquivo_abertos_sao_recusados(tmp_path, modo_pasta, modo_arquivo):
    base = pasta_com(tmp_path, modo_pasta=modo_pasta, modo_arquivo=modo_arquivo)
    with pytest.raises(config.ConfigInsegura) as erro:
        config.carregar(base)
    assert "chmod" in str(erro.value)
    assert MARCA not in str(erro.value)


def test_sem_arquivo_diz_o_comando(tmp_path):
    with pytest.raises(config.SemConfig) as erro:
        config.carregar(tmp_path / "nao-existe")
    assert "viking painel --preparar" in str(erro.value)


@pytest.mark.parametrize(
    "ident",
    [
        "light.sala/../../config",
        "light.sala?x=1",
        "light.Sala",
        "light.sala ",
        "light",
        "light.a.b",
        "lock.porta",  # um domínio que o painel não mostra
        "script.abrir_portao",
        "",
        None,
        7,
    ],
)
def test_id_fora_do_formato_ou_do_dominio_e_recusado(tmp_path, ident):
    assert config.id_valido(ident) is False
    dados = {**BOM, "entidades": [{"id": ident, "nome": "x"}]}
    with pytest.raises(config.ConfigInsegura) as erro:
        config.carregar(pasta_com(tmp_path, dados))
    assert MARCA not in str(erro.value)


@pytest.mark.parametrize(
    "mudar",
    [
        {"ha_token": ""},
        {"ha_token": None},
        {"ha_url": ""},
        {"ha_url": "ftp://casa"},
        {"ha_url": "http://casa:8123/?token=x"},
        {"ha_url": "http://casa 8123"},
        {"ponte_url": "casa:8765"},
        {"interruptor": "light.sala"},
        {"interruptor": "input_boolean.x/../y"},
        {"entidades": "light.sala"},
        {"entidades": [{"id": f"light.l{i}"} for i in range(25)]},
    ],
)
def test_campo_invalido_e_recusado_sem_mostrar_o_token(tmp_path, mudar):
    with pytest.raises(config.ConfigInsegura) as erro:
        config.carregar(pasta_com(tmp_path, {**BOM, **mudar}))
    assert MARCA not in str(erro.value)


def test_json_quebrado_e_recusado_sem_mostrar_o_conteudo(tmp_path):
    base = pasta_com(tmp_path)
    (base / config.ARQUIVO).write_text('{"ha_token": "' + MARCA)
    with pytest.raises(config.ConfigInsegura) as erro:
        config.carregar(base)
    assert MARCA not in str(erro.value)


def test_a_ponte_e_opcional_e_a_lista_repetida_vira_uma(tmp_path):
    dados = {
        "ha_url": "http://127.0.0.1:8124",
        "ha_token": MARCA,
        "entidades": [{"id": "light.sala", "nome": "A"}, {"id": "light.sala", "nome": "B"}],
    }
    cfg = config.carregar(pasta_com(tmp_path, dados))
    assert cfg.ponte_url == "" and cfg.ponte_certificado == ""
    assert cfg.entidades == (config.Entidade("light.sala", "A"),)


def test_o_token_nao_aparece_no_repr(tmp_path):
    cfg = config.carregar(pasta_com(tmp_path))
    assert MARCA not in repr(cfg) and MARCA not in f"{cfg}"


def test_gravar_cria_700_e_600_e_o_carregar_le_de_volta(tmp_path):
    base = tmp_path / "nova" / "viking-painel"
    antes = os.umask(0)  # mesmo com a umask aberta, nasce fechado
    try:
        arquivo = config.gravar(BOM, base)
    finally:
        os.umask(antes)
    assert stat.S_IMODE(base.stat().st_mode) == 0o700
    assert stat.S_IMODE(arquivo.stat().st_mode) == 0o600
    assert config.carregar(base).ha_token == MARCA
    assert [p.name for p in base.iterdir()] == [config.ARQUIVO]  # nenhum temporário sobra


def test_gravar_fecha_uma_pasta_que_ja_existia_aberta(tmp_path):
    base = tmp_path / "viking-painel"
    base.mkdir(mode=0o755)
    config.gravar(BOM, base)
    assert stat.S_IMODE(base.stat().st_mode) == 0o700


def test_gravar_recusa_dado_invalido_antes_de_tocar_no_disco(tmp_path):
    base = tmp_path / "viking-painel"
    with pytest.raises(config.ConfigInsegura):
        config.gravar({**BOM, "entidades": [{"id": "lock.porta"}]}, base)
    assert not base.exists()


def test_a_pasta_vem_do_ambiente(monkeypatch, tmp_path):
    monkeypatch.setenv("VIKING_PAINEL_PASTA", str(tmp_path / "x"))
    assert config.pasta() == tmp_path / "x"
