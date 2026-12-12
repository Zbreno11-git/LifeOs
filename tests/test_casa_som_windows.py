"""O tocador do Windows (V2): uma frase por WAV, na ordem, e o erro do Windows é `ErroDoSom`."""

import io
import wave

import pytest

from lifeos.casa.som import ErroDoSom
from lifeos.casa.som_windows import TocadorDoWindows


class _Entrada(io.StringIO):
    def __init__(self, dono):
        super().__init__()
        self.dono = dono

    def write(self, texto):
        self.dono.linhas.append(texto)
        return len(texto)


class _Windows:
    """Um PowerShell de mentira: lê os caminhos, guarda o WAV de cada um e responde."""

    def __init__(self, respostas=None, abre="pronto"):
        self.linhas: list[str] = []
        self.wavs: list[bytes] = []
        self.respostas = respostas
        self.stdin = _Entrada(self)
        self.abre = abre
        self.morto = False
        self.stdout = self

    def readline(self):
        if self.abre is not None:
            linha, self.abre = self.abre, None
            return linha + "\n"
        caminho = self.linhas[len(self.wavs)].strip()
        with wave.open(caminho) as w:
            assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, 24_000)
            self.wavs.append(w.readframes(w.getnframes()))
        resposta = self.respostas.pop(0) if self.respostas else "ok"
        return resposta + "\n"

    def poll(self):
        return 1 if self.morto else None

    def kill(self):
        self.morto = True

    def wait(self, timeout=None):
        return 1


def _tocador(tmp_path, windows):
    return TocadorDoWindows(tmp_path / "voz", iniciar=lambda: windows, no_windows=str)


def test_cada_frase_vira_um_wav_na_ordem_e_os_arquivos_somem(tmp_path):
    w = _Windows()
    t = _tocador(tmp_path, w)
    assert t.tocar([b"a1", b"a2", b"", b"b1", b"", b""]) == 6
    assert w.wavs == [b"a1a2", b"b1"]
    assert list((tmp_path / "voz").iterdir()) == []
    assert oct((tmp_path / "voz").stat().st_mode & 0o777) == "0o700"


def test_a_ultima_frase_sem_marca_tambem_toca(tmp_path):
    w = _Windows()
    assert _tocador(tmp_path, w).tocar([b"x1", b"x2"]) == 4
    assert w.wavs == [b"x1x2"]


def test_o_windows_que_recusa_e_erro_do_som_e_nada_fica_no_disco(tmp_path):
    w = _Windows(respostas=["erro"])
    with pytest.raises(ErroDoSom, match="erro"):
        _tocador(tmp_path, w).tocar([b"a", b""])
    assert list((tmp_path / "voz").iterdir()) == []


def test_o_tocador_que_nao_abre_e_erro_do_som(tmp_path):
    with pytest.raises(ErroDoSom, match="não abriu"):
        _tocador(tmp_path, _Windows(abre="")).abrir()


def test_o_erro_de_quem_manda_os_pedacos_sobe_e_o_tocador_fica_aberto(tmp_path):
    w = _Windows()
    t = _tocador(tmp_path, w)

    def quebra():
        yield b"a"
        raise ValueError("do cérebro")

    with pytest.raises(ValueError):
        t.tocar(quebra())
    assert not w.morto
    assert t.tocar([b"b", b""]) == 1


def test_o_tocador_morto_reabre_na_proxima_fala(tmp_path):
    abertos = []

    def iniciar():
        abertos.append(_Windows())
        return abertos[-1]

    t = TocadorDoWindows(tmp_path / "voz", iniciar=iniciar, no_windows=str)
    t.tocar([b"a", b""])
    abertos[-1].morto = True
    t.tocar([b"b", b""])
    assert len(abertos) == 2
