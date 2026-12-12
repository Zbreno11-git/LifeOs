"""Ouvir no PC (V2, D88): o Whisper local transcreve o WAV do aparelho, sem a nuvem.

Medido em 2026-12-12 no PC (Ryzen 7 7840HS, WSL com 4 GB): o `small` em int8, com 8 threads, levou
~1,2 s por frase curta e acertou 4 de 4; o `base`, 0,35 s, mas errou 2 de 4. O modelo carrega **uma
vez**, na partida da ponte (~3 s), e fica na memória (~0,5 GB).

O áudio nunca vai a disco nem ao log: o WAV entra em memória e sai o texto.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import io
import wave
from typing import Any, Protocol

from lifeos.browser._redacao import limpar_controles

MODELO = "small"
IDIOMA = "pt"
# O nome que a transcrição costuma errar (medido em 2026-11-30 com a do Gemini: "Vicky"). O Whisper
# aceita um texto inicial que puxa o vocabulário; curto de propósito: uma frase de exemplo ali vira o
# que ele "ouve" num áudio quase mudo.
CONTEXTO = "Viking."
MAX_TEXTO = 2_000


class Transcritor(Protocol):
    def transcribe(self, audio: Any, **opcoes: Any) -> tuple[Any, Any]: ...


def amostras(wav: bytes) -> Any:
    """O WAV (16 bits, mono) como o array de float32 que o Whisper lê."""
    import numpy as np

    with wave.open(io.BytesIO(wav)) as arquivo:
        if arquivo.getsampwidth() != 2 or arquivo.getnchannels() != 1:
            raise ValueError("o áudio tem de ser mono de 16 bits")
        quadros = arquivo.readframes(arquivo.getnframes())
    return np.frombuffer(quadros, dtype=np.int16).astype(np.float32) / 32768.0


class Ouvido:
    def __init__(self, modelo: Transcritor | None = None):
        if modelo is None:
            from faster_whisper import WhisperModel

            modelo = WhisperModel(MODELO, device="cpu", compute_type="int8", cpu_threads=8)
        self.modelo = modelo

    def ouvir(self, wav: bytes) -> str:
        """O que foi dito, ou "" se o WAV não tem fala (o mesmo filtro de silêncio do motor: sem
        fala, o modelo inventa texto). Um WAV fora do formato do aparelho é `AudioInvalido`."""
        from lifeos.assistant import voz

        voz.conferir_wav(wav)
        if not voz.tem_fala(wav):
            return ""
        trechos, _info = self.modelo.transcribe(
            amostras(wav),
            language=IDIOMA,
            beam_size=1,
            vad_filter=False,
            without_timestamps=True,
            initial_prompt=CONTEXTO,
        )
        texto = "".join(getattr(t, "text", "") for t in trechos)
        return limpar_controles(texto).strip()[:MAX_TEXTO]
