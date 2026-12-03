# O painel do Viking no PC — os dados de verdade (P2)

Desde a P2 (D77, D79), `viking painel` sem `--demo` mostra os dados do dono. **Só lê**: nenhuma rota e
nenhum módulo de `src/lifeos/painel/` escreve, envia ou conclui nada (uma régua lê o código:
`tests/test_painel_real.py`). Agir pela tela é a P4.

## De onde vem cada seção

| Seção | Fonte | Guardado por | Quando falha, a tela diz |
|---|---|---|---|
| Agenda | o Google Calendar, com o token da agenda deste PC (`calendar.service.por_data(dia, sem_login=True)`) | 5 min | "falta o login da agenda neste PC" ou "a agenda não respondeu" |
| Lembretes | o `GET /lembretes` do motor da nuvem (o mesmo do `viking lembretes --nuvem`); lembrete sem prazo é tarefa | 2 min | "falta configurar a nuvem neste PC" ou "a nuvem não respondeu" |
| Casa | o Home Assistant: só as luzes e tomadas que o dono marcou, uma por pedido | 30 s | "falta configurar: viking painel --preparar", ou o motivo do HA |
| Aparelho | a ponte de casa (`GET /saude`, sem token) e o interruptor `input_boolean.viking_voz` do HA | 30 s | "falta o endereço da ponte…", ou "sem resposta do interruptor da voz" |
| Esfera (a voz) | sai do Aparelho já lido: "Pronto" com a ponte de pé e o interruptor ligado, "Desligado" quando não | — | "Sem sinal da voz" |

Até a P3 a esfera nunca diz "ouvindo", "pensando" ou "falando": não há estado de verdade para ler.

Uma falha fica guardada por 15 s, para uma fonte fora do ar não segurar cada pedido da página. Uma seção
fora do ar aparece **alta** ("Fora do ar", com o motivo), nunca como uma lista vazia. O motivo é sempre um
texto fixo do código: o endereço, o token e o erro cru da fonte não vão à tela nem ao log (o log leva só o
nome da classe do erro).

## O token do Home Assistant (D79)

O dono escolheu usar o token do usuário de sempre dele, que no HA vale como administrador. O que protege:

1. **Só `GET`.** `painel/ha.py` não sabe pedir outra coisa.
2. **Lista fechada.** O painel só pergunta por um aparelho que está no `painel.json` (ou o interruptor da
   voz), um por pedido, com o id conferido no formato e no domínio (`light`, `switch`, `input_boolean`)
   antes da rede. Ele nunca recebe o estado do resto da casa.
3. **A pasta fechada.** `~/.config/viking-painel/painel.json`, pasta 700 e arquivo 600. Se alguma das
   duas estiver aberta a outros usuários, o painel recusa ler.
4. **Nada na tela nem no log**, como acima. E o pedido não segue redirecionamento (o token iria a outro
   endereço).

A lista inteira de luzes e tomadas do HA é lida **só** no `viking painel --preparar`, no terminal do dono.

## Preparar (uma vez)

O HA mora no laptop de casa. O caminho recomendado é um encaminhamento SSH, para o token não viajar
aberto pela Wi-Fi. Num terminal, fica rodando:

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
- **Ainda não medido:** os dados de verdade ao vivo (o C5 da P2, que espera os segredos no PC).
