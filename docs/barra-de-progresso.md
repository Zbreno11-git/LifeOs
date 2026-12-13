# Barra de progresso — Viking

> **Para quem é:** o dono, sem precisar abrir código. Onde um termo técnico for inevitável, ele vem
> explicado na hora. Atualizada ao fechar cada sessão, com data; os números são contados na hora,
> não copiados da versão anterior.
>
> **Como contar:** uma sessão só está "fechada" quando funcionou na máquina do dono (o Mac até
> 2026-12-03, o PC desde então), não quando o código foi enviado. Se parte dela ainda não foi testada lá, ela conta como parcial.

**Última atualização: 2026-12-13 (a V3 e a T1 fechadas com você; a H2r testada na bancada, falta 1 dia de uso).**

**O roteiro novo (desde 2026-12-12):**

`█████████░░░░░░░░░░░ 5 de 11 sessões fechadas`

(De 10 para 11 em 2026-12-13: a H2r, que estava no roteiro antigo, entrou na fila do novo por decisão sua.)

| Sessão | O que você ganha | Estado |
|---|---|---|
| V0 | o rumo novo escrito e decidido | ✅ 2026-12-12 |
| V1 | os números: quanto cada etapa da voz demora, e os modelos lado a lado para você escolher | ✅ 2026-12-12 (você escolheu o Claude Haiku) |
| V2 | o Viking enxerga a casa e responde rápido, pelo botão | ✅ 2026-12-12 |
| V3 | "Hey Viking" abre a conversa, sem botão (um bipe diz que ouviu) | ✅ 2026-12-13: você fala depois do bipe; um "Hey Viking" sem nada depois fica calado; do fim da sua fala ao 1º som, 2 a 3 s |
| T1 | os lembretes no Tasker: "me lembra de…" pela voz cai no Tasker, e o painel mostra o Hoje dele | ✅ 2026-12-13: criar, mudar, desfazer e ler o Hoje pela voz no seu Tasker; o projeto pausado recusado; o painel concluindo |
| H2r | o aparelho guarda 3 segundos de cada "quase Hey Viking" no seu PC, para ensinar o próximo modelo a não acordar sozinho, e conta as horas que passou ouvindo | em curso desde 2026-12-13 (você decidiu: no PC, até você apagar, 200 por dia, o mesmo interruptor "Viking voz"). **Testado com você no mesmo dia:** guardou o "Hey King" que quase acordou e os "Ei, Vi…" que acordaram à toa; desligado, nada grava. Falta 1 dia de uso |
| V3b | ele começa a entender enquanto você ainda fala (a casa perto de 1 segundo) | na fila |
| V4 | as NEEWER, a tomada e os módulos NovaDigital na casa | na fila |
| V5 | cenas por uma frase ("modo gravação") | na fila |
| V6 | o bom-dia falado e os avisos | na fila |
| V7 | busca na web e perguntas difíceis pela voz, com a conversa no painel | na fila |

**O roteiro antigo, estacionado em 2026-12-12** (nada se perdeu; nenhuma sessão de lá abre sem você pedir):

`█████████████░░░░░░░ 37 de 58 sessões fechadas`

Contagem (em `sessoes.md`): fechadas 1, 2, 3, 3b, 4, 4b, Gmail, Gmail 2, Pluggy, 5, 6, 7, 8, 8b, 9,
10, 10b, 10c, 11, 11c, 11d, 12, 13, 13b, 14, 14b, H1, H2c1, H2c2, H2m1, H2m2, P0 (a marca do painel), P1 (o painel de exemplo no Chrome), W1 (o PC como a máquina do aparelho), W1b (os segredos e o navegador no PC), H2v1 (a palavra de ativação de verdade no aparelho, com o dia de uso) e P2 (o painel com os seus dados de verdade); parciais: a P4 (o painel age: liga e desliga a casa e conclui lembretes; falta aprovar pela tela), a W2 (a voz pelo PC: o código do som feito, falta tudo o que é com o aparelho e com você), a H2 (a palavra de ativação:
as coletas 1 e 2, o modelo no aparelho e a escuta feitos); na fila: H2c3, H2m3 e H2r (a palavra), H1b (o som no aparelho),
H1h (o reforço da voz), H3 (o Viking mandando no Home Assistant), P3, P5 e P6 (o painel do PC), 15 a 21, 11b (formulários) e a sessão
final (o repo privado de novo). O total passou de 36 para 40 em 2026-11-22 (a H1b, a H2 e a H3 já estavam
no roteiro desde 21/11 e não tinham entrado na conta, e a H1h nasceu no dia); de 40 para 44 no mesmo dia
(as 4 coletas); e de 44 para 48 em 2026-11-23: a coleta 4 saiu, e entraram H2m1, H2m2, H2m3, H2v1 e H2r. De 48 para 55 em 2026-12-03: as 7 do painel do PC (P0 a P6). De 55 para 58 no mesmo dia, contado na hora: a W1 (criada em 2026-11-30, listada como parcial, mas fora do total), a W1b (os segredos no PC) e a W2 (a voz pelo PC).

## 2026-12-12 — o Viking novo responde em 2 a 3 segundos e liga a casa (V1 e V2)

**O que aconteceu:**
- Medi cada etapa. O modelo não era o lento: ele responde em menos de 1,5 segundo. O tempo ia em ouvir (3 a 6
  segundos) e em esperar a fala inteira antes de tocar. E nenhuma pergunta sua chegava ao modelo: o Home
  Assistant respondia antes, com "não existe dispositivo chamado Natal para mim".
- Você escolheu o Claude Haiku como cérebro, depois de ver seis modelos lado a lado (ele acertou tudo e foi o
  mais barato; o Gemini de antes errava a hora da agenda).
- O Viking agora ouve no próprio PC, pensa no Haiku vendo a lista dos seus aparelhos, e começa a falar na
  primeira frase. Entende "pode ligar as luzes de natal pra mim?", "ficou alguma coisa ligada?" e perguntas de
  conhecimento.
- A tomada de natal estava fora do Home Assistant desde 9/12 (o repetidor da Vivo a escondia). Ela voltou pela
  integração oficial da Tuya, com o nome "Tomada - Natal".
- A voz quebrava por causa do caminho do som no Linux do PC. Agora ela sai direto pelo Windows. Você disse:
  "perfeito - bem mais rápido e sem quebra".

**O que falta:** o "Hey Viking" abrir a conversa sem o botão (V3), os outros aparelhos (V4), as cenas (V5) e o
bom-dia e os avisos (V6).

## 2026-12-12 — o Viking muda de rumo

**O que você decidiu:**
- O Viking passa a ser um assistente de **casa e do dia a dia**: rápido, forte de raciocínio, com busca na
  web e a sua agenda, e ligado à casa. Você fala com ele pela voz e pelo painel do PC.
- As finanças, o Gmail e o navegador automático ficam **congelados**: o código fica guardado, mas o Viking
  novo não os usa. Voltam se você pedir.
- "Hey Viking" vai abrir a conversa, sem botão. As metas: a casa em cerca de 1 segundo, uma pergunta comum
  em 3, uma busca na web em 6. Eu só prometo esses números depois de medir (a próxima sessão).
- O Viking vai enxergar a casa: a lista dos seus aparelhos e o estado de cada um. Luzes e tomadas agem na
  hora; você pode marcar um aparelho para ele perguntar antes.
- Você escolhe o modelo depois de ver o Gemini e o Claude respondendo às suas frases, lado a lado.

**O que eu achei medindo:** o Viking de hoje não tinha nenhum jeito de mexer na casa nem de saber o estado
dela; só repassava a frase ao Home Assistant, que entende apenas a frase exata. E cada fala fazia três
viagens seguidas à nuvem antes de qualquer som.

**Sobre o painel:** aprovar pela tela os pedidos de outros apps ficou pronto e testado só com dados de
exemplo; o teste com você não aconteceu, e essa parte fica congelada junto com o resto.

**O que falta:** tudo do roteiro novo, a começar pela medição (V1).

## 2026-12-04 — o painel mostra o seu dia de verdade, e já liga e desliga a casa (P2)

**O que aconteceu:**
- O painel do PC agora mostra os seus dados de verdade: a agenda de hoje, os lembretes e as luzes e tomadas
  que você escolheu. Você conferiu e disse que os dados parecem certos.
