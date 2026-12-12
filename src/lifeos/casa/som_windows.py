"""Tocar pelo Windows, sem o som do WSLg (V2).

Medido com o dono em 2026-12-12: a mesma frase do TTS, tocada pelo Windows direto
(`System.Media.SoundPlayer`), saiu perfeita; pelo `paplay` do WSL (o PulseAudio do WSLg, que leva o
som ao Windows pelo RDP), quebrou. O fluxo do TTS não tinha buraco (o áudio chegou 4 a 6 vezes mais
rápido do que toca). Então o som sai pelo Windows: um `powershell.exe` de script fixo, aberto uma vez,
lê um caminho de WAV por linha e o toca até o fim (`PlaySync`), respondendo `ok` a cada um.

A fala chega em frases (o `b""` que `fala.Fala.frases` põe entre elas marca o fim de cada uma): cada
frase vira um WAV numa pasta só do usuário (700), vai à fila do Windows assim que termina de chegar, e
a próxima já é preparada enquanto a anterior toca. O WAV é apagado depois de tocado. O áudio é a fala
do Viking, nunca a do dono.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import os
import subprocess
import threading
import uuid
import wave
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import IO, Any, Protocol

from lifeos.casa.som import ErroDoSom

TAXA = 24_000
MAX_S = 120  # uma fala inteira; o processo preso é morto
# O script é fixo (nada do que vem de fora entra nele); o caminho chega pela entrada padrão.
SCRIPT = (
    "$ErrorActionPreference='Stop';"
    "[Console]::Out.WriteLine('pronto');[Console]::Out.Flush();"
    "while(($l=[Console]::In.ReadLine()) -ne $null){"
    "try{$p=New-Object System.Media.SoundPlayer $l;$p.PlaySync();$p.Dispose();"
    "[Console]::Out.WriteLine('ok')}catch{[Console]::Out.WriteLine('erro')};"
    "[Console]::Out.Flush()}"
)


class _Processo(Protocol):
    stdin: IO[str] | None
    stdout: IO[str] | None

    def poll(self) -> int | None: ...

    def kill(self) -> None: ...

    def wait(self, timeout: float | None = None) -> int: ...


def _powershell() -> _Processo:
    return subprocess.Popen(  # o comando é fixo, sem shell
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", SCRIPT],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        bufsize=1,
    )


def _caminho_do_windows(caminho: Path) -> str:
    return subprocess.run(
        ["wslpath", "-w", str(caminho)], capture_output=True, text=True, check=True
    ).stdout.strip()


class TocadorDoWindows:
    def __init__(
        self,
        pasta: Path | None = None,
        iniciar: Callable[[], _Processo] = _powershell,
        no_windows: Callable[[Path], str] = _caminho_do_windows,
    ):
        self.pasta = (
            pasta or Path(os.getenv("XDG_CACHE_HOME", "~/.cache")).expanduser() / "viking-voz"
        )
        self.pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
        os.chmod(self.pasta, 0o700)
        self._iniciar = iniciar
        self._no_windows = no_windows
        self._processo: _Processo | None = None
        self._um_por_vez = threading.Lock()

    def abrir(self) -> None:
        """Abre o tocador do Windows já (a 1ª abertura do PowerShell leva ~1 s)."""
        with self._um_por_vez:
            self._aberto()

    def _aberto(self) -> _Processo:
        if self._processo is not None and self._processo.poll() is None:
            return self._processo
        processo = self._iniciar()
        assert processo.stdout is not None
        if processo.stdout.readline().strip() != "pronto":
            processo.kill()
            raise ErroDoSom("o tocador do Windows não abriu")
        self._processo = processo
        return processo

    def _gravar(self, pcm: bytes) -> Path:
        caminho = self.pasta / f"{uuid.uuid4().hex}.wav"
        with wave.open(str(caminho), "wb") as arquivo:
            arquivo.setnchannels(1)
            arquivo.setsampwidth(2)
            arquivo.setframerate(TAXA)
            arquivo.writeframes(pcm)
        return caminho

    def tocar(self, pedacos: Iterable[bytes]) -> int:
        """Toca cada frase até o fim e devolve os bytes tocados. O tocador que morre ou recusa um
        arquivo é `ErroDoSom`; um erro de quem manda os pedaços sobe (o tocador fica aberto)."""
        with self._um_por_vez:
            processo = self._aberto()
            assert processo.stdin is not None and processo.stdout is not None
            teto = threading.Timer(MAX_S, processo.kill)
            teto.start()
            arquivos: list[Path] = []
            enviados = 0
            atual = bytearray()

            def mandar() -> None:
                caminho = self._gravar(bytes(atual))
                arquivos.append(caminho)
                try:
                    processo.stdin.write(self._no_windows(caminho) + "\n")  # type: ignore[union-attr]
                    processo.stdin.flush()  # type: ignore[union-attr]
                except (BrokenPipeError, OSError) as exc:
                    raise ErroDoSom("o tocador do Windows fechou") from exc
                atual.clear()

            try:
                for pedaco in pedacos:
                    if pedaco:
                        atual.extend(pedaco)
                        enviados += len(pedaco)
                    elif atual:  # o fim de uma frase
                        mandar()
                if atual:
                    mandar()
                for _ in arquivos:
                    resposta = processo.stdout.readline().strip()
                    if resposta != "ok":
                        raise ErroDoSom(f"o tocador do Windows respondeu {resposta or 'nada'}")
            finally:
                teto.cancel()
                for caminho in arquivos:
                    caminho.unlink(missing_ok=True)
            return enviados

    def fechar(self) -> None:
        if self._processo is not None and self._processo.poll() is None:
            self._processo.kill()
            self._processo.wait(5)


def disponivel(em_wsl: Callable[[], bool], tem: Callable[[str], Any]) -> bool:
    """No WSL, com o `powershell.exe` ao alcance."""
    return em_wsl() and tem("powershell.exe") is not None
