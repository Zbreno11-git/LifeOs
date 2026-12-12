"""Manda um comando `VKC1` à placa pela USB e fica lendo o serial (V3, D89 e D92).

    env -u ESPTOOL_CFGFILE ~/.platformio/penv/bin/python vkc1.py "FIM 800 5000 300 30" 240

Abrir a porta reinicia a placa: o comando sai depois do boot ("escuta: ligada"), ou em 25 s se a
linha não vier. Na tela, só o que importa ao teste da palavra (o fim da fala, as gravações, o aviso,
erro); tudo vai a `logs/vkc1.log`. Um cliente por vez na 4000: não rode junto com gravar nem com o
`serial_log.py`. Só precisa do `pyserial` (o do PlatformIO).
"""

import sys
import time
from pathlib import Path

import serial  # type: ignore[import-not-found]

URL = "rfc2217://127.0.0.1:4000?ign_set_control"
IMPORTA = ("fim da fala", "palavra:", "escuta: acordou", "escuta: ligada", "aviso", "rro")
SEM_BOOT_S = 25


def main() -> None:
    comando, segundos = sys.argv[1], float(sys.argv[2])
    porta = serial.serial_for_url(URL, baudrate=115200, timeout=0.2, do_not_open=True)
    porta.dtr = False
    porta.rts = False
    porta.open()
    destino = Path(__file__).parent / "logs" / "vkc1.log"
    destino.parent.mkdir(exist_ok=True)
    inicio, mandou, resto = time.time(), False, b""
    with destino.open("a") as log:
        log.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} VKC1 {comando} ---\n")
        try:
            while time.time() - inicio < segundos:
                resto += porta.read(4096)
                *linhas, resto = resto.split(b"\n")
                for bruta in linhas:
                    linha = bruta.decode(errors="replace").rstrip()
                    log.write(f"{time.strftime('%H:%M:%S')} {linha}\n")
                    if any(marca in linha for marca in IMPORTA):
                        print(f"{time.strftime('%H:%M:%S')} {linha}", flush=True)
                    if not mandou and "escuta: ligada" in linha:
                        time.sleep(0.5)
                        porta.write(f"VKC1 {comando}\n".encode())
                        mandou = True
                if not mandou and time.time() - inicio > SEM_BOOT_S:
                    porta.write(f"VKC1 {comando}\n".encode())
                    mandou = True
        finally:
            porta.close()


if __name__ == "__main__":
    main()