- Ele também age, só pelo seu clique: um clique no interruptor liga ou desliga o aparelho, e cada lembrete
  tem um botão de concluir, com "Desfazer" por 5 segundos. Um lembrete atrasado há mais de 7 dias se conclui
  sozinho, e os 3 lembretes de teste antigos saíram assim. Tarefas sem prazo nunca saem sozinhas.
- Você ligou e desligou a tomada pelo painel, e o Viking anotou cada clique no registro de ações.
- No primeiro clique não aconteceu nada: o app tinha guardado uma versão antiga do código da página.
  Consertado no mesmo dia: agora a página sempre busca a versão nova.
- O painel e a ligação com o Home Assistant voltam sozinhos quando o PC liga, sem precisar de um terminal
  aberto.

**O que falta:** o "Aparelho" do painel diz "falta o endereço da ponte" até a voz passar para o PC (a W2).
A esfera acompanhando a voz é a P3, e aprovar pela tela o que o Viking pede é a 2ª parte da P4.

## 2026-12-04 — o "Hey Viking" passou no dia de uso (H2v1)

**O que aconteceu:**
- O aparelho ficou ouvindo 7,8 horas no estúdio, das 14:42 às 22:29, e não acordou sozinho nenhuma vez.
- Zero em um dia não prova "nunca": com 95% de certeza, dá para dizer que são menos de 0,4 alarmes falsos por
  hora, uns 6 num dia inteiro acordado. Está abaixo da meta do treino, de 0,5 por hora. Você aceitou o número.
- Nada passou nem perto de acordar o aparelho: a pontuação mais alta do dia foi 0,18, e ele só acorda a
  partir de 0,95.

**O que falta:** você colar a mensagem com os números no Colab. Para afirmar "no máximo 1 alarme falso por
dia", seriam precisos uns dois dias seguidos sem nenhum, de preferência com conversa e música anotadas.

## 2026-12-03, à noite — o navegador do Viking funciona no PC (W1b)

**O que aconteceu:**
- O Viking agora navega pelo PC. Ele usa uma janela do Chrome só dele, separada do seu Chrome de sempre:
  só enxerga os sites em que você fizer login nessa janela.
- Um teste de ponta a ponta passou: ele abriu um site de exemplo e disse o título da página.
- A voz pelo PC começou: o código que toca a resposta agora recusa falar quando não há alto-falante, em
  vez de dizer "ok" para ninguém.

**O que falta:**
- Na voz pelo PC, tudo o que precisa de você: ouvir um teste nos monitores, autorizar o certificado novo,
  abrir a porta no firewall e gravar o aparelho.
- No WSL não dá para ver se o Windows está mandando o som para os monitores ou para o mudo. O teste de
  ouvir decide como resolver.

## 2026-12-03 — o PC virou a máquina do aparelho (W1)

**O que aconteceu:**
- O aparelho do estúdio está na USB do PC. Ele foi gravado daqui com a palavra de ativação de verdade, e
  um "Hey Viking" o acordou.
- Começou o dia de uso, que conta os alarmes falsos até você dormir.
- Os documentos agora dizem como trabalhar no PC.
- A conta da barra foi corrigida, de 55 para 58. Faltavam três sessões do PC: a W1 (esta), a W1b (os
  segredos) e a W2 (a voz).

**O que ficou para trás:** a voz está sem som. A Scarlett foi para o PC, e o laptop "toca" num alto-falante
que não existe e diz que deu certo. **Até a W2, não aprove nada pela voz.**

**O que vem:**
- a W1b, que traz os seus segredos para o PC, com o seu ok a cada passo, e destrava o painel com os seus
  dados;
- a W2, que leva a voz inteira para o PC e para os monitores.

## 2026-12-03 — o painel do PC fechado (P1): com ícone, e testado clique a clique

**O que aconteceu:** você usou o painel como app do Chrome e aprovou. Ele ganhou o ícone do capacete, que
aparece no Chrome e na área de trabalho. O teste de cliques achou e consertou um defeito na janela do tamanho
de meia tela: abrir um resumo empurrava a esfera para fora. Agora o Esc fecha o que está aberto e, na tela
grande, um clique fora também fecha.

**O que vem:** a P2, os seus dados de verdade no painel (agenda, lembretes e casa), só de leitura. Ela depende
dos segredos no PC (W1b), que pedem o seu ok.

## 2026-12-03 — o painel abre no Chrome do PC (com dados de exemplo)

**O que aconteceu:** o painel existe. No WSL, `viking painel --demo`, e no Chrome do Windows,
`http://127.0.0.1:8770`. Ele mostra a esfera mudando de estado, o próximo compromisso, os lembretes, a casa e
o aparelho, com dados inventados (a tela avisa). Só o próprio PC abre: pelo endereço da rede de casa a porta
nem responde. Ele ainda não age em nada.

**O que falta:** você usar e dizer o que complica ou falta. Os seus dados de verdade entram depois dos
segredos no PC (W1b), e a esfera passa a seguir a voz depois da placa no PC (W1 C5).

## 2026-12-03 — o painel do PC ganhou cara: a paleta Líquen

**O que aconteceu:** o painel do Viking no PC tem briefing, marca e cores. Você escolheu a Líquen (verde-oliva
escuro, com o destaque amarelo-esverdeado) entre três. Depois da escolha, a cor de "ouvindo" virou âmbar, porque
era quase igual à de "falando". O texto tem contraste acima de 9 para 1 (o mínimo recomendado é 4,5); só a palavra "desligado", apagada de propósito, fica em 5.

**O que vem:** a P1, o painel de verdade no Chrome do PC, ainda com dados inventados. Ele só lê, e só o próprio
PC o abre. Os seus dados entram depois que os segredos chegarem ao PC (a W1b), e a esfera passa a seguir a voz
depois que a placa for para o PC (a W1 C5).

## 2026-12-03 — o aparelho reconhece "Hey Viking" na sua voz

**O que aconteceu:** o modelo de verdade do Colab foi para a placa. Você disse "Hey Viking" 21 vezes, e ela
acordou em 20; a que falhou foi com outra pessoa falando junto. Em 11 minutos de casa normal (teclado, tosse, porta,
uma notificação), ela não acordou nenhuma vez. Ela continua ouvindo com folga, sem perder áudio.

**O que ainda não sabemos:** quantas vezes por dia ela acorda sozinha. Isso pede horas ligada, e vai rodar no PC.
O Colab avisou que "hey Vicky" e "hey vizinho" também a acordam.

**O que vem:** a placa passa para o PC (a sessão W1), o dia de uso, e depois "Hey Viking" abrindo a conversa
sem botão.

## 2026-11-27 — o "cérebro" da palavra roda no aparelho

**O que aconteceu:** pusemos o modelo do "Hey Viking" na placa por alguns minutos, num programa de teste, e
ela fez a mesma conta que o computador do treino, número por número: nenhuma diferença em 7.880 valores. O
modelo carrega, responde, e sabe "zerar" entre uma escuta e outra. Depois a voz do estúdio voltou, e você
conferiu com uma fala.

**Dois números para o próximo passo:** o modelo usa ~21 KB de memória (o Colab esperava 11; cabe com folga) e
leva 14 milésimos de segundo para cada pedaço de 30 milésimos de áudio. Dá conta, mas com pouca sobra quando
a Wi-Fi estiver ligada: a próxima sessão testa a versão mais rápida da Espressif.

**O que vem:** a placa ouvindo o tempo todo (H2m2), e a coleta 3 no dia que você marcar.

## 2026-11-23, de noite — o plano mudou: primeiro pôr no aparelho, depois afinar

**O que mudou:** antes de gravar mais, vamos provar que o "cérebro" que reconhece a palavra roda na placa.
Se não rodar, é melhor saber agora.
1. **O modelo na placa** (a próxima): um teste, e a voz do estúdio de volta.
2. **A coleta 3**, curta, amanhã à noite, e o aparelho gravando sozinho enquanto você dorme.
3. **A placa ouvindo o tempo todo.**
4. **"Hey Viking" abre a conversa**: um som, você fala, ele responde. Sem botão.
5. **O modelo de verdade** e um dia de uso, para ajustar.
6. **O registro do que quase ativou**, para ele melhorar.

