# O painel do Viking no PC — os dados de verdade (P2) e o que ele faz (P4)

Desde a P2 (D77, D79), `viking painel` sem `--demo` mostra os dados do dono. Desde a 1ª parte da P4 (D81,
2026-12-04) ele também **age**, só pelo clique do dono: liga e desliga as luzes e tomadas da lista e conclui
um lembrete. Desde a 2ª parte (D83, 2026-12-04) ele aprova ou recusa os pedidos que outra app fez pelo MCP
do Viking. Tudo o que escreve mora em `src/lifeos/painel/acoes.py`; os outros módulos de `painel/` só
leem (uma régua lê o código: `tests/test_painel_real.py`).

## De onde vem cada seção

| Seção | Fonte | Guardado por | Quando falha, a tela diz |
|---|---|---|---|
| Agenda | o Google Calendar, com o token da agenda deste PC (`calendar.service.por_data(dia, sem_login=True)`) | 5 min | "falta o login da agenda neste PC" ou "a agenda não respondeu" |
| Lembretes | desde a T1c (D90), o `hoje` do Tasker do dono, direto deste PC (`lifeos.tasker.hoje`: as seções e os itens na ordem dele; o que foi entregue na semana não entra). Antes, o `GET /lembretes` do motor | 2 min | "o Tasker não está neste computador", "o Tasker não respondeu" ou "o Tasker respondeu num formato inesperado" |
| Casa | o Home Assistant: só as luzes e tomadas que o dono marcou, uma por pedido | 30 s | "falta configurar: viking painel --preparar", ou o motivo do HA |
| Aparelho | a ponte de casa (`GET /saude`, sem token) e o interruptor `input_boolean.viking_voz` do HA | 30 s | "falta o endereço da ponte…", ou "sem resposta do interruptor da voz" |
| Esfera (a voz) | sai do Aparelho já lido: "Pronto" com a ponte de pé e o interruptor ligado, "Desligado" quando não | — | "Sem sinal da voz" |
| Pedidos (D83) | as propostas abertas do MCP (`calendario.apagar` e `calendario.reagendar`) na tabela `confirmacoes` do `viking.db` deste PC; a faixa só aparece com algum | 20 s | "os pedidos de aprovação não abriram", ou "um pedido de aprovação veio num formato inesperado" |

Até a P3 a esfera nunca diz "ouvindo", "pensando" ou "falando": não há estado de verdade para ler.

Uma falha fica guardada por 15 s, para uma fonte fora do ar não segurar cada pedido da página. Uma seção
fora do ar aparece **alta** ("Fora do ar", com o motivo), nunca como uma lista vazia. O motivo é sempre um
texto fixo do código: o endereço, o token e o erro cru da fonte não vão à tela nem ao log (o log leva só o
nome da classe do erro).

## O token do Home Assistant (D79)

O dono escolheu usar o token do usuário de sempre dele, que no HA vale como administrador. O que protege:

1. **Ler é só `GET`.** `painel/ha.py` não sabe pedir outra coisa. Agir (D81) é só
   `POST /api/services/homeassistant/turn_on` ou `turn_off`, em `painel/acoes.py`, com um `entity_id` só.
2. **Lista fechada.** O painel só pergunta por um aparelho que está no `painel.json` (ou o interruptor da
   voz), um por pedido, com o id conferido no formato e no domínio (`light`, `switch`, `input_boolean`)
   antes da rede. Ele nunca recebe o estado do resto da casa.
3. **A pasta fechada.** `~/.config/viking-painel/painel.json`, pasta 700 e arquivo 600. Se alguma das
   duas estiver aberta a outros usuários, o painel recusa ler.
4. **Nada na tela nem no log**, como acima. E o pedido não segue redirecionamento (o token iria a outro
   endereço).

A lista inteira de luzes e tomadas do HA é lida **só** no `viking painel --preparar`, no terminal do dono.

## O que o painel faz (D81, D83)

