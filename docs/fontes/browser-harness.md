# Browser Harness

- **Projeto:** https://github.com/browser-use/browser-harness
- **O que é:** CLI + daemon local que controla um Chrome real via Chrome DevTools Protocol (CDP); expõe
  primitivas (`page_info()`, `new_tab()`, `js()`, `wait_for_load()`) e também roda como servidor MCP
  próprio (`browser-harness-mcp`).
- **Versão validada:** 0.1.13 (ver `docs/arquitetura/browser-automation-stack.md` para o relatório
  completo de validação, feito em 2026-09-19).
- **Papel no projeto:** é a camada de execução de baixo nível das "mãos" do Viking. O Viking **não**
  fala com ele por MCP (esse caminho existiu e foi removido) — hoje é subprocesso → Jev
  (`jev_ultrafast.Agent`) → `browser_harness` (CDP direto) → Chrome. Ver
  `docs/arquitetura/viking-visao-e-arquitetura.md`, seção 4.2.
- **Achado crítico de confiabilidade:** o daemon pode reportar "vivo" com zero conexões ativas de
  navegador (`daemon alive != browser ready`). Health checks precisam verificar daemon vivo + conexão
  ativa + probe CDP bem-sucedido, não só o processo rodando. `browser-harness --doctor` expõe isso.
- **Boas práticas herdadas da validação:** perfil de Chrome dedicado + endpoint CDP fixo para uso não
  supervisionado (evitar depender do Chrome pessoal do usuário); cada tarefa cria sua própria
  aba/target, nunca reaproveita "a aba ativa atual".
- **Custo/licença:** não verificado neste repo além do necessário para os testes já feitos — conferir
  antes de uso em produção.

## Supervisão de saúde (implementada)

O achado de `daemon vivo != navegador pronto` está implementado em
`src/lifeos/browser/_jev_subprocess.py` (`preparar_navegador()`), que roda **antes** de qualquer
`Agent`, dentro do ambiente do Jev onde `browser_harness` é importável:

1. `ensure_daemon()`;
2. probe CDP real via `helpers.page_info()` — essa chamada é a que **reata** a conexão quando o
   daemon está de pé mas solto;
3. se falhar, checa `admin.daemon_browser_ready()` e faz um segundo probe (tentativa de reattach);
4. se ainda falhar, `admin.restart_daemon()` + `ensure_daemon()` + probe final;
5. se ainda assim falhar, levanta `browser-not-ready` → o usuário recebe uma mensagem clara em vez
   de um `_IPCResponseTimeout` cru.

Retentativas são **limitadas de propósito** (no máximo um reattach e um restart, sem laço infinito),
como o próprio relatório de validação recomenda. O runner emite um evento `health` com o estado
(`ok` / `reatado` / `reiniciado`); quando não é `ok`, o Viking avisa no terminal — assim uma partida
lenta tem explicação visível.

`_IPCResponseTimeout` herda de `TimeoutError`, então falhas de IPC no meio da tarefa (não no
preflight) caem no código de erro `harness_ipc`.

## No PC: o harness no WSL, o Chrome no Windows (W1b, 2026-12-03, D80)

Medido com o harness 0.1.13 (o que o Jev fixa) e o Chrome 158:

- **A porta fixa não vale no perfil padrão.** A página do Chrome diz que, desde o 136, os
  `--remote-debugging-port`/`--remote-debugging-pipe` "will no longer be respected if attempting to debug
  the default Chrome data directory" e pedem `--user-data-dir`
  (https://developer.chrome.com/blog/remote-debugging-port, lida em 2026-12-03).
- **O harness acha o Chrome de dois jeitos** (`daemon.py`, `get_ws_url`): pelo arquivo
  `DevToolsActivePort` de um perfil conhecido (no Linux, só os de `~/.config/…`; nunca o do Windows), ou
  por `BU_CDP_URL`/`BU_CDP_WS`. Do WSL, só o segundo serve.
- **O que funciona:** o Chrome do Windows aberto com `--remote-debugging-port=9335` e
  `--user-data-dir=%LOCALAPPDATA%\viking-chrome` (`scripts/chrome_viking.sh`), e
  `BU_CDP_URL=http://127.0.0.1:9335` no `.env` do Viking (o `ambiente_do_jev` repassa `BU_*`). O WSL em
  modo espelhado alcança o 127.0.0.1 do Windows. Não há o diálogo "Allow remote debugging": ele é do
  perfil de sempre.
- **O `doctor` no WSL** marca `[FAIL] chrome running` (procura o processo no Linux) mesmo com tudo certo.
  Leia `daemon alive` e `active browser connections`.
- **Sem a janela aberta,** a tarefa espera 30 s e falha com "BU_CDP_URL=… unreachable after 30s".
- **Não medido:** o perfil de sempre do dono pela caixa de `chrome://inspect/#remote-debugging` (Chrome
  144+), que do WSL pediria montar o `BU_CDP_WS` a partir do `DevToolsActivePort` do Windows a cada
  abertura.
