"""O alto-falante da ponte de casa (D70; no PC desde a W2, D78).

O áudio do motor chega em pedaços (PCM 24 kHz, mono, 16 bits) e vai direto ao tocador, sem passar
por disco. O tocador sai de uma **lista fechada** (`COMANDOS`), escolhido pelo nome no `casa.json`:
o `aplay` (ALSA, o do laptop) ou o `paplay` (o PulseAudio; no WSL do PC, o do WSLg, que entrega o
som ao Windows). Nunca um comando livre da configuração. Um áudio por vez; um teto de tempo mata o
tocador se ele travar (uma placa de som ocupada, um pedaço que nunca chega).

**Antes de tocar, a saída é conferida** (`conferir_saida`). Medido em 2026-12-03: sem alto-falante,
o PulseAudio cria uma saída vazia (`auto_null`), o tocador toca nela e sai com 0, e a ponte diria
"ok" sem ninguém ouvir. Como a janela da aprovação pela voz abre depois do fim do tocador, uma
saída vazia, uma saída diferente da configurada ou um `pactl` que não responde é `ErroDoSom`.

**No WSL do PC isso não basta** (o C2 da W2, medido com o dono em 2026-12-04): o PulseAudio do WSLg só
tem a `RDPSink`, que entrega o som ao Windows, e o `paplay` sai com 0 com o Windows no mudo; e sai de
0,02 s a 7,5 s depois de começar, sem relação com a duração do som. Por isso, no PC:

- o **fim do som é calculado pelos bytes** (cada pedaço soma a sua duração a partir de quando chegou),
  mais uma folga (`CAUDA_S`), e o tocador espera até lá antes de devolver;
- uma **vigia do Windows** (`VigiaDoWindows`: um `powershell.exe` de script fixo, nunca um comando da
  configuração) lê a saída padrão, o mudo e o volume a cada ~0,1 s, do começo ao fim calculado. Mudo,
  volume 0, uma saída cujo nome não contém o configurado, uma leitura que falhou, ou a vigia calada por
  mais de `VIGIA_INTERVALO_S` → `ErroDoSom`. No WSL, um tocador sem a vigia é recusado.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import base64
import itertools
import subprocess
import threading
import time
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import IO, Protocol

COMANDOS: dict[str, tuple[str, ...]] = {
    "aplay": ("aplay", "-q", "-t", "raw", "-f", "S16_LE", "-r", "24000", "-c", "1", "-"),
    "paplay": ("paplay", "--raw", "--format=s16le", "--rate=24000", "--channels=1"),
}
COMANDO = COMANDOS["aplay"]
MAX_S = 180  # a fala mais longa (12 frases) com folga
SAIDA_VAZIA = "auto_null"  # a saída que o PulseAudio inventa quando não há nenhuma de verdade
PERGUNTA = ("pactl", "get-default-sink")
PERGUNTA_MAX_S = 5
BYTES_POR_S = 24000 * 2  # PCM 24 kHz, mono, 16 bits: o formato dos dois comandos da lista
CAUDA_S = 0.5  # a folga depois do fim calculado (o teto de atraso a mais que o dono aceitou, D78)
VIGIA_PARTIDA_S = (
    10.0  # a 1ª leitura do Windows (o `Add-Type` compila: 0,6 s medidos; 3,3 s ocupado)
)
VIGIA_INTERVALO_S = 1.0  # mais que isto sem leitura = não sei se o dono ouviu

# A vigia do Windows (W2, C2): o Core Audio pelo `Add-Type`, sem módulo. Lê a saída padrão de
# multimídia (o nome, o mudo, o volume) a cada 100 ms, uma linha por leitura, até ser morta. Fixa: a
# configuração só escolhe o nome que se ESPERA ler, comparado aqui no Python.
_VIGIA_PS = r"""
$ProgressPreference='SilentlyContinue'
Add-Type -TypeDefinition @"
using System; using System.Runtime.InteropServices;
[StructLayout(LayoutKind.Sequential)] public struct PK { public Guid f; public int p; }
[StructLayout(LayoutKind.Explicit)] public struct PV { [FieldOffset(0)] public short vt; [FieldOffset(8)] public IntPtr p; }
[Guid("886d8eeb-8cf2-4446-8d02-cdba1dbdcf99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IPS { int GetCount(out int c); int GetAt(int i, out PK k); int GetValue(ref PK k, out PV v); }
[Guid("5CDF2C82-841E-4546-9722-0CF74078229A"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IAEV { int a(IntPtr x); int b(IntPtr x); int GetChannelCount(out int c); int SetMasterVolumeLevel(float l, Guid g);
  int SetMasterVolumeLevelScalar(float l, Guid g); int GetMasterVolumeLevel(out float l); int GetMasterVolumeLevelScalar(out float l);
  int SetChannelVolumeLevel(int c, float l, Guid g); int SetChannelVolumeLevelScalar(int c, float l, Guid g);
  int GetChannelVolumeLevel(int c, out float l); int GetChannelVolumeLevelScalar(int c, out float l);
  int SetMute(bool m, Guid g); int GetMute(out bool m); }
[Guid("D666063F-1587-4E43-81F1-B948E807363F"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMD { int Activate(ref Guid id, int ctx, IntPtr p, [MarshalAs(UnmanagedType.IUnknown)] out object o);
  int OpenPropertyStore(int acc, out IPS ps); int GetId([MarshalAs(UnmanagedType.LPWStr)] out string id); int GetState(out int s); }
[Guid("A95664D2-9614-4F35-A746-DE8DB63617E6"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
interface IMMDE { int EnumAudioEndpoints(int f, int m, IntPtr c); int GetDefaultAudioEndpoint(int f, int r, out IMMD d); }
[ComImport, Guid("BCDE0395-E52F-467C-8E3D-C4579291692E")] class MMDE { }
public static class Saida {
  public static string Ler() {
    var e = (IMMDE)(new MMDE()); IMMD d; Marshal.ThrowExceptionForHR(e.GetDefaultAudioEndpoint(0, 1, out d));
    IPS ps; d.OpenPropertyStore(0, out ps);
    var k = new PK { f = new Guid("a45c254e-df1c-4efd-8020-67d146a850e0"), p = 14 }; PV v; ps.GetValue(ref k, out v);
    string nome = Marshal.PtrToStringUni(v.p);
    var iid = typeof(IAEV).GUID; object o; d.Activate(ref iid, 23, IntPtr.Zero, out o);
    var vol = (IAEV)o; bool mudo; float nivel; vol.GetMute(out mudo); vol.GetMasterVolumeLevelScalar(out nivel);
    return "saida=" + nome + "|mudo=" + (mudo ? 1 : 0) + "|volume=" + Math.Round(nivel * 100);
  }
}
"@
while ($true) {
  try { [Console]::Out.WriteLine([Saida]::Ler()) } catch { [Console]::Out.WriteLine('erro') }
  [Console]::Out.Flush()
  Start-Sleep -Milliseconds 100
}
"""
VIGIA_COMANDO = (
    "powershell.exe",
    "-NoProfile",
    "-NonInteractive",
    "-EncodedCommand",
    base64.b64encode(_VIGIA_PS.encode("utf-16-le")).decode(),
)


class ErroDoSom(RuntimeError):
    """O som não tocou até o fim num alto-falante de verdade (o tocador morreu, travou e o teto o
    matou, saiu com erro, ou a saída não é a esperada)."""


def comando(nome: str) -> tuple[str, ...]:
    """O comando do tocador pelo nome. Só os da lista: a configuração nunca escolhe o que roda."""
    if nome not in COMANDOS:
        raise ErroDoSom(f"tocador fora da lista ({', '.join(sorted(COMANDOS))})")
    return COMANDOS[nome]


def saida_padrao() -> str:
    """O nome da saída de som padrão, perguntado ao PulseAudio. Sem resposta é `ErroDoSom`."""
    try:
        resposta = subprocess.run(  # o comando é fixo, sem shell
            PERGUNTA, capture_output=True, text=True, check=False, timeout=PERGUNTA_MAX_S
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ErroDoSom("o pactl não respondeu: não sei se há alto-falante") from exc
    if resposta.returncode != 0:
        raise ErroDoSom(f"o pactl saiu com {resposta.returncode}: não sei se há alto-falante")
    return resposta.stdout.strip()


def conferir_saida(esperada: str = "", perguntar: Callable[[], str] | None = None) -> str:
    """A saída padrão é de verdade? Vazia (`auto_null`), sem nome ou diferente da `esperada` (quando
    a configuração diz qual é) → `ErroDoSom`. Devolve o nome que achou."""
    achada = (perguntar or saida_padrao)()
    if not achada or achada == SAIDA_VAZIA:
        raise ErroDoSom("não há alto-falante: a saída de som está vazia")
    if esperada and achada != esperada:
        raise ErroDoSom("a saída de som não é a configurada")
    return achada


def em_wsl(osrelease: Path = Path("/proc/sys/kernel/osrelease")) -> bool:
    """Esta ponte roda no WSL (o som sai pelo Windows)? O kernel do WSL diz `microsoft`."""
    try:
        return "microsoft" in osrelease.read_text().lower()
    except OSError:
        return False


@dataclass(frozen=True)
class Leitura:
    em: float  # o relógio monotônico de quando a linha chegou
    saida: str  # o nome da saída padrão do Windows; "" = a leitura falhou
    mudo: bool
    volume: int


def ler_linha(linha: str, em: float) -> Leitura:
    """Uma linha da vigia (`saida=NOME|mudo=0|volume=88`). Qualquer outra forma é uma leitura que
    falhou (saída vazia), nunca uma que passa."""
    try:
        resto, volume = linha.strip().rsplit("|volume=", 1)
        nome, mudo = resto.rsplit("|mudo=", 1)
        if not nome.startswith("saida=") or mudo not in ("0", "1"):
            raise ValueError
        return Leitura(em, nome.removeprefix("saida="), mudo == "1", int(volume))
    except ValueError:
        return Leitura(em, "", True, 0)


def problema(leitura: Leitura, esperada: str) -> str | None:
    """O que impede o dono de ouvir nesta leitura, ou `None`."""
    if not leitura.saida:
        return "a vigia não conseguiu ler a saída de som do Windows"
    if leitura.mudo:
        return "o Windows está no mudo"
    if leitura.volume <= 0:
        return "o volume do Windows está em zero"
    if esperada.casefold() not in leitura.saida.casefold():
        return "a saída de som do Windows não é a configurada"
    return None


def conferir_leituras(leituras: Sequence[Leitura], esperada: str, ate: float) -> None:
    """Todas as leituras de uma fala: nenhuma com problema, e nenhum buraco maior que
    `VIGIA_INTERVALO_S` entre elas nem entre a última e `ate` (o fim calculado). Senão `ErroDoSom`."""
    if not leituras:
        raise ErroDoSom("a vigia do Windows não leu nada: não sei se o dono ouviu")
    for leitura in leituras:
        motivo = problema(leitura, esperada)
        if motivo:
            raise ErroDoSom(motivo)
    instantes = [leitura.em for leitura in leituras] + [ate]
    maior = max(depois - antes for antes, depois in itertools.pairwise(instantes))
    if maior > VIGIA_INTERVALO_S:
        raise ErroDoSom(f"a vigia do Windows ficou {maior:.1f} s sem ler: não sei se o dono ouviu")


class _Processo(Protocol):
    stdout: IO[str] | None

    def kill(self) -> None: ...

    def wait(self, timeout: float | None = None) -> int: ...


class VigiaDoWindows:
    """A saída do Windows vigiada durante uma fala: `abrir` antes de tocar (espera a 1ª leitura e a
    confere), `fechar(ate)` depois do fim calculado (para o processo e confere todas)."""

    def __init__(
        self,
        esperada: str,
        abrir_processo: Callable[[], _Processo] | None = None,
        relogio: Callable[[], float] = time.monotonic,
        partida_s: float = VIGIA_PARTIDA_S,
    ):
        if not esperada.strip():
            raise ErroDoSom("a vigia do Windows precisa do nome da saída esperada")
        self.esperada = esperada.strip()
        self._abrir_processo = abrir_processo or self._powershell
        self._relogio = relogio
        self._partida_s = partida_s
        self._leituras: list[Leitura] = []
        self._primeira = threading.Event()
        self._processo: _Processo | None = None
        self._leitor: threading.Thread | None = None

    @staticmethod
    def _powershell() -> _Processo:
        return subprocess.Popen(  # o comando é fixo, sem shell
            VIGIA_COMANDO,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            encoding="utf-8",
            errors="replace",  # um acento na página de código do Windows não cala a vigia
        )

    def _ler(self, saida: IO[str]) -> None:
        for linha in saida:
            self._leituras.append(ler_linha(linha, self._relogio()))
            self._primeira.set()
        self._primeira.set()  # o processo morreu: quem espera a 1ª leitura não espera à toa

    def abrir(self) -> None:
        self._leituras = []
        self._primeira.clear()
        try:
            self._processo = self._abrir_processo()
        except OSError as exc:
            raise ErroDoSom("a vigia do Windows não abriu: não sei se o dono ouve") from exc
        assert self._processo.stdout is not None
        self._leitor = threading.Thread(
            target=self._ler, args=(self._processo.stdout,), daemon=True
        )
        self._leitor.start()
        if not self._primeira.wait(self._partida_s) or not self._leituras:
            self.parar()
            raise ErroDoSom("a vigia do Windows não respondeu: não sei se o dono ouve")
        motivo = problema(self._leituras[0], self.esperada)
        if motivo:
            self.parar()
            raise ErroDoSom(motivo)

    def parar(self) -> None:
        if self._processo is not None:
            self._processo.kill()
            self._processo.wait()
            self._processo = None
        if self._leitor is not None:
            self._leitor.join(timeout=2)
            self._leitor = None

    def ultima(self) -> Leitura | None:
        """A leitura mais recente (o `--preparar` mostra o nome da saída de agora)."""
        return self._leituras[-1] if self._leituras else None

    def fechar(self, ate: float) -> None:
        """Para a vigia e confere as leituras desde a 1ª até `ate` (o fim calculado da fala)."""
        self.parar()
        conferir_leituras(list(self._leituras), self.esperada, ate)


class Tocador:
    def __init__(
        self,
        comando: Sequence[str] = COMANDO,
        max_s: float = MAX_S,
        conferir: Callable[[], object] | None = None,
        vigia: VigiaDoWindows | None = None,
        cauda_s: float = 0.0,
        relogio: Callable[[], float] = time.monotonic,
        dormir: Callable[[float], None] = time.sleep,
    ):
        self.comando = list(comando)
        self.max_s = max_s
        self.conferir = conferir
        self.vigia = vigia
        self.cauda_s = cauda_s
        self._relogio = relogio
        self._dormir = dormir
        self._um_por_vez = threading.Lock()

    def tocar(self, pedacos: Iterable[bytes]) -> int:
        """Toca até o fim e devolve quantos bytes foram ao alto-falante. O tocador que não chega
        ao fim (morreu, o teto o matou, saiu com erro) é `ErroDoSom`, e a saída que não é a de
        verdade também, **antes** de tocar: quem chama precisa saber que o dono não ouviu tudo. Um
        erro do lado de quem manda os pedaços para o áudio e sobe."""
        with self._um_por_vez:
            if self.conferir is not None:
                self.conferir()
            if self.vigia is None:
                return self._tocar(pedacos)[0]
            self.vigia.abrir()
            try:
                enviados, fim = self._tocar(pedacos)
            except BaseException:
                self.vigia.parar()
                raise
            self.vigia.fechar(fim)
            return enviados

    def _tocar(self, pedacos: Iterable[bytes]) -> tuple[int, float]:
        """Toca e espera o fim **calculado** (o processo pode sair antes do som acabar: o WSLg).
        Devolve os bytes e o instante, no relógio, em que o som acabou."""
        processo = subprocess.Popen(  # o comando é fixo, sem shell
            self.comando, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL
        )
        teto = threading.Timer(self.max_s, processo.kill)
        teto.start()
        enviados = 0
        fim = self._relogio()
        try:
            assert processo.stdin is not None
            for pedaco in pedacos:
                processo.stdin.write(pedaco)
                enviados += len(pedaco)
                # o som deste pedaço começa quando ele chega ou quando o anterior acaba
                fim = max(fim, self._relogio()) + len(pedaco) / BYTES_POR_S
            processo.stdin.close()
            processo.wait()
        except BrokenPipeError as exc:
            raise ErroDoSom("o tocador parou antes do fim (o teto, ou a placa de som)") from exc
        finally:
            teto.cancel()
            if processo.poll() is None:
                processo.kill()
                processo.wait()
        if processo.returncode != 0:
            raise ErroDoSom(f"o tocador saiu com {processo.returncode}")
        fim += self.cauda_s
        falta = fim - self._relogio()
        if falta > 0:
            self._dormir(falta)
        return enviados, fim


def da_configuracao(nome: str, saida: str, saida_windows: str = "") -> Tocador:
    """O tocador da ponte: o comando da lista e a conferência da saída **sempre** ligada; no WSL,
    também a vigia do Windows e a folga do fim, e sem o nome da saída do Windows é `ErroDoSom`."""
    if not saida_windows.strip():
        if em_wsl():
            raise ErroDoSom(
                "no WSL o som sai pelo Windows: falta a saida_windows (o nome da saída que o dono "
                "ouve) no casa.json; rode o viking casa --preparar"
            )
        return Tocador(comando(nome), conferir=lambda: conferir_saida(saida))
    return Tocador(
        comando(nome),
        conferir=lambda: conferir_saida(saida),
        vigia=VigiaDoWindows(saida_windows),
        cauda_s=CAUDA_S,
    )
