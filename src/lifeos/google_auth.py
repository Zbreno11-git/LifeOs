"""Login OAuth do Google, compartilhado pelo calendário e pelo Gmail.

Cada serviço tem o próprio arquivo de token (o do Gmail em `google_token_gmail.json`): um login do
Gmail que falhe ou seja revogado não derruba o calendário. O `client_secret` é um só
(`GOOGLE_CREDENTIALS_PATH`), do mesmo app OAuth. Ver docs/fontes/google-calendar-api.md.

Duas conferências que a biblioteca não faz sozinha (medido em 2026-09-26):
- `Credentials.from_authorized_user_file(caminho, scopes)` guarda os escopos **pedidos**, e
  `has_scopes()` compara com eles — daria sempre verdadeiro. Quem diz para o que o token serve é o
  campo `scopes` gravado no próprio arquivo.
- Na tela do Google dá para desmarcar uma permissão e concluir o login mesmo assim; o que foi
  concedido de fato vem em `granted_scopes`.
"""

from __future__ import annotations

import json
import os
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from google.auth.exceptions import RefreshError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from lifeos import config
from lifeos.config import GOOGLE_CREDENTIALS_PATH


class PermissaoNaoConcedida(PermissionError):
    """O login terminou sem uma permissão que o Viking pediu (desmarcada na tela do Google)."""


def _escopos_do_arquivo(token_path: Path) -> set[str]:
    try:
        info = json.loads(token_path.read_text())
    except (OSError, ValueError):
        return set()
    escopos = info.get("scopes") if isinstance(info, dict) else None
    if isinstance(escopos, str):
        escopos = escopos.split()
    return set(escopos or [])


def _gravar_token(token_path: Path, conteudo: str) -> None:
    token_path.parent.mkdir(parents=True, exist_ok=True)
    # 600: o refresh token dá acesso à conta; só o dono lê. `os.open` só aplica o modo a arquivo
    # novo, então o `chmod` cobre o token que já existia com 644.
    descritor = os.open(token_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descritor, "w") as arquivo:
        arquivo.write(conteudo)
    os.chmod(token_path, 0o600)


def credenciais(scopes: list[str], token_path: Path) -> Credentials:
    """Token válido para `scopes`: reaproveita o salvo, renova, ou abre o login no navegador."""
    creds = None
    if token_path.exists() and set(scopes) <= _escopos_do_arquivo(token_path):
        creds = Credentials.from_authorized_user_file(str(token_path), scopes)
    if creds and creds.valid:
        return creds

    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except RefreshError:
            # Revogado ou vencido de vez (senha trocada, acesso removido na conta Google). Sem
            # isto o token morto ficava no disco e toda tentativa, inclusive `--login`, falhava
            # igual: o único conserto era apagar o arquivo à mão.
            creds = None
    if not (creds and creds.valid):
        if not GOOGLE_CREDENTIALS_PATH.exists():
            raise FileNotFoundError(
                f"Credenciais OAuth não encontradas em {GOOGLE_CREDENTIALS_PATH}. "
                "Ver docs/fontes/google-calendar-api.md."
            )
        flow = InstalledAppFlow.from_client_secrets_file(str(GOOGLE_CREDENTIALS_PATH), scopes)
        creds = flow.run_local_server(port=0)
        concedidos = getattr(creds, "granted_scopes", None)
        faltando = set(scopes) - set(concedidos) if concedidos is not None else set()
        if faltando:
            raise PermissaoNaoConcedida(
                "O login terminou sem a permissão pedida (" + ", ".join(sorted(faltando)) + "). "
                "Refaça e deixe a caixa dessa permissão marcada na tela do Google."
            )

    _gravar_token(token_path, creds.to_json())
    return creds


