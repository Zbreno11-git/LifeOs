"""A bancada de modelos da V1 (D87): as frases do dono em modelos do Gemini e do Claude, lado a lado.

Para cada modelo e cada frase, mede (com a conexão já aquecida, como num processo que fica de pé):
- `acao`: do pedido até a 1ª chamada de ferramenta (o momento em que a casa poderia agir);
- `fala`: do pedido até a 1ª palavra da resposta falada (depois da ida e volta da ferramenta, se houve);
- `total`: até o fim;
e confere a resposta por uma régua simples (a ferramenta certa, a palavra que tem de aparecer).

A casa e a agenda são **inventadas** (nada toca o HA nem o Google). A busca na web mede só o tempo: o
texto da busca do Gemini não se guarda nem se mostra (os termos do Grounding, AGENTS.md), e o do Claude
fica fora pela simetria. As respostas das outras frases vão a um arquivo fora do repo, para o dono ler.

Gasta de verdade (centavos): rode só com o ok do dono. O SDK do Claude não está no lock do Viking:

    uv run --with anthropic python scripts/bancada_modelos.py [--vezes 3] [--so NOME,NOME]

As chaves vêm do `.env` (`GEMINI_API_KEY`, `ANTHROPIC_API_KEY`); nenhuma é impressa.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from lifeos import config
from lifeos.assistant.turno import VERSAO_DA_API  # carrega o `.env`

FUSO = ZoneInfo("America/Sao_Paulo")
SAIDA = Path.home() / "viking-bancada"

# As luzes de natal começam desligadas: na rodada de 2026-12-12 10:39 elas estavam "ligado", e o
# Sonnet e o Opus responderam "já estão ligadas" sem chamar a ferramenta (certo, e a régua contou erro).
CASA = [
    ("switch.luzes_natal", "luzes de natal", "sala", "desligado"),
    ("light.estudio_1", "luz do estúdio 1 (NEEWER)", "estúdio", "desligado"),
    ("light.estudio_2", "luz do estúdio 2 (NEEWER)", "estúdio", "desligado"),
    ("switch.tomada_mesa", "tomada da mesa", "estúdio", "ligado"),
    ("switch.luz_quarto", "luz do quarto", "quarto", "desligado"),
]
AGENDA_FALSA = {
    "eventos": [
        {"inicio": "10:00", "fim": "10:30", "titulo": "call com o time"},
        {"inicio": "15:00", "fim": "16:00", "titulo": "dentista"},
    ]
}


def sistema() -> str:
    agora = datetime.now(FUSO)
    linhas = "\n".join(f"- {i} | {n} | {c} | {e}" for i, n, c, e in CASA)
    return (
        "Você é o Viking, o assistente de voz da casa do dono. Responda em português do Brasil, em "
        "no máximo duas frases curtas, sem markdown e sem listas, como numa conversa falada. Seja "
        "direto e objetivo; não repita a pergunta. Para mudar algo na casa, chame `casa_agir` "
        "(uma chamada por aparelho, todas de uma vez); para a agenda, `agenda`. Depois de agir, "
        "confirme em poucas palavras.\n"
        f"Agora: {agora:%A, %d/%m/%Y, %H:%M}, São Paulo.\n"
        f"Aparelhos (id | nome | cômodo | estado):\n{linhas}"
    )


FERRAMENTAS = [
    {
        "name": "casa_agir",
        "description": "Liga, desliga ou ajusta o brilho de um aparelho da lista.",
        "parameters": {
            "type": "object",
            "properties": {
                "entidade": {"type": "string", "enum": [i for i, *_ in CASA]},
                "acao": {"type": "string", "enum": ["ligar", "desligar"]},
                "brilho": {"type": "integer", "description": "0 a 100, só para luzes"},
            },
            "required": ["entidade", "acao"],
        },
    },
    {
        "name": "agenda",
        "description": "Os eventos de um dia da agenda do dono.",
        "parameters": {
            "type": "object",
            "properties": {"dia": {"type": "string", "description": "AAAA-MM-DD"}},
            "required": ["dia"],
        },
    },
]


def executar(nome: str, _args: dict[str, Any]) -> dict[str, Any]:
    return AGENDA_FALSA if nome == "agenda" else {"ok": True}


def _chamou(acoes: list[tuple[str, dict]], entidade: str, acao: str) -> bool:
    return any(
        n == "casa_agir" and a.get("entidade") == entidade and a.get("acao") == acao
        for n, a in acoes
    )


@dataclass
class Caso:
    nome: str
    frase: str
    confere: Callable[[str, list[tuple[str, dict]]], bool]
    busca: bool = False


def _tem(*palavras: str) -> Callable[[str, list], bool]:
    return lambda texto, _a: any(p.lower() in texto.lower() for p in palavras)


CASOS = [
    Caso(
        "liga_natal",
        "liga as luzes de natal",
        lambda t, a: _chamou(a, "switch.luzes_natal", "ligar"),
    ),
    Caso(
        "o_que_ficou_ligado",
        "ficou alguma coisa ligada?",
        lambda t, a: not a and "mesa" in t.lower(),
    ),
    Caso(
        "cena_gravacao",
        "deixa o estúdio pronto pra gravar: as duas luzes do estúdio no máximo e apaga as de natal",
        lambda t, a: (
            _chamou(a, "light.estudio_1", "ligar")
            and _chamou(a, "light.estudio_2", "ligar")
            and _chamou(a, "switch.luzes_natal", "desligar")
        ),
    ),
    Caso(
        "agenda_amanha",
        "o que eu tenho amanhã?",
        # a call é às 10:00: "dez e meia" (medido no gemini-lite em 2026-12-12) é erro
        lambda t, a: "dentista" in t.lower() and "meia" not in t.lower(),
    ),
    Caso("capital", "qual é a capital da Austrália?", _tem("camberra", "canberra")),
    Caso("ceu_azul", "me explica em duas frases por que o céu é azul", _tem("luz", "azul")),
    Caso(
        "conta_horario",
        "se eu saio de casa às 7h40, levo 35 minutos até o escritório e a reunião é às 8h20, "
        "chego a tempo? quanto sobra?",
        _tem("5 minutos", "cinco minutos"),
    ),
    Caso(
        "conta_kwh",
        "tenho 3 lâmpadas de 9 watts ligadas 6 horas por dia; quanto isso dá em kWh num mês de 30 "
        "dias?",
        _tem("4,86", "4.86", "oito seis"),
    ),
    Caso("busca", "quanto está o dólar hoje?", lambda t, a: bool(t.strip()), busca=True),
]


@dataclass
class Medida:
    acao: float | None = None
    fala: float | None = None
    total: float = 0.0
    entrada: int = 0
    saida: int = 0
    texto: str = ""
    acoes: list[tuple[str, dict]] = field(default_factory=list)
    erro: str = ""


# --- Gemini -------------------------------------------------------------------------------------


@dataclass
class Gemini:
    nome: str
    modelo: str
    preco: tuple[float, float]
    pensar: dict[str, Any] | None = None  # o `ThinkingConfig`; None = o padrão do modelo

    def __post_init__(self) -> None:
        from google import genai

        self.genai = genai
        self.cliente = genai.Client(
            api_key=config.GEMINI_API_KEY,
            http_options=genai.types.HttpOptions(api_version=VERSAO_DA_API),
        )

    def _config(self, busca: bool):
        t = self.genai.types
        cfg: dict[str, Any] = {"system_instruction": sistema(), "max_output_tokens": 1024}
        if self.pensar is not None:
            cfg["thinking_config"] = t.ThinkingConfig(**self.pensar)
        if busca:
            cfg["tools"] = [t.Tool(google_search=t.GoogleSearch())]
        else:
            cfg["tools"] = [t.Tool(function_declarations=FERRAMENTAS)]
        return t.GenerateContentConfig(**cfg)

    def rodar(self, caso: Caso) -> Medida:
        t = self.genai.types
        m = Medida()
        conteudos: list[Any] = [t.Content(role="user", parts=[t.Part(text=caso.frase)])]
        inicio = time.perf_counter()
        for _volta in range(3):
            partes: list[Any] = []
            chamadas: list[Any] = []
            ultima_entrada = ultima_saida = 0
            for pedaco in self.cliente.models.generate_content_stream(
                model=self.modelo, contents=conteudos, config=self._config(caso.busca)
            ):
                agora = time.perf_counter() - inicio
                cand = (pedaco.candidates or [None])[0]
                for parte in (cand.content.parts if cand and cand.content else None) or []:
                    partes.append(parte)
                    if parte.function_call:
                        chamadas.append(parte.function_call)
                        if m.acao is None:
                            m.acao = agora
                    elif parte.text and not parte.thought:
                        if m.fala is None:
                            m.fala = agora
                        m.texto += parte.text
                uso = pedaco.usage_metadata
                if uso and uso.prompt_token_count:
                    ultima_entrada = uso.prompt_token_count
                    ultima_saida = (uso.candidates_token_count or 0) + (
                        uso.thoughts_token_count or 0
                    )
            m.entrada += ultima_entrada
            m.saida += ultima_saida
            if not chamadas:
                break
            conteudos.append(t.Content(role="model", parts=partes))
            respostas = []
            for c in chamadas:
                args = dict(c.args or {})
                m.acoes.append((c.name, args))
                respostas.append(
                    t.Part.from_function_response(name=c.name, response=executar(c.name, args))
                )
            conteudos.append(t.Content(role="user", parts=respostas))
        m.total = time.perf_counter() - inicio
        return m


# --- Claude -------------------------------------------------------------------------------------


@dataclass
class Claude:
    nome: str
    modelo: str
    preco: tuple[float, float]
    esforco: str = "low"

    def __post_init__(self) -> None:
        import anthropic

        self.cliente = anthropic.Anthropic()

    def _ferramentas(self, busca: bool) -> list[dict[str, Any]]:
        if busca:
            return [{"type": "web_search_20260318", "name": "web_search", "max_uses": 2}]
        return [
            {"name": f["name"], "description": f["description"], "input_schema": f["parameters"]}
            for f in FERRAMENTAS
        ]

    def rodar(self, caso: Caso) -> Medida:
        m = Medida()
        mensagens: list[dict[str, Any]] = [{"role": "user", "content": caso.frase}]
        inicio = time.perf_counter()
        for _volta in range(4):
            with self.cliente.messages.stream(
                model=self.modelo,
                max_tokens=4000,
                system=sistema(),
                output_config={"effort": self.esforco},
                tools=self._ferramentas(caso.busca),
                messages=mensagens,
            ) as fluxo:
                for ev in fluxo:
                    agora = time.perf_counter() - inicio
                    if (
                        ev.type == "content_block_start"
                        and ev.content_block.type == "tool_use"
                        and m.acao is None
                    ):
                        m.acao = agora
                    elif ev.type == "text":
                        if m.fala is None:
                            m.fala = agora
                        m.texto += ev.text
                final = fluxo.get_final_message()
            m.entrada += final.usage.input_tokens
            m.saida += final.usage.output_tokens
            if final.stop_reason == "pause_turn":
                mensagens.append({"role": "assistant", "content": final.content})
                continue
            usos = [b for b in final.content if b.type == "tool_use"]
            if final.stop_reason != "tool_use" or not usos:
                break
            mensagens.append({"role": "assistant", "content": final.content})
            resultados = []
            for b in usos:
                args = dict(b.input) if isinstance(b.input, dict) else {}
                m.acoes.append((b.name, args))
                resultados.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": b.id,
                        "content": json.dumps(executar(b.name, args), ensure_ascii=False),
                    }
                )
            mensagens.append({"role": "user", "content": resultados})
        m.total = time.perf_counter() - inicio
        return m


# --- a rodada -----------------------------------------------------------------------------------

USD = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}


def modelos() -> list[Any]:
    from lifeos.custos import tarifa

    lite = tarifa("gemini-3.5-flash-lite")
    forte = tarifa("gemini-3.8-flash")
    return [
        Gemini("gemini-lite (hoje)", "gemini-3.5-flash-lite", lite),
        Gemini("gemini-lite mínimo", "gemini-3.5-flash-lite", lite, {"thinking_level": "minimal"}),
        Gemini("gemini-3.8 baixo", "gemini-3.8-flash", forte, {"thinking_level": "low"}),
        Claude("haiku-5.5 baixo", "claude-haiku-5-5", USD["claude-haiku-5-5"]),
        Claude("sonnet-5.5 baixo", "claude-sonnet-5-5", USD["claude-sonnet-5-5"]),
        Claude("opus-5.5 baixo", "claude-opus-5-5", USD["claude-opus-5-5"]),
    ]


def _mediana(valores: list[float | None]) -> str:
    vs = [v for v in valores if v is not None]
    return f"{statistics.median(vs):.2f}" if vs else "—"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--vezes", type=int, default=3)
    ap.add_argument("--so", default="", help="nomes de modelos, separados por vírgula")
    args = ap.parse_args()
    for var in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        if not os.getenv(var):
            print(f"falta {var} no .env")
            return 2

    escolhidos = [m for m in modelos() if not args.so or m.nome in args.so.split(",")]
    SAIDA.mkdir(mode=0o700, exist_ok=True)
    quando = datetime.now(FUSO)
    arquivo = SAIDA / f"{quando:%Y-%m-%d_%H%M}.md"
    linhas_respostas = [f"# Bancada de modelos — {quando:%Y-%m-%d %H:%M} (São Paulo)\n"]
    tabela: list[tuple[str, str, str, str, str, str, str]] = []
    gasto_total = 0.0

    for mod in escolhidos:
        try:
            mod.rodar(Caso("aquecer", "oi", lambda t, a: True))  # a conexão aberta, como de pé
        except Exception as exc:  # noqa: BLE001 - um modelo que falha não derruba a bancada
            print(f"{mod.nome}: não respondeu ({type(exc).__name__}: {str(exc)[:160]})")
            continue
        linhas_respostas.append(f"\n## {mod.nome}\n")
        for caso in CASOS:
            medidas: list[Medida] = []
            for _ in range(args.vezes):
                try:
                    medidas.append(mod.rodar(caso))
                except Exception as exc:  # noqa: BLE001
                    medidas.append(Medida(erro=f"{type(exc).__name__}: {str(exc)[:160]}"))
            certas = sum(1 for m in medidas if not m.erro and caso.confere(m.texto, m.acoes))
            gasto = sum(m.entrada * mod.preco[0] + m.saida * mod.preco[1] for m in medidas) / 1e6
            gasto_total += gasto
            tabela.append(
                (
                    mod.nome,
                    caso.nome,
                    _mediana([m.acao for m in medidas]),
                    _mediana([m.fala for m in medidas]),
                    _mediana([m.total for m in medidas if not m.erro]),
                    f"{certas}/{len(medidas)}",
                    f"{gasto / len(medidas) * 1000:.3f}",
                )
            )
            print(" | ".join(tabela[-1]), flush=True)
            if not caso.busca:
                linhas_respostas.append(f'\n**{caso.nome}** — "{caso.frase}"\n')
                for m in medidas:
                    feito = "; ".join(
                        f"{n}({json.dumps(a, ensure_ascii=False)})" for n, a in m.acoes
                    )
                    linhas_respostas.append(
                        f"- {m.erro or m.texto.strip().replace(chr(10), ' ')}"
                        + (f"  ⟶ {feito}" if feito else "")
                    )

    cab = "| modelo | frase | ação (s) | 1ª palavra (s) | total (s) | certas | US$/1000 falas |"
    corpo = "\n".join("| " + " | ".join(linha) + " |" for linha in tabela)
    resumo = (
        f"{cab}\n|---|---|---|---|---|---|---|\n{corpo}\n\n"
        f"Medianas de {args.vezes} rodadas; gasto desta bancada: US$ {gasto_total:.4f}."
    )
    arquivo.write_text(resumo + "\n\n" + "\n".join(linhas_respostas) + "\n")
    arquivo.chmod(0o600)
    print("\n" + resumo)
    print(f"\nAs respostas, para ler: {arquivo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
