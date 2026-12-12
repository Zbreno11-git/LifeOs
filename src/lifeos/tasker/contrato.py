"""A lista fechada das 12 ferramentas do Tasker (perfil `viking`), escrita aqui (T1, D90).

O que o Haiku vê sai daqui, nunca do `tools/list` do Tasker: no Haiku o começo da conversa não muda
(`AGENTS.md`), e o Tasker pode mudar com um `git pull` do lado de lá. A partida da sessão compara esta
lista com o `tools/list` real (`divergencias`); se divergir, o Tasker fica fora com uma linha alta no log.
`tests/test_tasker_contrato.py` faz a mesma comparação contra o servidor de verdade, com banco de teste.

Os nomes que o modelo vê seguem a spec do dono (`docs/integracoes/viking.md` do repo do Tasker, §4.1):
iguais aos do Tasker, menos `ver_hoje`, `buscar_no_tasker` e `desfazer_no_tasker`, que dizem de onde vêm.
As frases de erro do Tasker citam `mudar_lembrete` e `ultimas_acoes`, que ficam com o mesmo nome.

O formato é fechado **antes** da chamada (`conferir`): a ferramenta na lista, só as chaves dela, cada uma
do tipo dela e dentro do tamanho; um texto vazio num campo opcional é "não mude" e não vai. A recusa daqui
volta ao modelo sem chamar o Tasker. A trava de verdade é o servidor do Tasker; esta é a primeira.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Any

_TIPOS = {str: "string", int: "integer", bool: "boolean"}


@dataclass(frozen=True)
class Parametro:
    tipo: type
    obrigatorio: bool
    descricao: str
    maximo: int = 0  # str: o comprimento; int: o valor (com `minimo`)
    minimo: int = 0


@dataclass(frozen=True)
class Ferramenta:
    no_tasker: str
    descricao: str
    escreve: bool
    parametros: dict[str, Parametro] = field(default_factory=dict)


class Recusado(ValueError):
    """O pedido do modelo não cabe no formato: nada foi enviado ao Tasker. O texto vai ao modelo."""


_ID = "o id do cartão, que vem entre colchetes no fim de cada item de ver_hoje, buscar_no_tasker ou ver_projeto"
_QUANDO = (
    "quando avisar: 'amanhã 9h', 'sexta', 'hoje 15h', 'dia 20', '14/12 9h', 'semana que vem'. "
    "Para 'daqui a 2 horas' ou 'em 30 minutos', calcule pela linha [agora: …] e mande em ISO com o "
    "fuso, como 2026-12-14T15:30-03:00"
)
_REPETICAO = "'todo dia', 'toda segunda', 'dias úteis', 'todo dia 5', 'a cada 2 semanas'"

FERRAMENTAS: dict[str, Ferramenta] = {
    "ver_hoje": Ferramenta(
        "hoje",
        "Os lembretes do dono, no Tasker (o organizador dele): atrasado, hoje, próximos 7 dias, este "
        "mês e o que foi entregue na semana. Cada item termina com o id do cartão entre colchetes: "
        "use-o para concluir, mudar, adiar ou pular, e nunca o fale.",
        escreve=False,
    ),
    "listar_projetos": Ferramenta(
        "listar_projetos",
        "Os projetos do dono no Tasker, com a etapa, a pausa e quantos cartões há em cada coluna.",
        escreve=False,
        parametros={
            "incluir_pausados": Parametro(bool, False, "incluir os pausados (padrão: sim)"),
            "incluir_arquivados": Parametro(bool, False, "incluir os arquivados (padrão: não)"),
        },
    ),
    "ver_projeto": Ferramenta(
        "ver_projeto",
        "Tudo de um projeto do Tasker: a etapa, a ficha, as decisões, os cartões, as ideias e os "
        "próximos lembretes.",
        escreve=False,
        parametros={
            "projeto": Parametro(str, True, "o nome, o slug ou um apelido do projeto", maximo=80),
        },
    ),
    "buscar_no_tasker": Ferramenta(
        "buscar",
        "Procura em cartões, ideias, fichas e decisões do Tasker (sem acento e sem maiúscula). Use "
        "para achar o id de um lembrete que não está no ver_hoje.",
        escreve=False,
        parametros={"texto": Parametro(str, True, "o que procurar", maximo=120)},
    ),
    "historico_rotina": Ferramenta(
        "historico_rotina",
        "Feito, adiado e pulado de um lembrete que repete. Só quando o dono perguntar: o Viking não "
        "cobra.",
        escreve=False,
        parametros={
            "cartao": Parametro(str, True, "o id do cartão ou parte do título", maximo=120),
            "dias": Parametro(
                int, False, "quantos dias para trás (padrão: 30)", minimo=1, maximo=365
            ),
        },
    ),
    "ultimas_acoes": Ferramenta(
        "ultimas_acoes",
        'As últimas ações no Tasker, de quem fez ("você" é o Viking) e o id para desfazer. Na dúvida '
        "se uma escrita aconteceu, chame isto antes de repetir.",
        escreve=False,
        parametros={
            "limite": Parametro(int, False, "quantas (padrão: 10)", minimo=1, maximo=50),
        },
    ),
    "criar_lembrete": Ferramenta(
        "criar_lembrete",
        "Cria um lembrete no Tasker; ele avisa sozinho no Windows. Precisa de data: sem data, "
        'pergunte "pra quando?". Sem projeto, vai para a Rotina.',
        escreve=True,
        parametros={
            "titulo": Parametro(str, True, "curto, como o dono diria", maximo=200),
            "quando": Parametro(str, True, _QUANDO, maximo=80),
            "repeticao": Parametro(str, False, f"se repete: {_REPETICAO}", maximo=80),
            "projeto": Parametro(str, False, "o projeto a que o lembrete se liga", maximo=80),
        },
    ),
    "mudar_lembrete": Ferramenta(
        "mudar_lembrete",
        "Muda só o que vier: o título, a data e a hora (quando) ou a repetição. Não tira a data. Só a "
        "hora mantém o dia; só o dia mantém a hora. repeticao='não repete' tira a repetição.",
        escreve=True,
        parametros={
            "cartao_id": Parametro(str, True, _ID, maximo=64),
            "titulo": Parametro(str, False, "o título novo", maximo=200),
            "quando": Parametro(str, False, _QUANDO, maximo=80),
            "repeticao": Parametro(
                str, False, f"a regra nova: {_REPETICAO} ou 'não repete'", maximo=80
            ),
        },
    ),
    "concluir_lembrete": Ferramenta(
        "concluir_lembrete",
        "Marca o lembrete como feito. Se ele repete, conclui a vez de agora e segue para a próxima.",
        escreve=True,
        parametros={"cartao_id": Parametro(str, True, _ID, maximo=64)},
    ),
    "adiar_lembrete": Ferramenta(
        "adiar_lembrete",
        "Adia 10 minutos um lembrete que já chegou. Para outra data ou hora, use mudar_lembrete.",
        escreve=True,
        parametros={"cartao_id": Parametro(str, True, _ID, maximo=64)},
    ),
    "pular_hoje": Ferramenta(
        "pular_hoje",
        "Pula a vez de hoje de um lembrete que repete.",
        escreve=True,
        parametros={"cartao_id": Parametro(str, True, _ID, maximo=64)},
    ),
    "desfazer_no_tasker": Ferramenta(
        "desfazer",
        'Desfaz uma ação do próprio Viking no Tasker; o id vem como "(ação …)" no fim de cada '
        "escrita, ou em ultimas_acoes. Desfazer um desfazer refaz.",
        escreve=True,
        parametros={"acao_id": Parametro(str, True, "o id da ação", maximo=64)},
    ),
}


def conferir(nome: str, argumentos: Any) -> tuple[Ferramenta, dict[str, Any]]:
    """(a ferramenta, os argumentos limpos) ou `Recusado`. Nada aqui fala com o Tasker."""
    ferramenta = FERRAMENTAS.get(nome)
    if ferramenta is None:
        raise Recusado(f"ferramenta desconhecida: {nome}")
    if not isinstance(argumentos, dict):
        raise Recusado("os argumentos vêm num objeto")
    sobra = sorted(set(argumentos) - set(ferramenta.parametros))
    if sobra:
        raise Recusado(f"argumento que {nome} não tem: {', '.join(map(str, sobra))}")
    limpos: dict[str, Any] = {}
    for chave, parametro in ferramenta.parametros.items():
        valor = argumentos.get(chave)
        if isinstance(valor, str) and parametro.tipo is str:
            valor = valor.strip()
            if not valor:
                valor = None  # vazio é "não mude": o campo não vai
        if valor is None:
            if parametro.obrigatorio:
                raise Recusado(f"falta {chave}")
            continue
        # `type(...) is` e não `isinstance`: True é um int para o Python, e não é um número aqui.
        if type(valor) is not parametro.tipo:
            raise Recusado(f"{chave} é {_TIPOS[parametro.tipo]}")
        if isinstance(valor, str) and len(valor) > parametro.maximo:
            raise Recusado(f"{chave} passa de {parametro.maximo} caracteres")
        if type(valor) is int and not parametro.minimo <= valor <= parametro.maximo:
            raise Recusado(f"{chave} vai de {parametro.minimo} a {parametro.maximo}")
        limpos[chave] = valor
    return ferramenta, limpos


def para_o_modelo() -> list[dict[str, Any]]:
    """As 12 no formato de ferramenta da Anthropic, numa ordem fixa (o começo da conversa não muda)."""
    saida = []
    for nome, ferramenta in FERRAMENTAS.items():
        propriedades: dict[str, Any] = {}
        for chave, p in ferramenta.parametros.items():
            esquema: dict[str, Any] = {"type": _TIPOS[p.tipo], "description": p.descricao}
            if p.tipo is str:
                esquema["maxLength"] = p.maximo
            elif p.tipo is int:
                esquema |= {"minimum": p.minimo, "maximum": p.maximo}
            propriedades[chave] = esquema
        saida.append(
            {
                "name": nome,
                "description": ferramenta.descricao,
                "input_schema": {
                    "type": "object",
                    "properties": propriedades,
                    "required": [k for k, p in ferramenta.parametros.items() if p.obrigatorio],
                    "additionalProperties": False,
                },
            }
        )
    return saida


def _tipo_no_esquema(esquema: dict[str, Any]) -> str:
    """O tipo de um parâmetro no `inputSchema` do Tasker: `str | None` vem como `anyOf` com `null`."""
    if "type" in esquema:
        return str(esquema["type"])
    tipos = [str(o.get("type")) for o in esquema.get("anyOf", []) if o.get("type") != "null"]
    return tipos[0] if len(tipos) == 1 else "?"


def divergencias(reais: Iterable[tuple[str, dict[str, Any]]]) -> list[str]:
    """O que o `tools/list` do Tasker (nome, `inputSchema`) tem de diferente desta lista. Vazio = igual."""
    esperadas = {f.no_tasker: f for f in FERRAMENTAS.values()}
    vistas = dict(reais)
    achados = [f"o Tasker não tem {n}" for n in sorted(set(esperadas) - set(vistas))]
    achados += [f"o Tasker tem {n} a mais" for n in sorted(set(vistas) - set(esperadas))]
    for nome in sorted(set(esperadas) & set(vistas)):
        ferramenta, esquema = esperadas[nome], vistas[nome] or {}
        propriedades = esquema.get("properties") or {}
        if set(propriedades) != set(ferramenta.parametros):
            achados.append(f"{nome}: parâmetros {sorted(propriedades)}")
            continue
        exigidos = {k for k, p in ferramenta.parametros.items() if p.obrigatorio}
        if set(esquema.get("required") or []) != exigidos:
            achados.append(f"{nome}: obrigatórios {sorted(esquema.get('required') or [])}")
        for chave, p in ferramenta.parametros.items():
            tipo = _tipo_no_esquema(propriedades[chave])
            if tipo != _TIPOS[p.tipo]:
                achados.append(f"{nome}.{chave}: {tipo}")
    return achados