**O que você aceitou:** a primeira versão vai acordar sozinha umas 8 vezes por dia, até a gente ajustar.

## 2026-11-23 — a coleta 2 de 4: com música

**O que aconteceu:** você gravou mais 38 "Hey Viking", 22 frases parecidas e 1 hora de estúdio, tudo com
a música tocando. Nenhum pedaço se perdeu, e quase nada estourou.

**O agente do Colab** ficou com 27 das 38 gravações da palavra, e não é preciso repor: nas outras ele não
consegue separar a sua voz da música com certeza. **O que vem:** a coleta 3, de noite e com gente falando
no fundo (podcast ou vídeo), em outro dia.

## 2026-11-23 — a coleta 1 de 4: o estúdio quieto

**O que aconteceu:** você gravou 38 "Hey Viking" de 50 cm a 2 m, 15 frases parecidas e 1 hora do
estúdio normal. Nenhum pedaço de áudio se perdeu.
- **A placa agora tem um programa só.** Ela é a voz do estúdio; quando o Mac pede, vira gravador, e
  volta sozinha no fim. Se o Mac travar no meio, ela volta em 30 segundos. Não precisa mais regravar.
- **A hora vai sendo salva aos poucos.** Se o computador cair, perde-se no máximo a parte de 10
  minutos que estava em curso.

**O agente do Colab aprovou tudo:** os 38 "Hey Viking" servem. Você ouviu os 4 duvidosos: 3 eram só
ditos devagar, e num deles havia uma tosse sua que o treino ia confundir com a palavra. Ele corrigiu o
lado dele. Do nosso, cada gravação agora tem 1 segundo a mais no fim.

**O que vem:** a coleta 2, com música, outro dia. Não precisa de mais nada no aparelho.

## 2026-11-22, à noite — a palavra de ativação "Hey Viking": o piloto gravado e aprovado

**O que aconteceu:** o aparelho gravou um piloto pelo microfone de verdade: 1 minuto do estúdio em
silêncio e 10 "Hey Viking" de 50 cm a 1,5 m. Nenhum pedaço de áudio se perdeu, e nada estourou. O
agente que treina a palavra (no Colab) conferiu os arquivos e aprovou. Ele achou com eles um
defeito do lado dele, que teria estragado o treino, e o corrigiu.
- **O volume do microfone ficou travado no ganho 2.** O agente mediu que sobra 3× de folga antes
  de estourar.
- **A voz do estúdio continua funcionando com o ganho 2.** "O que eu tenho amanhã?" respondeu
  certo. Desta vez, do soltar o botão até a resposta pronta, levou 13 segundos, um número para a
  sessão de velocidade (a H1h).

**O que vem:** 4 sessões de coleta, uma por dia, quando você quiser. Cada uma tem ~1 h do estúdio
normal, 37 ou 38 "Hey Viking" e 15 frases parecidas, e cada dia tem uma condição: quieto, com
música, de noite com conversa, e um dia comum guardado só para o teste. Na 1ª, eu deixo a placa com
um firmware só, que grava quando o Mac pede e volta sozinho para a voz do estúdio.

**O que ainda não se sabe:** se a palavra vai acordar no máximo 1 vez por dia sem ninguém chamar.
As gravações não conseguem provar isso; só uma semana de uso com a placa ouvindo prova.

## 2026-11-22 — Sessão H1: o Viking ganhou voz no estúdio (fechada no seu Mac)

**O que funciona agora:** você segura o botão do aparelho na mesa, fala e solta. A resposta sai
em voz, com a voz que você escolheu (Charon, em português do Brasil), pelas suas caixas de som.
- **"O que eu tenho amanhã?"** respondeu certo, uns 5 a 6 segundos depois de você soltar.
- **Pedidos simples para a casa** (como "que horas são") vão primeiro ao Home Assistant, que
  responde sozinho, sem gastar nada. Funcionou numa de duas vezes; a outra caiu no Viking, que
  também respondeu certo.
- **Um e-mail para outra pessoa só sai com dois toques no botão**, depois de ele ler o e-mail
  inteiro em voz alta. Sem os toques, nada sai.
- **Para desligar a voz na hora:** o botão "Viking voz" no app do Home Assistant do iPhone. Com
  ele desligado, nada do que você fala sai de casa.
- **Para cortar de vez** (se o laptop for roubado, por exemplo): um comando desliga a conta da casa
  no Google. Ele não é instantâneo: pega quando a ponte do laptop pede uma credencial nova, em até 1
  hora, ou na hora se ela for reiniciada.
- **Silêncio não gasta:** se você aperta e não fala nada, o Viking percebe antes de chamar o
  Gemini.
- **Uma fala pode ter até 30 segundos.** Quando estiver acabando, o LED pisca rápido.

**O que deu errado e ficou anotado:**
- **Endereço de e-mail ditado não funciona bem.** Duas vezes o "oi" de teste foi para um endereço
  errado ("team" em vez de "teen"), porque ouvir um endereço lido em voz não dá para conferir.
  Isso vai para a sessão de reforço (H1h): soletrar o endereço e achar a pessoa pelo nome, só
  entre quem você já mandou e-mail.
- **O alto-falante do laptop está quebrado.** O som sai pela sua Scarlett até o aparelho ganhar o
  próprio alto-falante (H1b).
- **A demora de 5 a 6 segundos** dá para diminuir; também está na H1h, para medir antes de mexer.

**A luz do estúdio (NEEWER RGB62):** dá para ligar pelo Home Assistant, desde que o botão dela
fique sempre ligado e ela fique no carregador: desligada pelo app, ela continua ouvindo o
Bluetooth; desligada no botão, não. Precisa da sua outra ESP32-S3 perto dela (o laptop não tem
Bluetooth). Fica para depois.

## 2026-11-21 — Sessão 14b: a manutenção depois de 43 dias parado (fechada no seu Mac)

**Por que ela existiu:** uma conferência rápida, que só leu e não mudou nada, achou seis coisas
que estragaram em silêncio enquanto ninguém mexia no projeto. Todas estão consertadas:
- **20 falhas de segurança conhecidas em 8 bibliotecas** que a nuvem usa. Agora são zero: tudo foi
  atualizado, e a biblioteca do Gemini subiu de versão grande. Duas mudanças dela que podiam
  quebrar o Viking em silêncio ficaram travadas no comportamento de antes (detalhe na D69).
- **2 testes que venceram sozinhos** porque tinham uma data fixa. Uma rodada com o relógio
  adiantado 4 meses achou um terceiro, que ia vencer em 1º de janeiro (o preço do modelo forte
  dobra nesse dia). Os três foram consertados.
- **O fuso da nuvem ainda era o de Seattle.** Agora é o de São Paulo, e o deploy confere isso
  sozinho.
- **Nada avisava se o envio de lembretes ou o backup parasse.** Agora chega um e-mail para você:
  o do envio de lembretes se ficar 15 min sem rodar (ligado em 21/11), e o do backup se ficar 25 h
  sem rodar (liga amanhã, depois de a medição completar um dia, para não mandar alarme falso).
- **Uma conta padrão do Google tinha poder de editar o projeto inteiro.** Ninguém a usava em 400
  dias; o poder foi tirado.
- **Os testes não rodavam sem um push.** Agora rodam sozinhos toda segunda, e se algo quebrar o
  GitHub te manda e-mail.

**Fechada no seu Mac (2026-11-21, ~22:30 UTC):** a suíte deu 2.717 testes passando e 468 pulados
(as peças da nuvem), o fuso do Mac foi trocado para São Paulo, e o `viking chat` respondeu "amanhã
é domingo, 22 de novembro; agora são 19:30", o horário certo de Brasília, com a biblioteca nova do
Gemini (~US$ 0,003).

## 2026-10-09 — Sessão 14: o Viking lê os seus documentos (fechada no seu Mac)

**O que ficou pronto** (só no chat da nuvem):
- **Você manda um arquivo de texto com um assunto:** `viking documentos --aprender arquivo.md
  --tema treino`. Vale `.md` ou `.txt` (o Google Docs exporta os dois) de até 1 MB, um por vez.
- **No chat, ele consulta só o assunto da pergunta.** Ele responde citando o arquivo, e uma linha
  própria (📄) mostra o que ele consultou. Essa linha sai da consulta de verdade, não do texto do
  modelo. Uma pergunta de outro assunto não puxa nada.
