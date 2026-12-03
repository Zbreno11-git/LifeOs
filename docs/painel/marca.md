# O painel do Viking — a marca

> A paleta **Líquen**, escolhida pelo dono em 2026-12-03 entre três (Floresta, Fiorde, Líquen), vistas
> lado a lado na mesma tela. Os valores vivem em `tokens.css` (a fonte única); aqui fica o porquê e
> as regras de uso. O briefing está em `briefing.md`; a decisão, na D77.

## A ideia

Um painel calmo, verde-oliva escuro, com uma esfera viva no centro. A esfera é a única coisa que brilha
e se mexe; o resto é texto grande, molduras finas de HUD e nada de enfeite que não diga algo.

## A cor

Em OKLCH, matiz 115 (oliva) na base, e o acento amarelo-esverdeado (matiz 118). Contraste WCAG medido
em 2026-12-03 (`~/viking-painel/paletas/medir.py` no PC, fora do repo: converte OKLCH em sRGB e mede):

| Token | OKLCH | Hex | Sobre o fundo | Sobre a superfície | Uso |
|---|---|---|---|---|---|
| `--fundo` | 17,5% 0,02 115 | `#101207` | — | — | a tela |
| `--superficie` | 22% 0,025 115 | `#1a1c0e` | — | — | os resumos, os cartões |
| `--linha` | 35% 0,03 115 | `#3a3d2b` | 1,69:1 | 1,54:1 | **só enfeite** (as molduras); abaixo de 3:1 de propósito |
| `--texto` | 95% 0,015 110 | `#eff0e4` | 16,4:1 | 14,95:1 | o texto |
| `--texto-2` | 81% 0,03 110 | `#c2c3ad` | 10,54:1 | 9,61:1 | os rótulos, o texto de apoio, **a borda dos controles** |
| `--acento` | 88% 0,16 118 | `#cee560` | 13,57:1 | 12,37:1 | o que está ligado, a ação |

Pisos: texto 4,5:1; componente e contorno de controle 3:1. Todo texto passa de 9:1, menos a palavra "desligado" da esfera (5,22:1, apagada de propósito). A `--linha` não é
contorno de nada que se clica: o switch usa o `--texto-2` na borda.

**O contra, dito na escolha:** o oliva escuro pode parecer marrom num monitor ruim, e o acento amarelo
cansa se aparecer demais. Por isso o acento só marca o que está ligado e a ação principal, nunca um
título ou um enfeite.

## A esfera

| Estado | Cor | Hex | Contraste (fundo) | Movimento |
|---|---|---|---|---|
| pronto | 76% 0,10 125 | `#a2bc75` | 9,05:1 | respira devagar |
| ouvindo | 84% 0,13 80 | `#f7c15f` | 11,46:1 | abre e fica atento |
| pensando | 78% 0,09 175 | `#75cbb4` | 9,84:1 | gira mais rápido |
| falando | 92% 0,17 118 | `#dbf363` | 15,38:1 | pulsa com o volume da voz |
| erro | 72% 0,15 40 | `#f28058` | 7,22:1 | treme e para |
| desligado | 62% 0,02 115 | `#85887a` | 5,22:1 | parada, apagada |

- **Três sinais por estado:** a cor, o movimento e a palavra embaixo da esfera (Saira larga, maiúsculas
  espaçadas, na cor do estado). Quem não distingue cor lê a palavra.
- **O "ouvindo" é âmbar** (2026-12-03, ajuste do agente depois da escolha): na Líquen proposta ele era
  `oklch(88% 0.17 112)`, a 0,044 do "falando" em OKLab, ou seja, a mesma cor. Em âmbar a distância passou a
  0,132, e o par mais próximo agora é pronto/pensando, a 0,083, com matizes bem diferentes (125 e 175).
- **O "desligado" clareou** (2026-12-03, também do agente): a palavra do estado é texto, e a 56% de
  luz ela ficava em 4,09:1 sobre o fundo, abaixo dos 4,5:1. A 62% passa nas duas superfícies (5,22 e
  4,76:1) e segue a mais apagada.
- A esfera é um canvas: 420 pontos numa esfera de Fibonacci, com o brilho só nela. Com
  `prefers-reduced-motion`, ela fica parada.
- **Ela não mostra o texto falado** (o dono). Na P3, "falando" se mexe com o envelope de volume (o RMS por
  janela) do áudio que a ponte toca.

## O tipo

- **Saira**, na largura 125% (`font-stretch`), só na marca "VIKING", na hora, nos números, nos rótulos dos
  resumos e na palavra do estado. É a fonte "tecno" das referências.
- **Atkinson Hyperlegible** em todo o resto: feita para leitura com baixa visão.
- **O menor texto é 13 px** (`--t-rotulo`), e só nos rótulos em maiúsculas espaçadas, no `--texto-2`. O
  corpo é 16 px. A miniatura da escolha usava rótulos de ~11 px: no painel, não.
- As duas fontes são servidas pelo próprio painel (sem CDN, P1), com a licença conferida antes de entrar.

## As molduras de HUD

Cada resumo é um retângulo na `--superficie`, com raio de 4 px e **colchetes nos cantos** (10 px, linha de
1 px no `--texto-2`). Embaixo do rótulo (maiúsculas espaçadas), uma linha forte (`--t-destaque`) e uma de
apoio. Nada de grade de fundo, número correndo ou gráfico de enfeite.

## O ícone

Um capacete viking de frente, em formas chapadas, sobre um quadrado de cantos redondos no `--fundo`:
- a cúpula no `--acento`, com uma crista vertical discreta;
- a faixa da borda no `--esfera-pronto`, com dois rebites;
- o protetor do nariz no `--acento`;
- os dois chifres na cor de osso (o `--texto`), curvados para dentro.

Pedido do dono em 2026-12-03, quando instalou o painel como app do Chrome e a janela ficou sem ícone.

A fonte é `estatico/icone.svg` (64 × 64, sem texto). Ele lê como capacete até 16 px, conferido numa captura
em 16, 32, 192 e 512. Os PNGs do app, `icone-192.png` e `icone-512.png`, saem dele pelo Chrome do Windows,
numa captura com fundo transparente. Quem muda o SVG gera os PNGs de novo.

O `painel.webmanifest` aponta os três arquivos (`display: standalone`), e a CSP abre só o
`manifest-src 'self'`.

## O switch ON/OFF

64 × 32 px (o alvo de clique tem 44 px de altura com o rótulo ao lado). Desligado: a borda e a bolinha no
`--texto-2`, a palavra "OFF". Ligado: o fundo no `--acento`, a bolinha e a palavra "ON" no `--fundo`. O nome
do aparelho fica ao lado, sempre visível. Na V1 o switch só **mostra**; agir é na P4.

## O tom dos textos

Português simples e curto, como o Viking fala: "Luzes de Natal ligadas", "3 hoje · 2 tarefas", "daqui a
2 h". Nada de "sistema online", "núcleo ativo" ou outra fantasia de Jarvis. Um erro diz o que não deu e o
que fazer ("A agenda não respondeu. Tento de novo em 1 min."), e um dado que falta aparece **alto** ("sem
dado da casa"), nunca como uma lista vazia.
