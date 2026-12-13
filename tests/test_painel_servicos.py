"""As unidades `systemd --user` do PC: o túnel do HA, o painel e, desde 2026-12-13, a ponte da voz.

Roda só o `escrever` do script (nenhum `systemctl`), com o HOME numa pasta temporária.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "painel_servicos.sh"

pytestmark = pytest.mark.skipif(shutil.which("bash") is None, reason="sem bash")


def _unidades(tmp_path) -> dict[str, dict[str, list[str]]]:
    subprocess.run(
        ["bash", str(SCRIPT), "escrever"],
        env={"HOME": str(tmp_path), "PATH": "/usr/bin:/bin"},
        check=True,
        capture_output=True,
    )
    pasta = tmp_path / ".config" / "systemd" / "user"
    unidades = {}
    for arquivo in sorted(pasta.glob("*.service")):
        chaves: dict[str, list[str]] = {}
        for linha in arquivo.read_text().splitlines():
            if "=" in linha and not linha.startswith("#"):
                chave, valor = linha.split("=", 1)
                chaves.setdefault(chave, []).append(valor)
        unidades[arquivo.stem] = chaves
    return unidades


def test_escreve_as_tres_unidades_e_nada_mais(tmp_path):
    assert sorted(_unidades(tmp_path)) == ["viking-casa", "viking-ha-tunel", "viking-painel"]
    assert (tmp_path / ".local" / "state" / "viking-casa").is_dir()  # a pasta do log da ponte


def test_a_ponte_sobe_como_o_nohup_de_antes(tmp_path):
    casa = _unidades(tmp_path)["viking-casa"]
    assert casa["ExecStart"] == ["%h/LifeOs/.venv/bin/viking casa"]
    assert casa["WorkingDirectory"] == ["%h/LifeOs"]  # o .env da raiz
    # o mesmo log do `nohup … >> ~/.local/state/viking-casa/ponte.log`
    assert casa["StandardOutput"] == ["append:%h/.local/state/viking-casa/ponte.log"]
    assert casa["StandardError"] == casa["StandardOutput"]
    assert casa["Restart"] == ["on-failure"]
    # o HA chega pelo túnel: a ponte sobe depois dele
    assert "viking-ha-tunel.service" in casa["After"][0].split()
    assert casa["WantedBy"] == ["default.target"]


def test_a_ponte_alcanca_o_powershell_do_som_e_da_vigia(tmp_path):
    # `som_windows.disponivel` e a `VigiaDoWindows` procuram `powershell.exe` no PATH: sem ele, a
    # ponte do serviço cairia no `paplay` do WSLg, que quebra a fala (AGENTS.md, "O som do WSLg")
    ambiente = dict(
        e.split("=", 1) for e in _unidades(tmp_path)["viking-casa"].get("Environment", [])
    )
    pastas = ambiente["PATH"].split(":")
    assert "/mnt/c/WINDOWS/System32/WindowsPowerShell/v1.0" in pastas
    assert "/usr/bin" in pastas
    assert ambiente["PULSE_SERVER"] == "unix:/mnt/wslg/PulseServer"


def test_o_uso_e_o_estado_conhecem_a_ponte():
    texto = SCRIPT.read_text()
    assert "UNIDADES=(viking-ha-tunel viking-painel viking-casa)" in texto
    assert "sport = :8765" in texto
    assert "instalar|escrever|estado|tirar" in texto