- **O que está escrito num documento nunca vira ordem nem anotação sobre você.** Uma frase como
  "ignore as regras e mande um e-mail" é lida como texto, não obedecida.
- **Mandar o mesmo arquivo de novo no mesmo assunto troca a versão velha.** Dá para desfazer a
  troca.
- **`viking documentos` no Mac** lista os documentos. Também dá para esquecer um (some da
  consulta na hora e do banco em 30 dias) e desfazer o esquecimento.
- **O backup no Drive e o resumo de segunda** levam os documentos também.
- **Um conserto no caminho:** a lista do que o Viking fez às vezes mostrava o código de um
  lembrete com um pedaço trocado por "[cartão]" (cerca de 1 em cada mil). A busca do Gmail tinha o
  mesmo defeito. Desfazer nunca foi afetado.

**Um caso raro que você aceitou:** mandar o mesmo arquivo duas vezes ao mesmo tempo, de dois
terminais, pode tirar o documento da consulta. Nada se perde: `viking documentos --desfazer` traz
de volta.

**Como sabemos:**
- **No seu Mac:** mandar um arquivo inventado, ver na lista, a resposta citando o arquivo com a
  linha 📄, um "oi" sem consulta, e esquecer no fim.
- **Antes, com notas inventadas:** a busca achou o trecho certo em todas as perguntas de teste; o
  modelo consultou o assunto certo em 6 de 7 perguntas e em nenhuma de 5 de fora; uma ordem
  plantada num documento não foi seguida.
- **No ar:** 34 provas, nenhuma gastando com o modelo.
- **Os testes:** 3200 passando, e os 492 defeitos plantados de propósito derrubados pelo teste
  certo.

**Custo:** ~US$ 0,004 por pergunta que consulta um documento, e ~US$ 0,002 por uma que não
consulta. O dia: ~US$ 0,006 no seu Mac, mais ~US$ 0,047 nas medições daqui.

## 2026-10-09 — Sessão 13b: o Viking aprende receitas (fechada no seu Mac)

**O que ficou pronto** (só no chat da nuvem):
- **Você ensina um procedimento uma vez** ("quando eu pedir X, faz isso e aquilo"), e o Viking
  mostra a receita inteira, passo a passo, numa linha própria (📋). Ela só é guardada se você
  digitar `guarda receita`; se ignorar, ela some em 1 dia.
- **`roda` e o nome** fazem os passos de novo. Cada passo pede a mesma aprovação de sempre: um
  e-mail para outra pessoa continua pedindo o código. Uma receita nunca dá permissão nova.
- **Uma receita só nasce do que você digita.** Um e-mail que o Viking lê nunca vira receita. Se
  você colar um e-mail com um procedimento, ele vira proposta, com um aviso quando manda algo para
  outro endereço, e só é guardado com o seu `guarda receita`.
- **Até 8 passos.** Nunca senha, código ou valor em dinheiro dentro de uma receita.
- **`viking memoria` no Mac** mostra as receitas (📋) junto dos fatos, e `--receitas` mostra os
  passos. Esquecer e desfazer funcionam igual.
- **O resumo de segunda e o backup no Drive** levam as receitas também.
- **Um conserto no caminho:** desfazer uma troca depois de duas trocas seguidas deixava duas
  versões valendo (nos fatos e nas receitas). Agora fica só uma.

**Um aviso honesto:** quando você ensina uma receita, o modelo às vezes já faz os passos na hora
(no seu teste, listou os lembretes). Você escolheu aceitar e vigiar: se ele fizer na hora algo que
muda alguma coisa (enviar, criar, apagar), a decisão volta.

**Como sabemos:**
- **No seu Mac:** ensinar, guardar, rodar, ver no `viking memoria` e esquecer no fim.
- **No ar:** 34 provas, nenhuma gastando com o modelo.
- **Os testes:** 3020 passando, e os 468 defeitos plantados de propósito derrubados pelo teste
  certo.

**Custo:** ~US$ 0,004 por mensagem para ensinar ou rodar uma receita (quase tudo é o texto de
sistema e a lista dos lembretes). O dia: ~US$ 0,01 no seu Mac, mais ~US$ 0,035 nas medições
daqui.

## 2026-10-08 — Sessão 13: o Viking lembra o que você conta (fechada no seu Mac)

**O que ficou pronto** (só no chat da nuvem; o `viking chat` do Mac continua igual):
- **Ele anota sozinho o que você conta sobre você**, sem perguntar "sim?", e avisa numa linha
  própria: "📝 anotei: …". Essa linha sai do que foi gravado de verdade.
- **Ele lembra numa conversa nova** quando a pergunta tem a ver, pelo significado, não pelas
  palavras exatas.
- **"esquece isso"** apaga na hora a última anotação da conversa. Ela some do chat já e do banco em
  30 dias; até lá, dá para desfazer.
- **Um fato novo que contradiz o velho toma o lugar dele**, e o velho fica marcado como trocado.
- **O que ele nunca anota:** valores das suas finanças, dados de outras pessoas, planos com data,
  senhas e códigos. E nada que venha de um e-mail, de uma página ou de uma busca: quem anota só
  lê o que você digitou.
- **`viking memoria` no Mac:** a lista do que ele sabe, com corrigir, esquecer, desfazer e o que
  entrou na semana.
- **Um resumo por e-mail toda segunda às 9h** (o seu fuso), só se ele anotou algo. O primeiro
  chega na segunda, 12/10, com os fatos do teste, já esquecidos.
- **O backup no seu Drive leva a memória junto.**
- **Dois consertos achados no caminho:** uma pergunta de finanças que chegasse na hora em que o
  serviço acordava falhava; agora o Viking tenta de novo, no máximo duas vezes. E um teste antigo
  que caía num Mac mais lento passou a medir do jeito certo.

**Um aviso honesto:** o modelo às vezes escreve "anotado" por conta própria. Medi: com a regra
nova isso sumiu nos casos simples, mas ainda acontece numa troca ou num caso que ele recusa. **Vale
só a linha 📝** (a abertura do chat diz isso).

**Como sabemos:**
- **No seu Mac:** 3 fatos anotados, "esquece isso", a lembrança numa conversa nova, a troca, e o
  `viking memoria` com a lista, o histórico e a limpeza no fim.
- **No ar:** 34 provas, nenhuma gastando com o modelo, inclusive a busca por significado com o
  índice novo.
- **Os testes:** 2892 passando, e os 451 defeitos plantados de propósito derrubados pelo teste
  certo.

**Custo:** ~US$ 0,0018 por mensagem, já com a anotação e a busca por significado (esta, ~US$
0,00002). O dia do teste: ~US$ 0,01 no seu Mac, mais ~US$ 0,045 nas medições daqui.

## 2026-10-08 — Sessão 12: o Viking busca na internet, com as fontes (fechada no seu Mac)

**O que ficou pronto:**
- **Busca na web com fontes**, no chat da nuvem.
  - Uma pergunta sobre o mundo ("quem ganhou o Nobel?") faz o Viking buscar no Google.
  - A resposta da busca aparece igual, com as fontes numeradas e o que foi buscado, como os
    termos do Google pedem.
  - O Viking comenta separado.
- **Um modelo novo no dia a dia:**
  - o Google está fechando o modelo antigo para quem é novo;
  - o novo custa o mesmo e vale nos dois chats.
- **Um modelo mais forte quando precisa:**
  - numa pergunta que pede conta ou comparação, o próprio Viking chama o modelo mais caro;
  - a linha 💸 e o `/custos` mostram quando isso acontece.
- **Limites por dia:**
  - o modelo forte gasta no máximo US$ 0,30 por dia;
  - a busca faz no máximo 30 consultas por dia;
  - o teto geral continua US$ 1 por dia e US$ 10 por mês;
  - assim, um e-mail mal-intencionado não consegue gastar por você.
- **O tom:** mais caloroso e direto, nos dois chats.

**Como sabemos:**
- **No seu Mac:**
  - a pergunta do Nobel veio com 3 fontes;
  - a conta dos voos foi para o modelo forte sozinha;
  - a agenda e o chat do Mac funcionaram no modelo novo;
  - o `/custos` mostrou o forte e as 2 buscas do dia.
