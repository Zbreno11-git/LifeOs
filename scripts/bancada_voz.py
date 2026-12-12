"""A bancada da voz da V1 (D86): quanto o ouvir e o falar levam, fora do turno.

Mede, com a conexão aquecida:
- **falar** (o TTS de hoje, `assistant/voz.falar_frase`): uma frase curta e uma resposta de duas frases,
  do pedido até o áudio inteiro; e, pelo `generate_content_stream`, até o 1º pedaço de áudio;
- **ouvir** (a transcrição de hoje, `assistant/voz.transcrever`): um WAV de 16 kHz;
- **ouvir e agir numa chamada só**: o mesmo WAV direto ao modelo da conversa, com as ferramentas da
  casa da `bancada_modelos`, até a 1ª chamada de ferramenta.

O WAV de teste é a própria frase falada pelo TTS e reamostrada a 16 kHz (não é a voz do dono: serve ao
tempo, não à precisão). Gasta de verdade (centavos): só com o ok do dono.

    python scripts/bancada_voz.py [--vezes 3]
"""

from __future__ import annotations

import argparse
import array
import io
import statistics
import sys
import time
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bancada_modelos import FERRAMENTAS, sistema
from google import genai
from google.genai import types

from lifeos import config
from lifeos.assistant import voz
from lifeos.assistant.turno import VERSAO_DA_API

CURTA = "Pronto, luzes de natal ligadas."
LONGA = (
    "Amanhã você tem uma call com o time às dez e o dentista às três da tarde. "
    "O resto do dia está livre."
)
PEDIDO = "liga as luzes de natal"


def _config_da_fala() -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            language_code=voz.IDIOMA,
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voz.VOZ)
            ),
        ),
    )


def falar_em_fluxo(cliente: genai.Client, frase: str) -> tuple[float, float, bytes]:
    """(1º pedaço de áudio, fim, o PCM) pelo `generate_content_stream`."""
    inicio = time.perf_counter()
    primeiro = None
    pcm = b""
    for pedaco in cliente.models.generate_content_stream(
        model=voz.MODELO_DE_FALAR,
        contents=[types.Content(role="user", parts=[types.Part(text=frase)])],
        config=_config_da_fala(),
    ):
        for cand in pedaco.candidates or []:
            for parte in (cand.content.parts if cand.content else None) or []:
                if parte.inline_data and parte.inline_data.data:
                    if primeiro is None:
                        primeiro = time.perf_counter() - inicio
                    pcm += parte.inline_data.data
    return primeiro or float("nan"), time.perf_counter() - inicio, pcm


def wav_16k(pcm_24k: bytes) -> bytes:
    """O PCM de 24 kHz do TTS num WAV de 16 kHz (2 de cada 3 amostras, por interpolação)."""
    entrada = array.array("h", pcm_24k)
    saida = array.array("h")
    for i in range(0, len(entrada) - 2, 3):
        saida.append(entrada[i])
        saida.append((entrada[i + 1] + entrada[i + 2]) // 2)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(voz.TAXA_DE_ENTRADA)
        w.writeframes(saida.tobytes())
    return buf.getvalue()


def ouvir_e_agir(cliente: genai.Client, wav: bytes, modelo: str) -> tuple[float, str]:
    """O WAV direto ao modelo da conversa, com as ferramentas: (1ª chamada ou texto, o que fez)."""
    inicio = time.perf_counter()
    for pedaco in cliente.models.generate_content_stream(
        model=modelo,
        contents=[
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text="(o dono falou; o áudio segue)"),
                    types.Part.from_bytes(data=wav, mime_type="audio/wav"),
                ],
            )
        ],
        config=types.GenerateContentConfig(
            system_instruction=sistema(),
            tools=[types.Tool(function_declarations=FERRAMENTAS)],
            thinking_config=types.ThinkingConfig(
                thinking_level="minimal" if "lite" in modelo else "low"
            ),
            max_output_tokens=512,
        ),
    ):
        for cand in pedaco.candidates or []:
            for parte in (cand.content.parts if cand.content else None) or []:
                if parte.function_call:
                    fc = parte.function_call
                    return time.perf_counter() - inicio, f"{fc.name}({dict(fc.args or {})})"
                if parte.text and not parte.thought:
                    return time.perf_counter() - inicio, f"texto: {parte.text[:80]}"
    return time.perf_counter() - inicio, "nada"


def _med(valores: list[float]) -> str:
    return f"{statistics.median(valores):.2f} s (de {min(valores):.2f} a {max(valores):.2f})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--vezes", type=int, default=3)
    vezes = ap.parse_args().vezes
    cliente = genai.Client(
        api_key=config.GEMINI_API_KEY,
        http_options=types.HttpOptions(api_version=VERSAO_DA_API),
    )

    voz.falar_frase(cliente, "Oi.")  # aquece a conexão
    for nome, frase in (("curta", CURTA), ("duas frases", LONGA)):
        inteiro = []
        for _ in range(vezes):
            t0 = time.perf_counter()
            voz.falar_frase(cliente, frase)
            inteiro.append(time.perf_counter() - t0)
        print(f"falar ({nome}), como hoje, até o áudio inteiro: {_med(inteiro)}", flush=True)
        primeiros, fins = [], []
        for _ in range(vezes):
            p, f, _pcm = falar_em_fluxo(cliente, frase)
            primeiros.append(p)
            fins.append(f)
        print(f"falar ({nome}), em fluxo, até o 1º áudio: {_med(primeiros)}", flush=True)
        print(f"falar ({nome}), em fluxo, até o fim: {_med(fins)}", flush=True)

    _p, _f, pcm = falar_em_fluxo(cliente, PEDIDO)
    wav = wav_16k(pcm)
    print(f"o WAV de teste: {len(wav) / 32_000:.1f} s de áudio", flush=True)
    ouvir = []
    for _ in range(vezes):
        t0 = time.perf_counter()
        texto = voz.transcrever(cliente, wav)
        ouvir.append(time.perf_counter() - t0)
    print(f"ouvir, como hoje: {_med(ouvir)}; ouviu: {texto!r}", flush=True)
    for modelo in ("gemini-3.5-flash-lite", "gemini-3.8-flash"):
        tempos, feito = [], ""
        for _ in range(vezes):
            t, feito = ouvir_e_agir(cliente, wav, modelo)
            tempos.append(t)
        print(f"ouvir e agir numa chamada ({modelo}): {_med(tempos)}; {feito}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
