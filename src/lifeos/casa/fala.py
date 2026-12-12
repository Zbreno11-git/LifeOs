"""Falar no PC (V2, D88): o TTS do Gemini em fluxo, frase a frase, direto daqui.

Medido em 2026-12-12: a mesma voz (`voz.MODELO_DE_FALAR`, Charon, pt-BR) pelo `generate_content_stream`
dá o 1º áudio em 0,42 s, contra 2,1 s esperando o áudio inteiro, como o motor faz. O áudio vem em
pedaços `audio/l16; rate=24000`, o formato que o tocador já espera.

A chave do Gemini vem do `.env` do PC (`config.GEMINI_API_KEY`); nunca é impressa.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from typing import Any

from lifeos.assistant import voz
from lifeos.casa.som import ErroDoSom

INICIO_BYTES = int(0.3 * voz.TAXA_DE_SAIDA) * 2  # 0,3 s de PCM de 16 bits


class Fala:
    def __init__(self, cliente: Any):
        from google.genai import types

        self.cliente = cliente
        self.config = types.GenerateContentConfig(
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                language_code=voz.IDIOMA,
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voz.VOZ)
                ),
            ),
        )

    def frase(self, texto: str) -> Iterator[bytes]:
        """O PCM de uma frase, em pedaços, à medida que chega. Os primeiros pedaços se juntam até
        `INICIO_BYTES` antes de ir ao tocador: chegando devagar, o tocador ficava sem som no meio
        da sílaba (a "quebra na voz" que o dono ouviu em 2026-12-12)."""
        guardado: bytes | None = b""
        for pedaco in self._pedacos(texto):
            if guardado is None:
                yield pedaco
                continue
            guardado += pedaco
            if len(guardado) >= INICIO_BYTES:
                yield guardado
                guardado = None
        if guardado:
            yield guardado

    def _pedacos(self, texto: str) -> Iterator[bytes]:
        try:
            fluxo = self.cliente.models.generate_content_stream(
                model=voz.MODELO_DE_FALAR, contents=texto, config=self.config
            )
            for pedaco in fluxo:
                for cand in getattr(pedaco, "candidates", None) or []:
                    conteudo = getattr(cand, "content", None)
                    for parte in getattr(conteudo, "parts", None) or []:
                        dado = getattr(parte, "inline_data", None)
                        bruto = getattr(dado, "data", None)
                        if not bruto:
                            continue
                        tipo = (getattr(dado, "mime_type", "") or "").replace(" ", "").lower()
                        if "l16" not in tipo or f"rate={voz.TAXA_DE_SAIDA}" not in tipo:
                            raise ErroDoSom(f"o áudio veio em outro formato: {tipo or 'sem tipo'}")
                        yield bytes(bruto)
        except ErroDoSom:
            raise
        except Exception as exc:  # noqa: BLE001 - a rede ou o Gemini: só a classe
            raise ErroDoSom(f"a fala não saiu ({type(exc).__name__})") from None

    def frases(self, frases: Iterable[str]) -> Iterator[bytes]:
        """O áudio de cada frase, na ordem; a próxima só é pedida quando a anterior terminou. Um
        `b""` marca o fim de cada frase (o tocador do Windows toca uma frase por arquivo; o `aplay`
        e o `paplay` o ignoram)."""
        for texto in frases:
            texto = voz._MARCAS.sub("", texto).strip()
            if voz._TEM_O_QUE_DIZER.search(texto):
                yield from self.frase(texto[: voz.MAX_FRASE])
                yield b""