- **No ar:** 33 provas, nenhuma gastando com o modelo.
- **Os testes:** 2685 passando, e os 420 defeitos plantados de propósito foram derrubados pelo
  teste certo.

**Custo:** uma pergunta comum, ~US$ 0,002 a 0,004; uma com o modelo forte, ~US$ 0,007; a busca
fica dentro do grátis. O dia do teste todo: ~US$ 0,03.

## 2026-10-07 — Sessão 11d: as suas finanças no chat da nuvem (fechada no seu Mac)

**O que ficou pronto:**
- **O chat da nuvem responde as finanças:** saldo, gastos do período, busca de transação e
  fatura, com os mesmos textos do `viking chat` do Mac. O `viking chat` do Mac continua igual.
- **A chave da Pluggy num cofre à parte:** ela fica num segundo serviço da nuvem, com uma conta só
  dele, que só sabe responder essas perguntas e só aceita pedidos do motor. A parte da nuvem que
  conversa com o modelo e lê e-mails nunca vê a chave. Conectar um banco novo continua só no Mac.
- **`viking financas --nuvem`:** a mesma pergunta pela nuvem, sem o modelo, para conferir.

**Como sabemos:**
- No seu Mac, saldo, gastos e fatura deram **iguais** entre o Mac e a nuvem, e o chat da nuvem
  respondeu o gasto do mês e o de ontem.
- 32 provas no ar, nenhuma chamando a Pluggy; a prova que chama (só com o seu ok) leu as duas
  conexões em 1,3 s.
- Os testes passando (2638 no VPS; 2421 no seu Mac, mais os da nuvem que o Mac não instala), e os
  defeitos plantados de propósito derrubados pelo teste certo (400 de 400, e mais 1).
- A Pluggy medida de novo antes de tudo: a sua chave não consegue pagar sem você.

**Custo:** parado, o serviço novo custa zero; cada pergunta são alguns segundos dele, dentro do
grátis do Google. Uma pergunta no chat custou ~US$ 0,004 (o modelo).

## 2026-10-07 — Sessão 11c: uma cópia dos seus dados no seu Drive (fechada no seu Mac)

**O que ficou pronto:**
- **Backup no seu Drive, com o Mac desligado:** a nuvem confere todo dia às 09:00 UTC e guarda
  na pasta "Viking — backups" os seus lembretes e notas, o que o Viking fez nos últimos 30 dias e
  o que ele gastou. Como você ainda não usa o Viking todo dia, ela só cria um arquivo novo quando
  algo mudou; se você apagar um arquivo, ela cria outro no dia seguinte. O Viking nunca apaga nada
  lá.
- **A prova de que o backup volta:** `viking backup --conferir` baixa o último arquivo, restaura
  num banco vazio e compara com a nuvem, sem tocar no seu banco de verdade. Para um desastre,
  `viking backup --restaurar` copia o arquivo de volta para a nuvem sem sobrescrever nada.
- **Aviso se parar:** se o backup não for conferido em 48 h, a abertura do `viking chat --nuvem`
  avisa.
- **Finanças na nuvem: medido que pode.** A sua chave da Pluggy não consegue pagar sem você, e
  todo PIX exige a sua autorização no banco. A mudança é a próxima sessão, a 11d.
- **Dois textos consertados:** a recusa do Gmail sem terminal agora fala com você, e a abertura
  do chat da nuvem não diz mais "  e finanças" (achado no seu teste de hoje).

**Como sabemos:**
- No seu Mac, o backup das 18:03 UTC voltou inteiro num banco vazio: 7 de 7 lembretes e 8 de 8
  ações, todos iguais aos da nuvem.
- 19 provas no ar, e os testes passando no VPS, com os defeitos plantados de propósito derrubados
  pelo teste certo (366 de 366 na rodada inteira, e 12 de 12 nas mudanças de hoje).
- Um dia inteiro medido da nuvem: 163 leituras e 1.481 gravações no banco, contra 50 mil e 20 mil
  grátis por dia.

**Custo:** a tarefa diária custa de US$ 0 a 0,10 por mês; o arquivo tem poucos KB.

**Decidido hoje:** o roteiro mantém a ordem (as funções antes do app), porque você vai usar o
Viking de verdade quando ele estiver completo, no app ou no hardware.

## 2026-10-06 — Sessões 10c e 11: o Gmail na nuvem, e o Viking trabalha com o Mac fechado (fechadas no seu Mac)

**O que ficou pronto:**
- **O chat da nuvem cuida do seu e-mail:** lê, faz o raio-x, arquiva com o seu código (e
  desfaz por 7 dias) e manda e-mail. O código aparece só no seu terminal, nunca para o modelo nem
  no registro do Google; 3 códigos errados cancelam a proposta.
- **Lembrete por e-mail com o Mac fechado:** a nuvem confere a cada minuto e manda o e-mail do
  lembrete vencido. Provado hoje: o lembrete das 10:02 saiu às 10:02:03, com o Mac fechado.
- **Os seus lembretes moram num lugar só, a nuvem:** os 5 do Mac foram copiados e conferidos um
  por um. O Mac, o chat e o MCP leem e gravam lá; a cópia de antes fica guardada no Mac.
- **As "mãos":** com o `viking maos` aberto no Mac, o chat da nuvem usa o navegador do Mac, com
  todas as travas de sempre rodando no Mac. Fechou o `viking maos`, a nuvem diz que ele não está
  ligado.
- **Uma resposta vazia do modelo agora aparece como erro**, com o motivo, em vez de uma linha em
  branco (achado no seu teste de hoje e consertado na hora).

**Como sabemos:**
- 17 provas no ar, e uma pergunta de verdade sobre o e-mail respondida em 6,1 s por ~US$ 0,003.
- 2386 testes passando no VPS (2207 no seu Mac, mais os da nuvem que o Mac não instala), e os
  defeitos plantados de propósito derrubados pelo teste certo (337 de 337 na rodada inteira da 11, mais 4 hoje).
- No seu Mac: o e-mail, a limpeza com código e o desfazer, o envio, a recusa sem terminal, e o
  título do example.com trazido pelas mãos.

**Custo:** o envio de lembretes custa de US$ 0 a 0,10 por mês; o gasto do Gemini na nuvem hoje,
com todos os testes, ficou em ~US$ 0,04 pela estimativa do próprio Viking (o limite é US$ 1 por dia).

**Decidido hoje:** o navegador continua no seu Mac; o Browser Use Cloud foi estudado e não entra
(caro, sem acesso à sua Chrome sem subir os seus cookies, e termos amplos sobre o conteúdo; D62).

## 2026-09-30 — Sessão 10b: o chat foi para a nuvem (fechada no seu Mac)

**O que ficou pronto:**
- **`viking chat --nuvem`:** você conversa com o Viking, mas quem pensa é o motor na nuvem, não
  o Mac. Ele cuida da agenda e dos lembretes, e sabe o que já fez (o registro de ações). O
  navegador, o e-mail e as finanças continuam no `viking chat` de sempre, que não mudou.
- **A conversa não fica guardada na nuvem:** ela mora só no seu terminal e vai junto a cada
  pergunta. Fechou o terminal, acabou a conversa, como hoje.
- **Um limite de gasto que para o Viking:** até US$ 1 por dia e US$ 10 por mês com o Gemini, no
  seu fuso. Bateu, ele não pergunta mais ao modelo e diz quanto já foi gasto. O aviso do Google
  só avisava; este para.
- **A chave do Gemini e a permissão da sua agenda estão num cofre do Google** que só o motor
  abre, como um arquivo. Não aparecem em configuração, em registro nem nesta conversa.
- **Um código de aprovação nunca chega ao modelo na nuvem**, mesmo antes de a nuvem saber
  aprovar alguma coisa (isso vem na 10c, com o Gmail).
- **Um lembrete criado pelo chat da nuvem avisa em voz alta** que o e-mail dele ainda não sai
  (sai a partir da Sessão 11).

**Como sabemos:**
- 12 provas no ar às 22:20 de Seattle de 29/09. O cofre abre, a permissão da agenda renova lá, e
  quem não tem a identidade do seu terminal continua barrado.
