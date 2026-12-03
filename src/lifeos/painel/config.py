"""A configuração do painel: uma pasta só do dono, fora do repositório (D77, P2).

O que é segredo ou dado do dono mora em `~/.config/viking-painel/` (ou `VIKING_PAINEL_PASTA`): o
endereço e o token do Home Assistant, a lista **fechada** dos aparelhos que o painel mostra, e o
endereço da ponte de casa. A pasta é 700 e o arquivo 600, e o painel **recusa** abrir se estiverem
mais abertos: o token é o do usuário do dono no HA (D79) e vale como administrador.

A régua é a de `casa/config.py`, copiada de propósito: `casa/` é de outra sessão e muda sozinha.

Pode ter `from __future__ import annotations`: nada daqui é tool do Gemini.
"""

from __future__ import annotations

import json
import os
import re
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ARQUIVO = "painel.json"
INTERRUPTOR_PADRAO = "input_boolean.viking_voz"
# O que a "Casa" mostra (resposta do dono, 2026-12-03): só o que liga e desliga.
DOMINIOS = ("light", "switch", "input_boolean")
_ID = re.compile(r"[a-z_]+\.[a-z0-9_]+")
MAX_ENTIDADES = 24
MAX_NOME = 60


class ConfigInsegura(RuntimeError):
    """A pasta ou o arquivo está aberto para outros usuários, falta, ou tem um campo inválido. O
    texto é para o dono ler no terminal; nunca leva o token."""


class SemConfig(ConfigInsegura):
    """O arquivo ainda não existe: falta o `viking painel --preparar`."""


def pasta() -> Path:
    return Path(os.getenv("VIKING_PAINEL_PASTA", "~/.config/viking-painel")).expanduser()


def id_valido(texto: object, dominios: tuple[str, ...] = DOMINIOS) -> bool:
    """Um id de entidade do HA, inteiro, e de um domínio que o painel mostra. É o que entra na URL
    do pedido: nada com barra, ponto a mais, espaço ou maiúscula passa."""
    return (
        isinstance(texto, str)
        and _ID.fullmatch(texto) is not None
        and texto.split(".", 1)[0] in dominios
    )


@dataclass(frozen=True)
class Entidade:
    id: str
    nome: str


@dataclass(frozen=True)
class Config:
    ha_url: str
    ha_token: str
    entidades: tuple[Entidade, ...]
    interruptor: str
    ponte_url: str  # vazio: a ponte não está configurada
    ponte_certificado: str  # o caminho do certificado público da ponte (vazio: as CAs do sistema)
    base: Path

    def __repr__(self) -> str:  # o token nunca aparece num log nem num traceback
        return f"Config(base={self.base}, entidades={len(self.entidades)})"


def _fechado(caminho: Path, esperado: int) -> None:
    modo = stat.S_IMODE(caminho.stat().st_mode)
    if modo & 0o077:
        raise ConfigInsegura(
            f"{caminho} está com permissão {oct(modo)}: outros usuários deste computador leem. "
            f"Rode `chmod {oct(esperado)[2:]} {caminho}`"
        )


def _url(valor: Any, campo: str, *, vazio: bool = False) -> str:
    texto = str(valor or "").strip().rstrip("/")
    if not texto and vazio:
        return ""
    if not re.fullmatch(r"https?://[^\s/?#]+(/[^\s?#]*)?", texto):
        raise ConfigInsegura(f"o campo {campo} do {ARQUIVO} não é um endereço http(s)")
    return texto


def entidades_de(itens: Any) -> tuple[Entidade, ...]:
    """A lista fechada, conferida: cada id inteiro e de um domínio aceito, sem repetir."""
    if not isinstance(itens, list) or len(itens) > MAX_ENTIDADES:
        raise ConfigInsegura(f"o campo entidades do {ARQUIVO} tem de ser uma lista (até 24)")
    vistas: dict[str, Entidade] = {}
    for item in itens:
        ident = item.get("id") if isinstance(item, dict) else None
        if not id_valido(ident):
            raise ConfigInsegura(
                f"o {ARQUIVO} tem um aparelho com id inválido (aceitos: {', '.join(DOMINIOS)})"
            )
        assert isinstance(ident, str)
        nome = str(item.get("nome") or ident).strip()[:MAX_NOME] or ident
        vistas.setdefault(ident, Entidade(ident, nome))
    return tuple(vistas.values())


def montar(dados: Any, base: Path) -> Config:
    if not isinstance(dados, dict):
        raise ConfigInsegura(f"o {ARQUIVO} não é um objeto JSON")
    token = dados.get("ha_token")
    if not isinstance(token, str) or not token.strip():
        raise ConfigInsegura(f"{ARQUIVO} sem: ha_token")
    interruptor = str(dados.get("interruptor") or INTERRUPTOR_PADRAO)
    if not id_valido(interruptor, ("input_boolean",)):
        raise ConfigInsegura(f"o campo interruptor do {ARQUIVO} não é um input_boolean")
    certificado = str(dados.get("ponte_certificado") or "").strip()
    return Config(
        ha_url=_url(dados.get("ha_url"), "ha_url"),
        ha_token=token.strip(),
        entidades=entidades_de(dados.get("entidades", [])),
        interruptor=interruptor,
        ponte_url=_url(dados.get("ponte_url"), "ponte_url", vazio=True),
        ponte_certificado=str(Path(certificado).expanduser()) if certificado else "",
        base=base,
    )


def carregar(base: Path | None = None) -> Config:
    """A configuração conferida: a pasta 700, o arquivo 600, e os campos válidos."""
    base = base or pasta()
    arquivo = base / ARQUIVO
    if not arquivo.exists():
        raise SemConfig(f"falta {arquivo}: rode `viking painel --preparar`")
    _fechado(base, 0o700)
    _fechado(arquivo, 0o600)
    try:
        dados = json.loads(arquivo.read_text())
    except ValueError:
        raise ConfigInsegura(f"o {arquivo} não é JSON válido") from None
    return montar(dados, base)


def gravar(dados: dict[str, Any], base: Path | None = None) -> Path:
    """Grava o `painel.json` já com 600, numa pasta 700. Confere os campos antes (o mesmo `montar`
    que lê) e troca o arquivo de uma vez: nunca existe um instante aberto nem um arquivo pela
    metade."""
    base = base or pasta()
    montar(dados, base)
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(base, 0o700)
    novo = base / (ARQUIVO + ".novo")
    novo.unlink(missing_ok=True)
    descritor = os.open(novo, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descritor, "w") as saida:
        json.dump(dados, saida, ensure_ascii=False, indent=2)
        saida.write("\n")
    os.replace(novo, base / ARQUIVO)
    return base / ARQUIVO