| No painel | O que acontece | O que protege |
|---|---|---|
| Clicar no interruptor de um aparelho da Casa | liga ou desliga na hora, sem confirmar (escolha do dono) | só um id da lista do `painel.json`, **nunca** o interruptor da voz (é do Aparelho); conferido antes da rede; o HA demorou mais de 5 s → "não sei se o aparelho mudou"; cada clique vai ao registro de ações (`viking registro`, origem `painel`) |
| O botão de concluir de um lembrete | o lembrete some, e o "Desfazer" fica 5 s na tela antes de o pedido sair | só um id no formato UUID; desde a T1c, o `concluir_lembrete` do Tasker pela fachada da voz (o registro de ações com a origem "painel"); a recusa do Tasker (um cartão do quadro) aparece como ele a escreveu |
| Nada (sozinho) | um lembrete atrasado há mais de 7 dias é concluído e sai da lista | nunca uma tarefa (sem prazo); até 20 por leitura; o que falhar continua na lista |
| "Aprovar" num pedido (D83) | o pedido some e o "Desfazer" fica 5 s; depois o painel executa pelo mesmo `executar_aprovado` do `viking aprovar` (gasta o código uma vez, relê o evento e recusa se ele mudou), com a origem `mcp` no registro | o **código nunca sai do processo do painel**: a página só conhece o id da proposta, e o código é achado na hora entre os abertos; um id fora da lista (ou de uma proposta do chat) é recusado antes de tocar no código; sem o login da agenda neste PC, nada é feito; o Google falhou depois de enviar → "não sei se o evento mudou" |
| "Recusar" num pedido | fecha **só** aquele pedido, na hora, e o registra como recusado | o mesmo id conferido; os outros pedidos continuam abertos |

**O risco que o dono aceitou (D83):** uma app do PC que fala com o MCP do Viking e também alcança a página
do painel pode aprovar o próprio pedido. O `viking aprovar` continua exigindo um terminal. A D83 diz o que
reabre isso.

As rotas de ação (`POST /acao/casa`, `/acao/lembrete` e `/acao/pedido`) só aceitam um pedido da página
deste painel: a `Origin` tem de ser a dele, o corpo JSON, e o cabeçalho `X-Viking-Ficha` tem de trazer o segredo que o
processo sorteou ao subir e pôs na página. Sem os três: 403 e nada acontece. Depois de reiniciar o painel,
uma página aberta antes diz "pedido recusado: recarregue o painel". O modelo não alcança nada disso: o
painel não é tool. E desde a D83 o navegador do Viking (o Jev, guiado pelo modelo) recusa todo endereço
local (`localhost`, `127.0.0.1` e as formas antigas dele, a rede de casa), no início e a cada passo, sem
liberação por lista: uma página com injeção não o leva até a página do painel.

## Voltar sozinho

    bash scripts/painel_servicos.sh instalar

Cria duas unidades `systemd --user`: `viking-painel` (a 8770, o log em `~/viking-painel/painel.log`) e
`viking-ha-tunel` (o encaminhamento SSH abaixo, o mesmo que a ponte da W2 usa). Com o "linger" ligado, as duas
sobem quando o WSL liga, sem precisar de um terminal aberto. `estado` diz se estão de pé; `tirar` desfaz.

## Preparar (uma vez)

O HA mora no laptop de casa. O caminho recomendado é um encaminhamento SSH, para o token não viajar
aberto pela Wi-Fi. Com o `painel_servicos.sh` instalado, ele já roda sozinho; sem ele, num terminal:

    ssh -N -L 127.0.0.1:8124:127.0.0.1:8123 home-server

Em outro:

    viking painel --preparar
    viking painel --conferir

O `--preparar` pergunta o endereço do HA (Enter usa o do encaminhamento), o token (colado sem eco), quais
luzes e tomadas entram, o endereço da ponte e, se ela for HTTPS, o caminho do certificado público dela
copiado para este PC. Se o HA não responder, nada é gravado. O `--conferir` pergunta a cada fonte uma vez e
diz "ok" ou o motivo, só com contagens.

O endereço do HA, o da ponte e o token são dados do dono: nunca entram no repositório.

## Como foi conferido

- `python scripts/mutacoes.py painel`: 36 mutações, todas mortas pelo teste esperado (2026-12-03).
- `scripts/painel_larguras.py URL PASTA --fora`: a página com as 4 seções fora do ar em 390, 560, 960, 1100
  e 1920 px, sem texto vazando e com o menor contraste em 5,22:1 (2026-12-03).
- **Ao vivo, com o dono (2026-12-04, o C5 da P2):** a agenda, os lembretes e a casa com dado real ("os dados
  parecem certos"); o Aparelho declarado "falta o endereço da ponte" até a W2 pôr a ponte no PC; a 1ª carga
  entre 2,1 e 3,0 s depois de reiniciar (6,7 s na vez em que a limpeza concluiu 3 lembretes); a `/faixa` e a
  `/agora` abaixo de 5 ms.
- **As ações (2026-12-04):** `python scripts/mutacoes.py painel` com 49 de 49 mortas; `scripts/painel_agir.py`
  (os cliques no navegador contra o demo, em 390 e 1920 px) com 0 problemas; ao vivo, o dono ligou e desligou
  a tomada pelo painel, e a limpeza concluiu os 3 lembretes de teste. Os cliques de teste rodam **só contra o
  demo** (a 8771); os scripts da P1 (`painel_conferir.py`, `painel_cliques.py`) apontam para ela.