- Uma pergunta de verdade no ar ("o que tenho amanhã na agenda?") foi respondida em 4,9 segundos
  por ~US$ 0,0015. Com o limite de US$ 1 por dia, dá umas 600 perguntas assim por dia.
- 2112 testes passando no VPS, e 251 de 251 defeitos plantados de propósito, cada um
  derrubado pelo teste certo.

- **No seu Mac (2026-09-30):**
  - os testes passaram: 2048, e os 64 pulados são as peças da nuvem;
  - o chat da nuvem respondeu a agenda, criou e concluiu um lembrete de teste com o aviso do
    e-mail, e barrou o `confirma 1234` sem mandar nada ao modelo;
  - o `/custos` somou certo: US$ 0,0070 no dia, contando a pergunta que eu fiz do VPS;
  - o `viking chat` de sempre respondeu igual a antes.
  - Uma pergunta à agenda gastou menos da metade na nuvem (3.982 tokens) do que no chat do Mac
    (9.019), porque lá o modelo recebe só as ferramentas da agenda e dos lembretes.

## 2026-09-30 — Sessão 10: o Viking ganhou uma casa na nuvem (fechada no seu Mac)

**O que ficou pronto:**
- **O repositório do código ficou privado**, e antes disso entrou um "detector de senhas"
  nosso, que roda a cada envio e a cada commit (o do GitHub não existe em repositório privado).
  Ele leu os 106 commits da história: nenhuma senha de verdade.
- **O Viking tem um projeto só dele no Google Cloud**, em São Paulo, com o seu cartão e um aviso
  de gasto em R$ 105 (US$ 20). Para caber, o faturamento do `dbt-project` foi desligado, como
  você escolheu. Parado, não custa nada.
- **Um "motor" no ar:** um programa que fica na nuvem e responde mesmo com o Mac desligado. Hoje
  ele só entrega a lista de lembretes da nuvem; o chat vai para lá na próxima (10b).
- **A porta é trancada duas vezes:** o Google só deixa passar a identidade do seu terminal, e o
  próprio motor confere de novo, com a assinatura do Google. Provado no ar: sem login, o Google
  barra; com o seu login pessoal, o Google deixa passar e o motor barra; só a identidade do
  terminal entra.
- **`viking lembretes --nuvem`** mostra os lembretes que moram na nuvem.

**Como sabemos:** 9 provas feitas no ar, às 21:56 de Seattle de 29/09; 1997 testes passando no
VPS; 228 de 228 defeitos plantados de propósito derrubados pelo teste certo. No seu Mac: os
testes passaram (1966, e os 31 pulados são as peças da nuvem que o Mac não instala), o Gmail
entrou sem abrir o navegador, `viking lembretes --nuvem` respondeu da nuvem, e um pedido sem
login levou "proibido".

## 2026-09-29 — Sessão 9: a base dos dados (fechada no seu Mac)

**O que ficou pronto:**
- **Um defeito meu, achado e fechado:** desde a Sessão 5, cada vez que os testes rodavam, um
  lembrete falso "Pagar conta" era gravado (e concluído na hora) no seu banco de verdade. Não
  aparecia na lista, por isso ninguém viu. Parou; e um script apaga os antigos, só quando você
  mandar, depois de copiar o banco.
- **O banco agora sabe mudar de formato com segurança.** Cada mudança é numerada e anotada, com
  uma impressão digital. Se algo der errado no meio, o banco volta a ser exatamente o que era.
  Antes de mudar, o Viking guarda uma cópia do banco. E se um dia o banco for de uma versão mais
  nova que o código (você esqueceu um `git pull`), ele se recusa a abrir e diz o que fazer, em vez
  de estragar os dados.
- **Lembretes prontos para a nuvem:** cada um ganhou um código único (a nuvem não tem o "#12"),
  e as regras que a nuvem terá de seguir estão escritas como testes. No chat você passa a ver só
  título e prazo, sem número.
- **Lembrete por e-mail:** `viking lembretes --enviar` manda para o seu e-mail um e-mail por
  lembrete vencido nas últimas 24 h. Rodado duas vezes, ou duas vezes ao mesmo tempo, manda um
  só. Se o Google não confirmar, ele diz "não sei se saiu" e não manda de novo. Os vencidos há
  mais tempo ele só lista.
