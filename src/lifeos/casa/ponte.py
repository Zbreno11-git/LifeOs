"""O caminho de uma fala do aparelho, do áudio à resposta no alto-falante (D70).

A ordem é a regra:
1. **o interruptor do HA**, antes de qualquer coisa: desligado (ou o HA fora), nada sai daqui;
2. **ouvir** no motor (o áudio → o texto);
3. **o HA primeiro**: o que o agente local dele reconhece, ele faz, e o Viking nem fica sabendo;
   se ele não reconhece e a fala começa por um chamamento ("Vicky, …"), ele é perguntado de novo
   sem o chamamento (a transcrição erra o nome); o Viking recebe a fala inteira;
4. **o turno do Viking** pelo canal da voz, com a conversa desta sessão (o histórico e a nota
   ficam aqui, em memória, como no terminal do Mac; zeram depois de `INATIVA_S` sem falar);
5. **a fala**: o que só o dono vê (`ao_dono`, já sem o código: o motor tirou) e a resposta.

Um envio ou uma limpeza que pede aprovação volta no campo `aprovacao`: o código fica guardado
aqui por `JANELA_S`, nunca é falado nem mandado ao TTS, e **dois toques** no botão mandam
`confirma NNNN` como a próxima mensagem desta conversa (a barreira do motor o lê antes do modelo).

Cada fala deixa no log uma linha `tempos:` com o estado, a origem, quem abriu a fala (`palavra` ou
`botao`) e os milissegundos de cada etapa (V1, D86): só nomes fixos e números, nunca o que foi dito nem
o que foi respondido.

A palavra de ativação (V3, D89): `acordou` confere o interruptor e toca o bipe de "ouvi"; a fala que ela
abriu chega depois pelo mesmo `falou`, com `por="palavra"`. As duas coisas vão também ao log das
ativações (`palavra.Ativacoes`). A palavra nunca aprova: os dois toques são só do botão.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import contextlib
import logging
import queue
import re
import secrets
import threading
import time
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from typing import Any

from lifeos.casa import palavra
from lifeos.casa.ha import HA
from lifeos.casa.remoto import ErroDoMotor, Motor
from lifeos.casa.som import ErroDoSom

log = logging.getLogger("viking.casa")

POR = ("botao", "palavra")  # quem abriu a fala

INATIVA_S = 5 * 60  # uma conversa por voz que parou por 5 min recomeça do zero
JANELA_S = 60  # os dois toques valem por 1 min depois de o Viking pedir
MAX_FALA = 2_000  # o teto do `/voz/falar` (`assistant/voz.MAX_TEXTO_FALADO`)
_SO_ENFEITE = re.compile(r"^[\s\W_]*$")  # uma linha de "────" ou de "•" não se fala
_CODIGO = re.compile(r"\d{4}")  # a forma de um código de aprovação (`confirmacao.DIGITOS`)
# O chamamento no começo da fala: uma ou duas palavras e uma pontuação ("Vicky, ", "Ô Viking, ").
# A transcrição escreve o nome de vários jeitos (medido em 2026-11-30: "Vicky" no lugar de
# "Viking"), e o agente do HA casa a frase inteira, sem palavra a mais: sem o chamamento, ele acha.
_CHAMAMENTO = re.compile(r"^\s*(?:[^\W\d_]+\s+)?[^\W\d_]+\s*[,;:!.]+\s*(?P<resto>\S.*)$", re.DOTALL)


def sem_chamamento(texto: str) -> str:
    """A fala sem o chamamento do começo, ou "" se ela não começa por um."""
    achado = _CHAMAMENTO.match(texto)
    return achado.group("resto").strip() if achado else ""


NAO_LI_INTEIRO = (
    "Essa proposta é longa demais para eu ler inteira em voz alta, então não abri a aprovação: "
    "nada foi feito. Peça pelo chat."
)


class Ocupada(RuntimeError):
    """Outra fala ainda está em curso (o aparelho mostra "ocupado" e o dono repete)."""


@dataclass
class Conversa:
    sessao: str = field(default_factory=lambda: secrets.token_hex(4))
    numero: int = 0
    historico: list[Any] = field(default_factory=list)
    nota: str = ""
    ultima: float = 0.0
    codigo: str = ""
    codigo_ate: float = 0.0

    def pedido(self, mensagem: str) -> dict[str, Any]:
        self.numero += 1
        return {
            "mensagem": mensagem,
            "historico": self.historico,
            "nota": self.nota,
            "sessao": self.sessao,
            "numero": self.numero,
        }

    def absorver(self, resposta: dict[str, Any], agora: float) -> None:
        historico = resposta.get("historico")
        if isinstance(historico, list):
            self.historico = historico
        nota = resposta.get("nota")
        if isinstance(nota, str):
            self.nota = nota
        abertas = [a for a in resposta.get("aprovacao") or [] if isinstance(a, dict)]
        codigos = [a.get("codigo") for a in abertas]
        codigos = [c for c in codigos if isinstance(c, str) and _CODIGO.fullmatch(c)]
        if codigos:  # fechada até a fala inteira chegar ao alto-falante (`Ponte._turno`)
            self.codigo, self.codigo_ate = codigos[-1], 0.0


@dataclass(frozen=True)
class Resultado:
    """O que o aparelho mostra no LED: `ok`, `aguardando` (os dois toques), `desligado`,
    `vazio` (não ouviu fala), `nada` (dois toques sem aprovação aberta) ou `erro`."""

    estado: str
    origem: str = ""  # "ha" ou "viking"
    fala: str = ""


def texto_para_falar(resposta: dict[str, Any]) -> str:
    """O que vai ao alto-falante, inteiro: o que só o dono vê (sem as linhas de enfeite) e a
    resposta. O código já veio fora (o motor o tirou); a ponte ainda mascara o código aberto, se
    aparecer (`Ponte._dizer`). Quem corta é quem fala, e uma aprovação não se corta."""
    partes: list[str] = []
    for bloco in resposta.get("ao_dono") or []:
        if isinstance(bloco, str):
            partes += [
                linha.strip() for linha in bloco.splitlines() if not _SO_ENFEITE.match(linha)
            ]
    for campo in ("resposta", "aviso", "erro"):
        valor = resposta.get(campo)
        if isinstance(valor, str) and valor.strip():
            partes.append(valor.strip() if campo == "resposta" else f"Atenção: {valor.strip()}")
    return "\n".join(partes)


class Ponte:
    def __init__(
        self,
        motor: Motor,
        ha: HA,
        tocar: Callable[[Iterable[bytes]], int],
        relogio: Callable[[], float] = time.monotonic,
        cronometro: Callable[[], float] = time.monotonic,
        ativacoes: palavra.Ativacoes | None = None,
    ):
        self.motor = motor
        self.ativacoes = ativacoes
        self.ha = ha
        self.tocar = tocar
        self.relogio = relogio
        self.cronometro = cronometro  # só mede as etapas; a conversa usa o `relogio`
        self.tempos: dict[str, int] = {}
        self.conversa = Conversa()
        self._uma_por_vez = threading.Lock()

    def _conversa(self) -> Conversa:
        agora = self.relogio()
        if self.conversa.ultima and agora - self.conversa.ultima > INATIVA_S:
            self.conversa = Conversa()
        self.conversa.ultima = agora
        return self.conversa

    @contextlib.contextmanager
    def _etapa(self, nome: str) -> Iterator[None]:
        """Soma em `tempos[nome]` os milissegundos do bloco, também quando ele falha."""
        inicio = self.cronometro()
        try:
            yield
        finally:
            self.tempos[nome] = self.tempos.get(nome, 0) + round(
                (self.cronometro() - inicio) * 1000
            )

    def _marcando_o_primeiro(
        self, pedacos: Iterable[Any], nome: str = "fala_inicio"
    ) -> Iterator[Any]:
        """Os mesmos itens; o primeiro que chega marca `nome` (de quando a iteração começa até ele),
        só na primeira vez desta fala."""
        inicio = self.cronometro()
        for pedaco in pedacos:
            if nome not in self.tempos and pedaco:
                self.tempos[nome] = round((self.cronometro() - inicio) * 1000)
            yield pedaco

    def _registrar_tempos(self, estado: str, origem: str, por: str) -> None:
        etapas = " ".join(f"{nome}={ms}" for nome, ms in self.tempos.items())
        log.info("tempos: %s %s %s %s", estado, origem or "-", por, etapas)
        if por == "palavra" and self.ativacoes is not None:
            try:
                self.ativacoes.falou(estado, dict(self.tempos))
            # o disco que falha não derruba a fala; um valor fora da lista fechada (`ValueError`) é
            # defeito nosso, e vai alto ao log sem calar a placa
            except (OSError, ValueError) as exc:
                log.error("o log das ativações falhou: %s", type(exc).__name__)

    def _dizer(self, fala: str, ocultar: str = "", *, inteiro: bool = False) -> None:
        """Fala pelo motor e toca aqui. O código aberto (`ocultar`) nunca vai ao TTS, nem se o
        texto o trouxer por engano. Com `inteiro`, nada se corta: o motor recusa (413) o que não
        cabe, e a falha no meio do áudio ou do `aplay` sobe."""
        if ocultar:
            fala = re.sub(rf"(?<!\d){re.escape(ocultar)}(?!\d)", "····", fala)
        if fala.strip():
            with self._etapa("fala"):
                audio = self.motor.falar(fala if inteiro else fala[:MAX_FALA], inteiro=inteiro)
                self.tocar(self._marcando_o_primeiro(audio))

    def _turno(self, mensagem: str) -> Resultado:
        conversa = self._conversa()
        with self._etapa("turno"):
            resposta = self.motor.responder(conversa.pedido(mensagem))
        conversa.absorver(resposta, self.relogio())
        fala = texto_para_falar(resposta)
        if not conversa.codigo:
            self._dizer(fala)
            return Resultado("ok", "viking", fala)
        # Uma aprovação: os dois toques só valem para o que o dono ouviu inteiro (D26, D70). O
        # texto que não cabe, o áudio que parou e o `aplay` que morreu fecham a proposta.
        codigo, conversa.codigo = conversa.codigo, ""
        if len(fala) > MAX_FALA:
            self._avisar(NAO_LI_INTEIRO)
            return Resultado("erro", "viking", NAO_LI_INTEIRO)
        try:
            self._dizer(fala, ocultar=codigo, inteiro=True)
        except ErroDoMotor as exc:
            if exc.status == 413:
                self._avisar(NAO_LI_INTEIRO)
                return Resultado("erro", "viking", NAO_LI_INTEIRO)
            raise
        conversa.codigo = codigo
        conversa.codigo_ate = self.relogio() + JANELA_S  # um minuto depois de ele terminar de falar
        return Resultado("aguardando", "viking", fala)

    def _avisar(self, fala: str) -> None:
        """Um aviso curto, sem aprovação: se nem ele sai, o LED de erro basta."""
        try:
            self._dizer(fala)
        except (ErroDoMotor, ErroDoSom):
            pass

    def _com_a_vez(self, trabalho: Callable[[], Resultado], por: str = "botao") -> Resultado:
        if por not in POR:
            raise ValueError("quem abriu a fala está fora da lista")
        if not self._uma_por_vez.acquire(blocking=False):
            raise Ocupada("outra fala ainda está em curso")
        self.tempos = {}
        estado, origem = "falhou", ""
        try:
            with self._etapa("total"):
                try:
                    with self._etapa("interruptor"):
                        interruptor = self.ha.ligado()
                    if not interruptor.ligado:
                        resultado = Resultado("desligado", fala=interruptor.motivo)
                    else:
                        resultado = trabalho()
                except (ErroDoMotor, ErroDoSom) as exc:
                    resultado = Resultado("erro", fala=str(exc))
            estado, origem = resultado.estado, resultado.origem
            return resultado
        finally:
            # A vez se solta mesmo se o log falhar: presa, toda fala e todo `/acordou` seguintes
            # responderiam "ocupado" até reiniciar a ponte (a revisão do C4, 2026-12-12).
            try:
                self._registrar_tempos(estado, origem, por)
            finally:
                self._uma_por_vez.release()

    def acordou(self, aviso: palavra.Aviso) -> str:
        """A palavra acordou a placa: `ouvindo` (o interruptor ligado e o bipe tocado), `desligado`,
        `ocupado` (uma fala em curso; nada toca) ou `erro` (o bipe não saiu: a placa não grava). Não
        segura a vez depois de responder: o `/falar` que vem depois confere tudo de novo."""
        ms: int | None = None
        if not self._uma_por_vez.acquire(blocking=False):
            desfecho = "ocupado"
        else:
            try:
                inicio = self.cronometro()
                if not self.ha.ligado().ligado:
                    desfecho = "desligado"
                else:
                    try:
                        self.tocar([palavra.bipe()])
                        desfecho = "ouvindo"
                    except ErroDoSom:
                        desfecho = "erro"
                ms = round((self.cronometro() - inicio) * 1000)
            finally:
                self._uma_por_vez.release()
        log.info("acordou: %s %s", desfecho, ms if ms is not None else "-")
        if self.ativacoes is not None:
            try:
                self.ativacoes.acordou(aviso, desfecho, ms)
            except OSError as exc:  # o disco que falha não cala a placa
                log.error("o log das ativações falhou: %s", type(exc).__name__)
        return desfecho

    def falou(self, wav: bytes, por: str = "botao") -> Resultado:
        """Uma fala do aparelho (o WAV do botão ou o que a palavra abriu)."""

        def trabalho() -> Resultado:
            with self._etapa("ouvir"):
                texto = self.motor.ouvir(wav).strip()
            if not texto:
                return Resultado("vazio")
            with self._etapa("ha"):
                do_ha = self.ha.conversar(texto)
                if do_ha is None and (resto := sem_chamamento(texto)):
                    do_ha = self.ha.conversar(resto)  # "Vicky, acende…" → "acende…"
            if do_ha is not None:
                self._dizer(do_ha.fala)
                return Resultado("ok", "ha", do_ha.fala)
            self.conversa.codigo = ""  # uma fala nova fecha a aprovação aberta
            return self._turno(texto)

        return self._com_a_vez(trabalho, por)

    def tocou_duas_vezes(self) -> Resultado:
        """Os dois toques: aprova a proposta aberta desta conversa, se ainda estiver na janela."""

        def trabalho() -> Resultado:
            conversa = self.conversa
            codigo, ate = conversa.codigo, conversa.codigo_ate
            conversa.codigo = ""
            if not codigo or self.relogio() > ate:
                return Resultado("nada")
            return self._turno(f"confirma {codigo}")

        return self._com_a_vez(trabalho)


class PonteDoPC(Ponte):
    """A ponte da V2 (D85, D88): ouve no PC, pensa no Haiku e fala pelo TTS em fluxo, sem o motor e
    sem o agente de conversa do HA. O interruptor da voz continua conferido antes de tudo. As
    aprovações por dois toques não existem aqui (o cérebro novo não tem envio nem limpeza).

    Os tempos: `ouvir`; `pensar` (do começo da fala até a 1ª frase do cérebro, já com a casa
    acionada quando é o caso); `fala_inicio` (até o 1º áudio); `fala`; `total`."""

    def __init__(
        self,
        ouvido: Any,
        cerebro: Any,
        fala: Any,
        ha: HA,
        tocar: Callable[[Iterable[bytes]], int],
        relogio: Callable[[], float] = time.monotonic,
        cronometro: Callable[[], float] = time.monotonic,
        ativacoes: palavra.Ativacoes | None = None,
    ):
        super().__init__(None, ha, tocar, relogio, cronometro, ativacoes)  # type: ignore[arg-type]
        self.ouvido = ouvido
        self.cerebro = cerebro
        self.fala = fala

    def falou(self, wav: bytes, por: str = "botao") -> Resultado:
        def trabalho() -> Resultado:
            with self._etapa("ouvir"):
                texto = self.ouvido.ouvir(wav).strip()
            if not texto:
                return Resultado("vazio")
            frases = self._marcando_o_primeiro(self.cerebro.responder(texto), "pensar")
            with self._etapa("fala"):
                # pensar e o 1º áudio correm já, enquanto o tocador abre (a vigia leva ~0,5 s)
                audio = Adiantado(self._marcando_o_primeiro(self.fala.frases(frases)))
                try:
                    self.tocar(audio)
                finally:
                    audio.parar()
            return Resultado("erro" if self.cerebro.falhou else "ok", "viking")

        return self._com_a_vez(trabalho, por)

    def tocou_duas_vezes(self) -> Resultado:
        return self._com_a_vez(lambda: Resultado("nada"))


_FIM = object()


class Adiantado:
    """Os mesmos itens, produzidos numa thread desde já (quem os consome pode demorar a começar).
    Uma exceção de quem produz sobe em quem consome, na ordem em que aconteceu. `parar()` pede ao
    produtor que pare no próximo item e espera por ele: uma fala que acabou (até com erro do som)
    nunca deixa o cérebro trabalhando por trás e se cruzando com a fala seguinte (achado da revisão
    de 2026-12-12)."""

    def __init__(self, itens: Iterable[Any]):
        self._itens = iter(itens)
        self._fila: queue.Queue[Any] = queue.Queue()
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._produzir, daemon=True)
        self._thread.start()

    def _produzir(self) -> None:
        try:
            for item in self._itens:
                if self._parar.is_set():
                    break
                self._fila.put((item, None))
        except BaseException as exc:  # noqa: BLE001 - entregue a quem consome
            self._fila.put((_FIM, exc))
            return
        finally:
            fechar = getattr(self._itens, "close", None)
            if fechar is not None:
                fechar()
        self._fila.put((_FIM, None))

    def __iter__(self) -> Iterator[Any]:
        while True:
            item, erro = self._fila.get()
            if item is _FIM:
                if erro is not None:
                    raise erro
                return
            yield item

    def parar(self, prazo_s: float = 30.0) -> None:
        self._parar.set()
        self._thread.join(prazo_s)


def adiantado(itens: Iterable[Any]) -> Iterator[Any]:
    """`Adiantado` como um iterador simples (para quem não precisa parar o produtor)."""
    return iter(Adiantado(itens))
