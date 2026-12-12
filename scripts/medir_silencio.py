"""Os números do fim da fala da V3 (D89), tirados das gravações das coletas da palavra de ativação.

As gravações ficam fora do repo (`~/viking-wakeword/`, D73: a voz do dono). Este script só lê e imprime
contagens e percentis do RMS por bloco de 512 amostras (32 ms, o bloco da placa), sem ouvir nem guardar
nada:

- o estúdio quieto e o estúdio com música (as partes de 10 min das coletas 1 e 2): o ruído;
- os takes da palavra: o pico da fala e o fundo antes dela;
- as lacunas entre trechos de som do estúdio quieto (acima de K vezes o p20 do minuto em volta): uma
  régua de quanto silêncio cabe "dentro" de um som, para o silêncio que encerra a fala.

Rodado em 2026-12-12 (os números estão em `sessoes.md`, "### V3", e nos padrões do `main.cpp`):

    .venv/bin/python -I scripts/medir_silencio.py ~/viking-wakeword
"""

import glob
import itertools
import sys
import wave

import numpy as np

BLOCO = 512  # o bloco da placa: 32 ms a 16 kHz


def rms_por_bloco(arquivo: str) -> np.ndarray:
    with wave.open(arquivo) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float64)
    n = len(x) // BLOCO
    return np.sqrt((x[: n * BLOCO].reshape(n, BLOCO) ** 2).mean(axis=1))


def percentis(v: np.ndarray, quais: tuple[int, ...] = (5, 10, 20, 50, 80, 90, 95, 99)) -> str:
    return " ".join(f"p{p}={np.percentile(v, p):.0f}" for p in quais)


def juntos(base: str, padrao: str) -> np.ndarray:
    arquivos = sorted(glob.glob(f"{base}/{padrao}"))
    if not arquivos:
        raise SystemExit(f"nenhum arquivo em {padrao}")
    return np.concatenate([rms_por_bloco(a) for a in arquivos])


def main(base: str) -> None:
    for nome, padrao in [
        ("estudio quieto (c1)", "real_negative/2026-11-23_c1_estudio/*.wav"),
        ("estudio com musica (c2)", "real_negative/2026-11-23_c2_estudio/*.wav"),
    ]:
        v = juntos(base, padrao)
        print(f"{nome}: {len(v)} blocos ({len(v) * BLOCO / 16000 / 60:.0f} min): {percentis(v)}")
    for nome, padrao in [
        ("takes c1", "real_positive/2026-11-23_c1_takes/*.wav"),
        ("takes c2", "real_positive/2026-11-23_c2_takes/*.wav"),
    ]:
        picos, fundos = [], []
        for arquivo in sorted(glob.glob(f"{base}/{padrao}")):
            r = rms_por_bloco(arquivo)
            picos.append(r.max())
            fundos.append(np.median(r[:10]))
        print(
            f"{nome}: pico da fala {percentis(np.array(picos), (5, 50, 95))}; "
            f"fundo (1os 320 ms) {percentis(np.array(fundos), (5, 50, 95))}"
        )
    v = juntos(base, "real_negative/2026-11-23_c1_estudio/*.wav")
    piso = np.array([np.percentile(v[max(0, i - 940) : i + 940], 20) for i in range(0, len(v), 94)])
    piso = np.repeat(piso, 94)[: len(v)]
    for k in (3, 4, 6):
        ativo = v > k * np.maximum(piso, 1)
        bordas = np.flatnonzero(np.diff(np.concatenate([[0], ativo.astype(int), [0]])))
        trechos = list(zip(bordas[::2], bordas[1::2], strict=True))
        lacunas = np.array([(b[0] - a[1]) * 32 for a, b in itertools.pairwise(trechos)])
        curtas = lacunas[(lacunas > 0) & (lacunas <= 2000)]
        print(
            f"K={k}: trechos de som {len(trechos)}; lacunas ate 2 s: n={len(curtas)} "
            f"{percentis(curtas, (50, 75, 90, 95, 99))} ms"
        )


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("uso: medir_silencio.py <pasta das coletas>")
    main(sys.argv[1])