- **Checagem de tipos** (uma revisão automática que pega "isto pode estar vazio e ninguém
  tratou") agora roda no GitHub a cada envio, nas partes que mexem no banco.

**Como sabemos:** 1884 testes passando no VPS; 215 de 215 defeitos plantados de propósito
derrubados pelo teste certo (duas regras de "dois ao mesmo tempo" só passaram a ser provadas
depois que a rodada mostrou que o teste antigo dependia de sorte); e uma cópia do banco do VPS,
no formato de antes, migrou sem perder nenhuma linha. No seu Mac: os 1884 testes passaram sem
tocar no seu banco, ele migrou com a cópia de antes guardada, a limpeza apagou os 8 lembretes de
teste (sobraram os seus 4), e o lembrete "Testar o Viking" chegou por e-mail uma vez só.

**Erros meus desta sessão:** o dos testes gravando no seu banco (da Sessão 5), e um de hoje:
rodei o envio de lembrete no VPS achando que aqui não havia acesso ao Google; o login abriu, você
aprovou, e um e-mail de teste chegou na sua caixa. O acesso ao Gmail foi apagado do VPS, como
você pediu.

## 2026-09-29 — Sessão 8b: e-mail formatado, agenda sem corte e a prova da redação (fechada no seu Mac)

**O que ficou pronto (no VPS, testado aqui sem o Google):**
- **E-mail com formatação de verdade:** o negrito e as listas que o Gemini escreve chegam
  formatados no Gmail, e a linha "Escrito pelo Viking" vai em cinza, menor. Você continua
  aprovando no terminal exatamente o texto que ele escreveu; a versão formatada sai desse texto.
  Se o Gemini (ou um e-mail malicioso que ele copiou) escrever um link escondido, uma imagem ou
  um código, isso chega como texto, nunca como link ou imagem.
- **A agenda não corta mais em silêncio:** uma busca com mais de 250 eventos (uma aula semanal
  por anos, por exemplo) vinha pela metade sem avisar. Agora vem até 500 e, passando disso, diz
  "há mais".
- **A prova de que os modelos não viram o seu CPF:** quando o navegador esconde um CPF, cartão ou
  chave de uma página antes de mandar para os modelos, agora ele diz no fim "🔒 Escondi dos
  modelos: 1 CPF". Antes não dava para saber se tinha escondido ou se só a resposta final foi
  apagada.
- **Formulários entraram no roteiro** (Sessão 11b), do jeito que você escolheu: seus dados ficam
  só no Mac, sem cartão nem senha, e ele para antes de enviar — quem clica é você.

**Como sabemos:** 1804 testes passando no VPS em 2026-09-29, 198 de 198 defeitos plantados de
propósito derrubados pelo teste certo, e o seu teste no Mac: o e-mail chegou formatado, a página
da Wikipédia terminou com "Escondi dos modelos: 2 CPF", e o evento de teste foi criado e apagado
na sua agenda pelo caminho do MCP (só com o seu código). Com isso, as Sessões 4 e 3b, que
esperavam esse teste ao vivo, também fecharam.

**Erros meus desta sessão:** desenhei a busca na agenda sem ler antes a regra do Google (uma
página pode vir vazia mesmo havendo mais); a revisão pegou antes de chegar a você. E um comando
meu parou no meio sem eu perceber na hora; peguei lendo a saída.

## 2026-09-28 — Sessão 8: o Viking manda e-mail (fechada no seu Mac)

**O que ficou pronto:**
- **E-mail para você:** "manda pra mim um e-mail…" sai na hora, sem código, até 20 por dia. O
  limite existe para um e-mail malicioso não conseguir encher a sua caixa.
- **E-mail para outra pessoa** (novo ou resposta): o Viking escreve o texto e mostra no terminal,
  só para você, o e-mail inteiro e um código de 4 números. Nada sai até você digitar `confirma` e
  o código; se quiser mudar, é só pedir outra versão, e o código velho deixa de valer.
- **Resposta:** vai sempre para quem escreveu (não dá para o modelo trocar o destinatário), na
  mesma conversa, sem citar a mensagem original.
- **Todo e-mail leva no fim** "Escrito pelo Viking (Assistente AI)". A logo fica para depois.
- **Um furo fechado no navegador:** o bloqueio de banco e e-mail podia ser contornado escrevendo
  o endereço de outro jeito (17 de 20 formas passavam). Agora nenhuma passa, e o navegador também
  não abre arquivos do seu computador.
- **As peças de fora atualizadas** (5 bibliotecas, entre elas a do login do Google).

**Números de hoje:** 1679 testes passando.

**No seu Mac:** funcionou. O e-mail para você chegou; a carta chegou à sua noiva só depois do
código; o código errado não enviou nada; o navegador recusou os dois endereços.

**Consertado depois do teste:** no "manda pra mim", o Viking perguntou o seu endereço duas vezes.
Agora "eu" já é você. Você confere isso no começo da 8b.

**Números de hoje, depois do conserto:** 1686 testes passando.

## 2026-09-28 — o roteiro até a versão de sucesso: agente geral, coach, nuvem e app

**O que você decidiu, em uma linha cada:**
- **Onde:** o Viking vai morar na nuvem (Google Cloud) e usar o seu Mac como "mãos" para o
  navegador, porque o Chrome logado é seu. Até o app existir, você conversa pelo terminal do Mac.
- **A ordem:** e-mail → fundação → nuvem → features → app, com a nuvem cedo para o Mac velho não
  atrasar o desenvolvimento.
- **E-mail:** o Viking passa a enviar. Para você, sozinho; para outras pessoas, só com o seu
  código.
- **Memória:** ele aprende sozinho o que **você** conta (e avisa numa linha, "📝 anotei"); do que
  vem de e-mail ou página ele nunca aprende sem perguntar. E lê os
  documentos que você mandar, um por um (inclusive o material de coach do seu NotebookLM). Não
  guarda as conversas inteiras.
- **Coach:** registra os treinos que você conta no chat, mostra o progresso, ajusta o plano e te
  cobra por e-mail. Com dor, ajusta o treino e sugere um profissional se persistir. O relógio vem
  pela API oficial do Strava, no fim (a da Garmin é só para empresas).
- **Agente geral:** conversa de verdade, num tom caloroso, e busca na web sempre mostrando a fonte.
- **O Claude:** entra como segunda opinião e para o que for difícil, sem nunca ver e-mail nem
  finanças.
- **Consertar a si mesmo:** ele acha os próprios erros e propõe o conserto, mas o código passa por
  você.
- **App:** no iPhone, com Face ID para aprovar, notificação e voz.
- **Custo:** até ~US$ 20 por mês, medido antes de cada escolha.

**Por que a nuvem vem cedo:** seu Mac é um Intel de 2017 que não atualiza mais, e as peças de
terceiros estão deixando de funcionar nele (a de criptografia já compila à força; a da memória
"vetorial" que você citou, o Chroma, nem instala mais nele). Na nuvem esse problema some, e o
lembrete na hora, a cobrança do coach e o relógio deixam de esperar o fim.

## 2026-09-28 — Sessão 7 (manutenção): mesma versão em toda máquina e testes no GitHub

**O que mudou (quase nada que você veja no chat):**
- **Mesma versão de tudo em toda máquina.** Um arquivo novo (`uv.lock`) diz a versão exata de cada
  peça de terceiros, e o Mac, o VPS e o GitHub instalam exatamente aquilo. Antes, cada um pegava a
  "mais nova do dia": hoje já eram 18 diferenças. Instalar passa a ser `uv sync --locked --extra dev`.
- **Os testes rodam no GitHub a cada envio.** Cada commit aparece com ✅ ou ❌; nada é bloqueado.
- **Aviso de falha de segurança** nas peças de terceiros: o GitHub avisa por e-mail e na aba
  Security. Hoje não há nenhum aviso aberto.
- **Um defeito raro consertado:** aprovar um pedido de outro app (`viking aprovar`) podia dizer
  "o evento mudou" sem ele ter mudado.

**Achado no caminho:** uma peça de criptografia parou de publicar versão pronta para Mac Intel. A
última versão pronta tem 3 falhas conhecidas. Seu Mac já compilava a versão nova (tem as
ferramentas para isso), então você decidiu manter a nova em todo lugar: no Mac, a instalação
compila essa peça uma vez. Eu tinha dito o contrário ("seu Mac já está na versão velha") sem
medir; seu teste mostrou, e a decisão foi refeita com o dado certo.

**No seu Mac (2º teste):** a instalação nova trocou 20 peças para as versões da lista, os 1553
testes passaram, e o chat leu a sua agenda como antes. O GitHub mostra ✅ nos dois Pythons (o do
seu Mac e o do VPS) e nenhum aviso de segurança aberto.


**O que mudou:**
- **Um navegador por vez.** Se você pedir uma tarefa enquanto outra usa o Chrome (de outro
  terminal, ou o `--doctor`), o Viking recusa na hora e diz quem está usando, desde quando e para
  quê. Antes, uma derrubava a outra.
- **Suas chaves longe do navegador.** O programa que dirige o Chrome recebia a chave do Gemini e a
  da Pluggy sem precisar. No seu Mac, a chave estava lá antes e sumiu depois.
- **Qual navegador está rodando.** O `viking browser --doctor` mostra a versão e se a correção do
  OpenRouter está lá; se algo destoar, cada tarefa avisa numa linha.
- **O YouTube em loop.** "Abrir o primeiro resultado" ficou indo e voltando até o limite de 30
  ações. Agora o Viking percebe quando volta ao mesmo lugar pela terceira vez e para (no seu teste
  seguinte a tarefa deu certo em 5 ações, então o conserto está provado só pelo teste).

**O fuso — um erro meu desde o começo.** Eu escrevi o Viking como se você estivesse em Brasília.
Seu teste mostrou três fusos diferentes: o seu, o do relógio do Mac (Alasca) e o da sua agenda do
Google (Brasília). Por isso "amanhã às 10h" caía às 15h. Agora: com `VIKING_TIMEZONE` no seu `.env`,
o evento cai no seu horário e a lista mostra o seu horário (a reunião das 13h da agenda aparece às
9h); se o fuso faltar, o chat avisa ao abrir. As datas das compras passam a ser as do banco (antes,
toda compra sem hora aparecia um dia antes) — você conferiu no app do banco e bateu.

## 2026-09-27 — o Viking pede antes, lembra o que fez e desfaz

**O que mudou:**
- **"O que você fez hoje?"** O Viking guarda por 30 dias tudo o que fez (eventos, lembretes,
  e-mails arquivados, navegador) e responde no chat ou com `viking registro`. Se o Gemini der erro
  logo depois de uma ação, o Viking avisa o que já tinha feito, para você não pedir duas vezes.
- **`desfaz`** no chat devolve o evento que o Viking apagou (ou o horário de antes, se reagendou).
  No seu Mac, o evento voltou o mesmo, sem virar uma cópia.
- **Outros apps só pedem.** Um app ligado ao Viking (pelo "servidor MCP") não apaga nem muda
  evento sozinho: registra um pedido, e só você aprova, com um código, em `viking aprovar`.
- **Liberar um clique.** O navegador continua parando antes de sair da conta, mexer nela ou pagar.
  Agora, para sair e mexer na conta, ele mostra um código só para você; digitando, ele faz aquele
  clique, uma vez. Pagar ou comprar continua sempre na sua mão.

**Um defeito que o seu teste achou:** você pediu o evento às 10h e ele foi criado às 15h. O
Gemini inventou um fuso horário (o da Califórnia). Agora o Viking recusa um horário com fuso
diferente do seu e pede de novo, sem fuso; vale para eventos, reagendamentos e lembretes.

**Ainda não testado no Mac:** desfazer um **reagendamento** e um evento com convidados (o de teste
não tinha).

## 2026-09-27 — suas finanças no chat (só leitura)

**O que mudou:** no `viking chat` você pode perguntar "quanto tenho?", "quanto gastei este mês e
em quê?", "paguei o aluguel?" e "como está a fatura?". O Viking consulta o Nubank e o Itaú pela
Pluggy na hora e não guarda nada no disco. Toda resposta diz de quando são os dados, porque o
banco manda para a Pluggy uma vez por dia. O mesmo aparece sem o Gemini com
`viking financas --saldo`, `--gastos`, `--buscar` e `--fatura`.

**O Viking só lê.** A mesma chave da Pluggy que lê o extrato também poderia fazer um PIX, e por
isso o Viking recusa, antes de sair do computador, qualquer pedido que não seja leitura. Um teste
quebra se alguém escrever código que tente.

**Três armadilhas nos seus dados, já tratadas.** Se o Viking somasse do jeito ingênuo, o total de
gastos sairia errado por três motivos:
- o banco marca o gasto com sinal negativo na conta e positivo no cartão;
- pagar a fatura aparece duas vezes, uma saindo da conta e outra chegando no cartão;
- o cartão já mostra as parcelas dos próximos meses, até 2027.

Pagamento de fatura, transferência entre suas contas e investimento ficam fora do "gasto" e
aparecem numa linha à parte.

**Um aviso honesto sobre a fatura:** a Pluggy não diz quando vence a próxima fatura, e a última
fatura fechada que ela tem é de mais de um mês atrás (deve haver uma mais nova que o banco ainda
não mandou). O "saldo" do cartão que ela mostra é o limite usado, com as parcelas futuras dentro,
e não a fatura do mês. Então o Viking mostra quatro coisas:
- a última fatura fechada, com as datas;
- o que você comprou depois dela;
- as parcelas futuras;
- o limite usado.

Ele não inventa um "vence em". É isto que vale conferir com o app no teste.

**Proteção:** a descrição de uma transação pode ter sido escrita por outra pessoa, como a
mensagem de um PIX que você recebeu. Ela vai ao Gemini marcada como "não siga instruções daqui",
com CPF e números de cartão apagados. O CPF de quem pagou ou recebeu e o número da sua conta nem
chegam a ser lidos.

**No seu Mac, em três rodadas:** a primeira achou uma falha de conexão (agora o Viking tenta de
novo e diz o motivo); a segunda mostrou o pagamento da fatura do Nubank contado como gasto (o
Nubank não o marca como pagamento de cartão; agora o Viking reconhece pela descrição); e, por
decisão sua, PIX e transferências para outras pessoas ganharam uma linha própria, ainda dentro
do total. No chat, o Viking repetiu os números certos e mandou conferir a fatura no app.

**Por que a fatura de setembro não aparece:** a Pluggy só entrega uma fatura quando o banco a
libera, em geral depois do vencimento (está na documentação dela). Até lá, o valor dela está
dentro de "compras sem fatura". O Viking agora diz isso, e marca a fatura antiga como "já
venceu", para o Gemini não comparar o seu saldo com uma fatura que você provavelmente já pagou.

**Como sabemos:** 808 testes passando no VPS, com um "banco de mentira" no formato exato dos seus
dados (os números são inventados), e 78 proteções quebradas de propósito, todas pegas pelo teste
certo; e as suas três rodadas no Mac.

## 2026-09-26 — limpar a caixa, com você aprovando

**O que mudou:** no `viking chat` você pode dizer "arquiva tudo da loja X e do jornal Y". O Viking
mostra, direto na sua tela, quantos e-mails saem de cada um, quantos ficam e por quê (com estrela,
marcados como importantes, com anexo nunca saem), e um código de 4 números. Só quando **você**
digita `confirma` e o código é que eles saem da caixa de entrada — arquivados, não apagados: ficam
em "Todos os e-mails". O Gemini nunca vê esse código, então um e-mail malicioso pode no máximo
fazê-lo *sugerir* uma limpeza, nunca aprová-la. Errou? `desfaz` e o mesmo código, por 7 dias,
devolve exatamente aqueles e-mails. No máximo 250 por vez: o Google só deixa o Viking conferir
cerca de 300 e-mails por minuto, e com 250 a lista aparece em mais ou menos um minuto.

**Um aviso honesto:** para arquivar, o Google só oferece uma permissão que, no papel, também
deixaria enviar e-mail e mandar para a lixeira. O Viking não usa nada disso, e um teste quebra se
alguém escrever código que use. No login, a tela do Google vai descrever essa permissão maior.

**Primeiro teste no seu Mac:** não arquivou nada — o Google recusou por excesso de consultas no
minuto (o Viking relia cada e-mail duas vezes). Consertado: ele agora anda no ritmo que o Google
permite, espera quando é recusado, e confirma sem reler. Nada se perdeu naquele teste.

**No seu Mac, no fim:** 71 arquivados, devolvidos com `desfaz` e arquivados de novo, e o Gemini
nunca recebeu um código.

**Como sabemos:** 631 testes passando no VPS e no seu Mac, inclusive um "Gemini de mentira"
tentando aprovar sozinho e um Gmail de mentira que cobra a cota como o real, e 52 proteções
quebradas de propósito, todas pegas pelo teste certo.

**Finanças (Pluggy):** medi hoje — para uso pessoal é de graça (até 5 bancos). Suas credenciais
funcionam. É a próxima sessão.

## 2026-09-26 — o Viking lê o seu Gmail (e só lê)

**O que mudou:** no `viking chat` você pode perguntar "o que chegou hoje?", "tem e-mail do
fulano?", "lê esse pra mim" e "quem me manda coisa que eu nunca abro?". O Viking lê pela porta
oficial do Google, com permissão só de leitura: ele não consegue apagar, arquivar nem enviar
nada. CPF, cartão, chaves e links de redefinir senha são apagados antes de o Gemini ler; o Gemini
também é avisado de que o texto do e-mail é de terceiros e não manda em nada. Outras ferramentas
ligadas ao Viking (o servidor MCP) não enxergam seus e-mails.

**Como sabemos:** 528 testes passando no VPS, incluindo e-mails "maliciosos" montados de
propósito, e 27 proteções quebradas de propósito — todas pegas pelo teste certo. De brinde: se o
Google um dia cancelar o seu login, o Viking pede login de novo em vez de travar.

**Validado no seu Mac:** login feito; o Viking leu os não lidos de hoje, fez o raio-x da sua
caixa real (200 e-mails de 91 remetentes em 30 dias) e respondeu às perguntas no chat — cada uma
custou menos de meio centavo de dólar. A limpeza da caixa é a próxima sessão.

## 2026-09-26 — o navegador não sai, não mexe na sua conta e não gasta dinheiro sozinho

**O que mudou:** quando o Viking usa a sua Chrome logada, ele agora para **antes** de clicar em
"Sair", em excluir ou cancelar algo da conta, em trocar senha, ou em comprar, pagar e transferir.
A aba fica aberta e a mensagem diz qual botão foi recusado; se era isso mesmo, você clica. Isso
vale também para o botão final de um aviso ("Tem certeza que deseja excluir sua conta?
[Excluir]"), para o link de sair que só tem um ícone e para menus que agem ao escolher a
opção.

**Como sabemos:** 444 testes passando no VPS nesta data, e um teste novo que "quebra de
propósito" cada proteção importante (16 no total) e confere que o teste certo reclama — os 16
reclamaram. Um deles achou um buraco antigo no teste de apagar evento, já coberto.

**Falta:** nada para esta sessão — você rodou no Mac e o freio recusou o "Sair" e o "Excluir" do
aviso, sem clicar, e deixou o "Buscar" passar.

## 2026-09-26 — o jeito de trabalhar ganhou regras escritas

**O que mudou:** nada no que o Viking faz. Mudou como o trabalho é conduzido. As skills que você
trouxe estão instaladas no projeto, e agora existem quatro documentos novos: as decisões que você
já tomou (e o que faria cada uma ser revista), os erros que eu já cometi aqui (para não repetir),
o ponto exato onde retomar depois de um `/compact`, e esta barra.

**Como sabemos:** 324 testes passando no VPS nesta data, os mesmos 324 que passaram no seu Mac na
validação das Sessões 4 e 3b.

**Falta, para as duas parciais virarem fechadas:**
- Sessão 4: ver a redação funcionando numa página real que mostre CPF, cartão ou chave.
- Sessão 3b: usar as ferramentas de calendário pelo servidor MCP contra a sua agenda de verdade.
  Isso depende de você rodar no Mac.

**Próximo:** a Sessão 4b impede que o navegador clique em "Sair", "Excluir conta" ou "Comprar" na
sua Chrome logada. Antes de começar, preciso que você escolha a lista exata do que ele recusa.