def credenciais_sem_login(scopes: list[str], token_path: Path) -> Credentials | None:
    """O token salvo, renovado em silêncio se venceu; nunca abre o login. Para conferências que não
    podem interromper o dono (o aviso de fuso na abertura do chat). Só com o token válido o aviso
    nunca aparecia: o token vence em 1 h, e no Mac o chat abriu 2 h depois do último uso."""
    if not (token_path.exists() and set(scopes) <= _escopos_do_arquivo(token_path)):
        return None
    creds = Credentials.from_authorized_user_file(str(token_path), scopes)
    if not creds.valid and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:  # noqa: BLE001 - renovação recusada (ou sem rede): sem aviso, sem login
            return None
        # Grava o renovado, como `credenciais`: o painel confere a agenda por aqui antes de aprovar
        # um pedido (D83), e o executor relê o token do disco; vencido lá, ele renovaria de novo, e
        # uma recusa nessa 2ª vez abriria o login dentro do painel, com o código já gasto.
        try:
            _gravar_token(token_path, creds.to_json())
        except OSError:
            pass  # o token renovado vale em memória; gravar é só para o próximo leitor
    return creds if creds.valid else None


class TokenDaNuvemRecusado(RuntimeError):
    """O Google recusou renovar o token que mora no Secret Manager (revogado, ou o app mudou)."""


_NA_NUVEM: dict[str, Credentials] = {}
_TRAVA_DA_NUVEM = threading.Lock()


@dataclass(frozen=True)
class _TokenDaNuvem:
    nome: str  # como o dono o chama
    ler: Callable[[], str]  # o JSON do volume (`config`, o único leitor de segredo)
    subir: str  # o comando que sobe um novo, e de onde


def _tokens_da_nuvem() -> dict[Path, tuple[str, _TokenDaNuvem]]:
    """Os tokens que moram na nuvem, pelo caminho que o código do Mac usa para o mesmo token."""
    return {
        config.GOOGLE_TOKEN_PATH: (
            "agenda",
            _TokenDaNuvem(
                "da agenda",
                config.agenda_token,
                "`python scripts/nuvem.py segredo viking-agenda --executar`, no VPS",
            ),
        ),
        config.GMAIL_TOKEN_PATH: (
            "gmail",
            _TokenDaNuvem(
                "do Gmail",
                config.gmail_token,
                "`viking gmail --login` e `python scripts/nuvem.py segredo viking-gmail "
                "--executar`, no Mac",
            ),
        ),
        config.DRIVE_TOKEN_PATH: (
            "drive",
            _TokenDaNuvem(
                "do Drive",
                config.drive_token,
                "`viking backup --login` e `python scripts/nuvem.py segredo viking-drive "
                "--executar`, no Mac",
            ),
        ),
    }


def credenciais_da_nuvem(scopes: list[str], token_path: Path) -> Credentials:
    """Na nuvem (Sessões 10b e 10c, D59/D60): o token vem do segredo (um volume só de leitura),
    renova **em memória** e nunca é gravado; o login nunca abre (no motor ninguém clicaria, e o
    pedido ficaria pendurado). Moram lá o token da agenda (subido do VPS) e os do Gmail e do Drive
    (subidos do Mac: o VPS não guarda nenhum dos dois).

    Um objeto por token e por processo, com trava: duas threads do motor não renovam juntas."""
    conhecido = _tokens_da_nuvem().get(token_path)
    if conhecido is None:
        raise RuntimeError("na nuvem só há os tokens da agenda, do Gmail e do Drive")
    chave, token = conhecido
    with _TRAVA_DA_NUVEM:
        creds = _NA_NUVEM.get(chave)
        if creds is None:
            info = json.loads(token.ler())
            gravados = info.get("scopes") or []
            if isinstance(gravados, str):
                gravados = gravados.split()
            if not set(scopes) <= set(gravados):
                raise TokenDaNuvemRecusado(
                    f"o token {token.nome} na nuvem não tem a permissão pedida"
                )
            creds = Credentials.from_authorized_user_info(info, scopes)
            _NA_NUVEM[chave] = creds
        if not creds.valid:
            try:
                creds.refresh(Request())
            except RefreshError:
                _NA_NUVEM.pop(chave, None)
                raise TokenDaNuvemRecusado(
                    f"o Google recusou renovar o token {token.nome} na nuvem: suba um novo "
                    f"({token.subir})"
                ) from None
    return creds


def servico(api: str, versao: str, scopes: list[str], token_path: Path):
    if config.STORE == "firestore":  # na nuvem: o token do segredo, e nunca o login
        return build(api, versao, credentials=credenciais_da_nuvem(scopes, token_path))
    return build(api, versao, credentials=credenciais(scopes, token_path))
