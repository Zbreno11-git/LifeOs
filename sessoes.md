# Sessões — planejamento de trabalho

Doc vivo para organizar o que vem depois de `docs/historico/auditoria_codex_1.md` (auditoria do
Codex, 2026-09-20). Cada sessão de trabalho aqui cabe em ~1h30: revisão → implementação → teste →
commit → push, no mesmo formato da Sessão 1. O que não coube numa sessão vira o começo da
próxima — nada fica perdido, só adiado.

Como usar: ao abrir uma sessão nova, pega o primeiro item não riscado da fila, confirma escopo e
decisões de produto com o dono se a auditoria deixou isso em aberto (seção 23 dela), implementa,
testa, atualiza `docs/diario-de-bordo.md`, e marca aqui o que ficou feito e o que precisou ser
adiado por tempo.

Adiar algo = escrever a etapa **na seção da sessão que a recebe**, como primeiro passo dela. Um
item que só diz "fica para a sessão N" no backlog, sem estar na seção N, não chega lá (aconteceu
com o freio de clique destrutivo — ver Sessão 4b).

## ▶️ Começar a próxima sessão por aqui

- **Desde 2026-12-12 o roteiro vigente é o novo, V0 a V7** (D84 a D87; a seção "O roteiro novo — o Viking de
  casa e do dia a dia", logo abaixo deste bloco). V0, V1 e V2 fechadas em 2026-12-12 (o Viking novo responde
  pela voz em ~2 a 3 s e liga a casa); **a V3 ("Hey Viking" abre a conversa; D89, D92) e a T1 (os lembretes no Tasker; D90) fecharam em 2026-12-13, com o dono** (as seções "### V3 … e T1", abaixo da V2). **A ordem decidida pelo dono em 2026-12-13:** (1) **a H2r** (os disparos falsos como negativos e o registro das quase-ativações; D72, D91, D93; **aberta em 2026-12-13**, a seção "### H2r" com o plano e os checkpoints), (2) ✅ **o Aparelho do painel** (feito em 2026-12-13: `aparelho: ok`), (3) ✅ **a ponte voltar sozinha quando o PC liga** (feito em 2026-12-13: o serviço `viking-casa` do `systemd --user`, provado com `systemctl --user restart`, sem reiniciar o PC), e depois a V3b. **Em 2026-12-13 18:55Z:** a H2r com o C1 a C4 no ar e o C5 (um dia de uso) até ~2026-12-14 18:10Z. Um agente só no clone. **Tudo o que segue neste bloco é o estado de 2026-12-04, estacionado:** não
  se abre nenhuma sessão de lá sem o dono pedir.
- **Sessão:** a **W1** (o PC Windows como máquina principal, D74) **fechou em 2026-12-03**: a placa na USB
  do PC, gravada de lá com o v1, um "Hey Viking" a acordou, e os docs ("Quando a sessão roda no PC", no
  `CLAUDE.md`). **O dia de uso da H2v1 correu de 2026-12-03 17:41Z até o dono dormir** (0 ativações sozinho
  em 7,8 h; a H2v1 fechou em 2026-12-04). **A W1b, 1ª metade, fechou no mesmo dia** (os segredos e o `gcloud` no PC;
  destravou a P2), **e a 2ª também** (o navegador: o Jev no WSL e um Chrome do Windows com perfil só do Viking, D80). A W1b está fechada. Em curso, a **W2 — a voz pelo PC** (D78, escrita abaixo da W1): até ela, a voz fica
  sem som (a Scarlett está no PC) e **nenhuma aprovação pela voz**.
  A **H2m2 fechou em 2026-12-03** no Mac, com o v1 de verdade na placa: 20 ativações em 21 tentativas ao vivo
  (a que falhou foi com outra voz por cima) e 0 em 11 min de casa normal. A **H2v1 fechou em 2026-12-04**: o v1 na
  placa, com a paridade e o ESP-NN (maior diferença 0), e o dia de uso, 0 ativações sozinho em 7,8 h (o
  limite de 95%: 0,38 por hora), aceito pelo dono. Depois, a H2m3 (a palavra abre a conversa), a H2r e
  a **H2c3** (a data é do dono). A **H2m1** fechou em 2026-11-27. A H2c1 e a H2c2 fecharam em 2026-11-23 (o Colab ficou com os 38 takes da 1 e com
  27 da 2); a H2c4 foi cancelada. Em paralelo, a escolher com o dono: a **H1h** (o reforço da voz: o
  endereço de e-mail soletrado e achado pelo nome, a velocidade, com 13 s medidos do soltar ao `ok`, e o HA
  que reconheceu 1 de 2), a **H1b** (o som no aparelho, quando o MAX98357A chegar), a **H3** e a **15 —
  coach 1**. A H1 fechou no Mac em 2026-11-22 (D70); a 14b, em 2026-11-21, e os alertas dela estão no ar
  desde 2026-11-22 ~22:55Z. A 11b (formulários) segue na fila, sem posição decidida.
- **A W1b** (os segredos, o chat e o navegador; D74): o plano está no fim da seção "Sessão W1". A **1ª metade
  fechou em 2026-12-03**: o `.env`, o `secrets/` e o `data/viking.db` estão no PC, e o `gcloud` em
  `~/google-cloud-sdk` tem o login do dono, sem projeto padrão. `viking lembretes --nuvem` e `viking registro`
  saíram com 0. Ela destravou o C5 da P2. A **2ª metade fechou na mesma noite** (2026-12-04 01:05Z): o Jev
  em `~/LifeOs/jev-ultrafast`, o Chrome do Windows com um perfil só do Viking na `127.0.0.1:9335`
  (`scripts/chrome_viking.sh`, D80), e uma tarefa em `example.com` feita de ponta a ponta.
- **A W2** (a voz pelo PC, D78): **do C0 ao C5 feitos em 2026-12-04** (a vigia do Windows, D82; a ponte na
  8765 do WSL; a Wi-Fi privada e o firewall; a placa gravada falando com o PC pelo nome curto; uma aprovação
  de ponta a ponta pelo botão). Faltam o mudo ao vivo, o N7 (voltar sozinho) e o C6 (o laptop), depois de um
  dia de uso. **A prioridade do dono agora:** a voz rápida e objetiva ("Depois da W2", na seção dela).
- **Em paralelo, no PC: o painel do Viking** (D77, as "Sessões P0–P6"). A P0 (a marca, a paleta Líquen,
  os docs) fechou em 2026-12-03; a **P1** fechou no mesmo dia; a **P2** (os dados de verdade) **fechou em
  2026-12-04**, com o Aparelho declarado "falta o endereço da ponte" até a W2. A **1ª parte da P4** (o painel
  age: os interruptores da Casa, concluir um lembrete e a limpeza dos atrasados, D81) está feita e foi usada
  pelo dono; falta a 2ª (aprovar pela tela, D52). A P3 depende da W2 (a ponte passa ao PC). O painel e o túnel
  do HA voltam sozinhos quando o WSL liga (`scripts/painel_servicos.sh`). Os dois agentes do PC se
  coordenam pelo `handoff.md`, na raiz.
- **Fora do repo, no estúdio:** a Scarlett 2i2 está no PC, ligada aos monitores (2026-12-03). **Sem ela, o
  laptop toca numa saída vazia e diz "ok"** (medido; a W2 conserta). A luz NEEWER RGB62 precisa de uma ESP32 com o
  ESPHome (o laptop não tem Bluetooth).
- **Revisão sênior e pesquisa do roteiro: feitas em 2026-09-28** (pedido do dono).
  - Fontes em `docs/fontes/pesquisa-roteiro.md`; as escolhas, na seção de cada sessão abaixo;
    regras e recusas na D53.
  - As 4 perguntas que tocavam decisões do dono foram respondidas no mesmo dia e já estão nas
    seções: a memória, que aprende sozinha só do dono (13, D48), o repo privado no começo da 10 (D50), o deploy sem
    credencial fixa (10, D47) e o relógio pelo Strava (21, D54).
- **Agora (2026-12-04):** 36 de 58 sessões fechadas (a conta em `docs/barra-de-progresso.md`). Em
  2026-10-09: O dono ainda não usa o Viking ativamente
  ("só vou usar ativo quando eu tiver ele em hardware ou em app/site com ele completo") e decidiu
  **manter a ordem**: 11d, 12–16 e então o app (17–18).
- **Ao abrir qualquer sessão (D45, desde a 7):** `uv lock --upgrade --dry-run` — há versão nova?
  Se houver, `uv lock --upgrade` num commit próprio, com a suíte antes e depois; e conferir o CI do
  último commit pelo SHA (`gh run list --commit <sha>`). Alerta do Dependabot aberto = atualizar
  aquele pacote primeiro.
- **Ler antes:** `AGENTS.md`, `PROGRESSO.md`, `docs/erros.md`, `docs/decisoes.md` (D45–D68), o
  roteiro de 2026-09-28 abaixo, e a memória do Claude (fuso e visão do dono).
- **Depende do dono:** as perguntas de abertura da 15 (o que registrar, como corrigir, o
  catálogo de exercícios). Na segunda 2026-10-12, depois das 9h no fuso dele, chega o primeiro
  resumo semanal (os fatos e o documento do teste, já esquecidos): conferir na primeira sessão
  depois disso, sem travar nada.

> **Notas de ordem.** 2026-09-26: Sessão 4b criada e posta antes da Sessão Gmail, por decisão do
> dono — o freio de clique era o maior risco aberto e estava sem sessão. 2026-09-26: Sessão
> Pluggy logo depois da Gmail 2 e antes da Sessão 5, por decisão do dono ("bem importante"). 2026-09-28:
> roteiro das Sessões 8–21, com a **nuvem cedo** (S10–11, antes das features), por decisão do dono
> ("o meu Mac vai atrasar o dev"); documentos antes do coach, porque o material do NotebookLM dele
> é o que faz o coach "não ser genérico".

## O roteiro novo — o Viking de casa e do dia a dia (criado em 2026-12-12, D84 a D87)

O dono, em 2026-12-12: o Viking "só está legal", ele nunca o usa. Não é rápido, não entende a casa "como se
não enxergasse", e começar dá trabalho. O rumo novo: um assistente de **casa + dia a dia**, forte de raciocínio,
busca na web, conhecimento e agenda, ligado ao Home Assistant, usado **pela voz em casa e pelo painel do PC**.
As finanças, o Gmail, o navegador automático e o MCP ficam congelados (o código fica; D84).

**Medido na abertura (2026-12-12 12:30Z, lendo o código e os docs):**
- o modelo não tem nenhuma ferramenta do HA; a fala vai ao reconhecedor de frases do HA (frase exata), e o
  resto cai no Viking, que responde "não tenho acesso";
- a fala faz três idas em série à nuvem (transcrever, o turno, falar), nada em streaming; o dono mediu 11 a
  27 s em falas curtas (2026-12-04), e não existe medição por etapa;
- o turno leva 27 ferramentas, a busca na memória antes, o extrator depois (com espera) e umas 16 a 20 idas
  ao Firestore pela conta do teto (contado no código, não medido); o raciocínio do modelo está no padrão;
- o "Hey Viking" funciona na placa (20 de 21; 0 sozinho em 7,8 h) e só acende o LED;
- no HA há um aparelho (a tomada das luzes de natal). O dono tem 2 NEEWER RGB62 (pedem uma ESP32 com o
  ESPHome por Bluetooth; a RGB62 a provar na bancada), 1 tomada NovaDigital e 4 módulos MINI Wi-Fi de 3 canais
  da NovaDigital (a conferir no app se são da família Tuya).

**As metas (D86), do fim da fala até a luz mudar ou o som começar:** a casa em ~1 s, uma pergunta comum em
~3 s, a busca em ~6 s. Só se prometem depois da V1.

| S | Faz | ✅ Fecha quando |
|---|---|---|
| **V0** ✅ 2026-12-12 | a virada nos docs: D84 a D87, este roteiro, a barra nova, a P4 fechada sem o teste ao vivo, o handoff de um agente só | commit, push, CI pelo SHA |
| **V1** ✅ 2026-12-12 (D88) | **Medir.** (a) a ponte registra o tempo de cada etapa (só o nome da etapa e os milissegundos, nunca o texto) e um script roda frases fixas; (b) a bancada de modelos: as frases do dono em Gemini leve, médio e forte e em Claude Haiku 5.5 e Sonnet 5.5, com o tempo até a 1ª palavra, o total, o custo e a resposta; (c) três jeitos de ouvir: a transcrição de hoje, o áudio direto ao modelo, a transcrição no PC | o dono escolhe o modelo, e o agente diz com número o que é alcançável da meta |
| **V2** ✅ 2026-12-12 | **O cérebro no PC e a casa visível** (D85). O turno enxuto da voz (texto de sistema curto, raciocínio mínimo, streaming), as ferramentas da casa (ver os estados; ligar, desligar, ajustar: só a lista fechada), o atalho local, a fala começando na 1ª frase, o "confirma?" dos aparelhos marcados, a memória e o gasto em segundo plano | pelo botão, ao vivo: "liga a luz de natal" e "ficou algo ligado?" dentro da meta medida |
| **V3** ✅ 2026-12-13 (D89, D92) | **"Hey Viking" abre a conversa.** O firmware grava ao acordar, acha o fim da fala e manda; um sinal de que ouviu. Gravar a placa só com o "vai" | ao vivo: 10 pedidos seguidos sem o botão, com o tempo de cada um |
| **T1** ✅ 2026-12-13 (D90) | **Os lembretes no Tasker.** O cérebro do PC e o painel falam direto com o Tasker (o organizador do dono no Windows) pelo MCP dele, perfil `viking`: lê tudo, escreve só lembretes. Feita intercalada com a V3 | pela voz, no banco real: criar, mudar, desfazer, "o que eu tenho hoje?" e as recusas; o painel mostra o Hoje do Tasker |
| **H2r** (D72, D91, D93) | **O registro das quase-ativações:** um clipe de 3 s a cada vez que o modelo passa de 0,5, guardado no PC até o dono apagar, e as horas ouvindo somadas; os negativos do v2 do Colab | na bancada e num dia de uso: os clipes, o log e as horas batendo |
| **V3b** | **Ouvir enquanto o dono fala:** o áudio em fluxo da placa para a ponte, a transcrição em paralelo | a casa perto de ~1 s, medida contra a V3 |
| **V4** | **Mais aparelhos.** A tomada e os módulos NovaDigital no HA (sem a nuvem do fabricante, se der); a NEEWER RGB62 na bancada com uma ESP32 e o ESPHome; brilho e cor; a lista e o "confirmar antes" no painel. Os módulos MINI vão na caixa do interruptor: a instalação elétrica é do dono | cada aparelho responde pela voz e pelo painel |
| **V5** | **Cenas por uma frase:** "modo gravação", "vou dormir"; criar uma cena falando; a lista no painel | ao vivo |
| **V6** | **Bom-dia e avisos:** o bom-dia falado (a agenda, os lembretes, o tempo, o que ficou ligado); o aviso com som curto e painel; "o que foi?" | ao vivo, por um dia |
| **V7** | **Conhecimento:** a busca na web pela voz com as fontes no painel (os termos da busca do Google mandam mostrar as sugestões: conferir antes), o modelo forte quando a pergunta pede, e a conversa escrita no painel | as perguntas do dono dentro da meta |

A 1ª entrega que o dono pediu é V1 + V2 + V3. Cada sessão abre com o plano dela (`software-build`).

**V1, medido em 2026-12-12 (do PC, com a conexão aquecida; `scripts/bancada_modelos.py` e
`scripts/bancada_voz.py`; as respostas em `~/viking-bancada/`, fora do repo):**
- **O modelo não é o gargalo.** Do texto à 1ª palavra (mediana de 3): `gemini-3.5-flash-lite` 0,5 a 1,2 s;
  Haiku 5.5 (esforço baixo) 0,4 a 1,5 s; Sonnet 5.5 0,4 a 2,4 s; Opus 5.5 0,4 a 2,9 s; `gemini-3.8-flash`
  1,3 a 4,6 s. A chamada à ferramenta da casa sai em ~0,5 s nos leves.
- **A qualidade:** o `gemini-3.5-flash-lite` (o de hoje) leu a call das 10:00 como "dez e meia" nas 6
  rodadas; o Haiku, o Sonnet, o Opus e o 3.8 acertaram tudo. O Sonnet às vezes fala antes da ferramenta
  ("Hoje é sábado… então amanhã é…"). Nenhum errou as contas.
- **O custo por 1000 falas da casa:** Haiku US$ 0,26; Gemini lite US$ 0,38; Sonnet US$ 3,7; Opus US$ 4,5 a 16.
- **A busca na web:** a do Gemini em ~1,2 s; a do Claude em 4,5 a 5,8 s (e US$ 2,5 a 91 por 1000).
- **Falar:** o TTS de hoje (uma chamada por frase, esperando o áudio inteiro) leva 2,1 s numa frase curta;
  **o mesmo modelo em fluxo dá o 1º áudio em 0,42 s**.
- **Ouvir:** a transcrição de hoje levou 2,4 s para 1,6 s de fala; o áudio direto ao modelo da conversa,
  já chamando a ferramenta, 2,15 s; o Whisper local no PC (`faster-whisper`, CPU, int8) 0,35 s no `base`
  (errou 2 de 4) e 1,2 s no `small` (acertou 4 de 4). Os WAVs de teste são o TTS reamostrado, não a voz
  do dono.
- **A escolha do dono (D88):** o Haiku 5.5 como cérebro; ouvir pelo Whisper local agora, e em fluxo na V3.
- **Conta para a casa, sem a nuvem no meio:** ouvir ~1,2 s (local) + o modelo ~0,5 s + o HA ~0,1 s → ~1,8 s;
  a meta de 1 s pede ouvir **enquanto** o dono fala (o áudio em fluxo da placa, na V3).


### V2 — o cérebro no PC e a casa visível (aberta e ✅ fechada em 2026-12-12, com o dono; D85, D88)

**Como fechou (medido em 2026-12-12):**
- Pelo botão, com a voz do dono: de ~1 a 1,3 s para ouvir e de 0,3 a 1,9 s para pensar (o atalho fica abaixo de
  0,3 s); o 1º áudio pronto entre 1,0 e 2,1 s depois de ouvir. Antes: ouvir de 3 a 6 s, e nenhuma pergunta
  chegava ao modelo (o agente do HA respondia "não existe dispositivo chamado Natal para mim").
- O dono: "perfeito - bem mais rápido e sem quebra".
- O ensaio com Whisper, Haiku, TTS e o HA de verdade (som e ações falsos): 28 de 28 falas sem erro.
- 3618 testes; as guardas novas provadas por 8 mutações à mão (todas mortas); a revisão por um subagente Sonnet,
  com os achados consertados; CI `success` no `3a1a45f`.
- **Achados ao vivo e consertados:**
  - a tomada de natal estava fora do HA desde 2026-12-09: a Tuya Local não a alcança atrás do repetidor
    Vivo. Ela entrou pela **integração Tuya oficial** (a nuvem da Tuya), agora como
    `switch.tomada_pc_socket`, com o nome "Tomada - Natal";
  - o 400 "thinking block is bound to a different conversation" (o texto de sistema não pode mudar, nem o
    começo da conversa);
  - a fala quebrava pelo som do WSLg: agora sai pelo Windows (`casa/som_windows.py`).
- **Dívida:** ~~as mutações da V2 fora do `scripts/mutacoes.py`~~ (feito: 22 novas no grupo "casa:", 52 de 52
  mortas, 2026-12-12); ~~a ponte segue num
  `nohup` (não volta sozinha com o PC)~~ (feito em 2026-12-13: o serviço `viking-casa` do `systemd --user`); o tempo do 1º som **de verdade** (o Windows toca a frase inteira) não
  é medido.

A ponte da 8765 deixa de mandar a fala à nuvem: ouve no PC, pensa no Haiku, age no HA e fala pelo TTS do
Gemini em fluxo. A nuvem segue com os lembretes e a memória; o caminho antigo fica no código, atrás de uma
chave da configuração da ponte, até o C6 provar o novo.

**Decisões técnicas do agente (declaradas):**
- **Sem o agente de conversa do HA no caminho.** Ele casava só a frase exata e custava uma ida a mais; o atalho
  local ("liga"/"desliga"/"acende"/"apaga" + o nome de um aparelho da lista) cobre o óbvio, e o resto vai ao
  Haiku. O interruptor `input_boolean.viking_voz` continua sendo conferido antes de tudo.
- **A lista fechada mora na pasta da ponte** (`~/.config/viking-casa/`, 700/600): o id do HA, o nome falado, o
  cômodo e o "confirmar antes". O modelo só alcança o que está nela; a escrita no HA mora num lugar só da
  ponte, com uma régua que lê o código, e cada ação passa pelo registro de ações (origem "voz").
- **A agenda só lida** (`calendar/service` sem login, como o painel); os lembretes e a memória entram depois
  (pedem uma rota nova no motor e um deploy).
- **O gasto do Haiku tem teto local** (por dia, no PC): o teto da nuvem não vê essas chamadas.
- **Dependências novas só no extra `casa`:** `anthropic`, e `faster-whisper` só no Linux (o lock ainda serve o
  Mac Intel).

| C | Faz | ✅ Checkpoint |
|---|---|---|
| C1 | a casa visível: a lista na configuração da ponte, os estados (só os da lista) e `agir` (ligar, desligar, brilho; nunca o interruptor da voz), pelo registro | testes com o HA de dublê; uma régua: só esse módulo chama `/api/services` em `casa/`; mutações "casa:" mortas |
| C2 | ouvir no PC: o Whisper carregado uma vez na partida, o WAV como array | o teste com um modelo de dublê; o tempo medido num WAV real |
| C3 | o cérebro: o turno do Haiku com as ferramentas da casa e da agenda, o texto em fluxo cortado em frases, o atalho local, a conversa de 5 min, o teto do dia | testes com um cliente de dublê: a ferramenta certa, a lista fechada, o atalho sem modelo, o teto que recusa |
| C4 | falar em fluxo e a ponte nova: a 1ª frase vai ao TTS enquanto o modelo segue; os tempos por etapa | a ordem das frases; o 1º áudio antes do fim do modelo; os tempos no log |
| C5 | o "confirmar antes", a revisão em duas passadas, os portões, os docs | suíte, `ruff`, `mypy`, `gitleaks`, `uv lock --check`, CI pelo SHA |
| C6 | ao vivo com o dono, pelo botão: "liga as luzes de natal", "ficou alguma coisa ligada?", "o que eu tenho amanhã?" | os tempos de cada fala no log, dentro da conta da V1 |

**Decisões técnicas do agente (declaradas):** "congelar" é o cérebro novo nascer com uma lista curta de
ferramentas (a casa, a agenda, os lembretes, a busca, a hora, a memória); os chats antigos e as réguas que
prendem as listas deles não mudam. A conta do gasto sai do caminho: confere uma vez por fala e soma no fim.

### V3 — "Hey Viking" abre a conversa (aberta em 2026-12-12; D89) e T1 — os lembretes no Tasker (aberta em 2026-12-12; D90), intercaladas — ✅ fechadas em 2026-12-13, com o dono

**Entrega.**
- **V3:** ao vivo, 10 pedidos seguidos só com "Hey Viking", com o tempo de cada um no log da ponte.
- **T1:** pela voz, no banco real do Tasker:
  - "me lembra de ligar pro contador amanhã às 10" aparece no Tasker;
  - "muda pra 11" e "desfaz isso" funcionam;
  - "o que eu tenho hoje?" lê o Hoje;
  - um lembrete no projeto pausado e o cartão do quadro são recusados, com a frase do Tasker;
  - o painel mostra o Hoje do Tasker e conclui por ele.

**Não faz:**
- o áudio em fluxo (→ a V3b, no roteiro);
- o registro das quase-ativações (a H2r; desde 2026-12-13, a próxima sessão, por decisão do dono);
- a fila da nuvem da spec do Tasker (o dono escolheu "direto do PC");
- mexer nos chats do Gemini, na nuvem, no IAM ou no Scheduler.

**Respostas do dono (2026-12-12):**

| Pergunta | Resposta |
|---|---|
| Tasker: a fila da spec ou direto | direto do PC |
| A ordem | intercalar |
| O sinal de "ouvi" | um bipe curto pelos monitores, mais o LED |
| O áudio em fluxo | uma V3b, depois |
| O teto com música | 15 s (o botão segue com 30 s) |
| Os lembretes abertos no Firestore | concluir todos, sem migrar (no ao vivo, com a contagem mostrada antes) |
| O e-mail de lembrete da nuvem | fica ligado |
| O painel | lê o Hoje do Tasker; a limpeza automática dos atrasados sai |

**Medido na abertura (2026-12-12 16:18Z):** a sonda pelo SDK `mcp` do Viking (2.3.0, igual ao do Tasker),
com `TASKER_DADOS` numa pasta temporária do Windows e `WSLENV=TASKER_DADOS/p`, deu os seguintes números:
- subir e `initialize` em 1,81 s;
- o `tools/list` em 4 ms, com as 12 ferramentas da spec;
- o `criar_lembrete` em 136 ms, e o `hoje` mostrou o lembrete;
- uma ferramenta fora do perfil voltou "Unknown tool".

O banco nasceu na pasta temporária, não no do dono.

**Medido para o fim da fala (2026-12-12, C2).** O `scripts/medir_silencio.py` mediu o RMS de blocos de 32 ms nas
gravações das coletas (`~/viking-wakeword/`, fora do repo):

| O quê | Resultado |
|---|---|
| Estúdio quieto | p20 78, p50 120 |
| Com música | p20 250, p50 420, p90 816 |
| Fala, picos | coleta 1: p5 1150, p50 2415; coleta 2: p5 1419 |
| Fundo nos primeiros 320 ms das tomadas | coleta 1: p50 96; coleta 2: p50 509 |
| Pausas entre sons | p90 de 832 ms com o limiar a 3× o fundo, e de 800 ms a 4× |

Os números que a placa usa até o ajuste pelo ouvido:
- o limiar é 3× o p20 dos últimos 48 blocos, com mínimo de 150;
- a fala começa com 300 ms acima do limiar (o bipe tem 150 ms);
- a gravação para com 800 ms de silêncio;
- se ninguém falou em 5 s, desiste;
- o teto é de 15 s.

Os quatro se trocam pela USB com `VKC1 FIM <silêncio> <ninguém> <fala> <fator×10>`. Com a resposta tocada, a
placa fica 1 s surda e mais 1 s esquentando a escuta. A compilação (`pio run -e xiao_s3 -j 4`) passou, com RAM
em 27,0% e flash em 41,0%.

**Decisões técnicas do agente (declaradas; o detalhe no plano):**
- **A gravação.** Ela começa no bloco em que a palavra dispara, com ~0,3 s de pré-gravação. O `POST /acordou`
  sai numa tarefa à parte, porque o aperto do TLS levaria centenas de ms e o DMA guarda só ~90 ms.
- **O fim da fala** se decide na placa, pela energia:
  - o limiar é relativo ao ruído medido antes da palavra;
  - os números saem das gravações das coletas;
  - eles se ajustam pela USB (`VKC1`, na NVS), sem gravar a placa de novo;
  - o bipe não conta como fala.
- **A placa não escuta** enquanto o `/estado` diz "pensando", e espera mais 2 s depois.
- **A rota `/acordou`.** O token vem primeiro, depois o interruptor do HA, o bipe e o log das ativações
  (`~/.local/state/viking-casa/ativacoes.jsonl`, 600: a hora, a probabilidade, o desfecho e os tempos; nunca o
  áudio nem o texto). Ela não segura a vez.
- **O Tasker** se abre por `src/lifeos/tasker/`, com o SDK `mcp` numa thread própria. As 12 ferramentas que o
  Haiku vê estão escritas no nosso código. Um teste de contrato as compara com o `tools/list` real, e a partida
  confere de novo: se divergir, o Tasker fica fora, com uma linha alta no log.
- **O formato é fechado antes da chamada.** O erro do Tasker vai ao modelo como veio. O que se lê dele vai no
  bloco de não confiável.
- **Cada escrita passa por `registro.acao`.** Na dúvida, o modelo chama `ultimas_acoes` em vez de repetir.
- **O caminho do `python.exe` do Tasker** sai do `%USERPROFILE%` do Windows na partida (`VIKING_TASKER_PYTHON`
  o troca). Nada de `C:\Users\…` no repo.
- **Sem plano B com o PC desligado:** o cérebro e o Tasker moram no PC (D85).

| C | Faz | ✅ Fecha quando |
|---|---|---|
| C0 | a sonda do Tasker; estas seções, a D89 e a D90, a barra | a saída da sonda; commit, push, CI pelo SHA |
| C1 | V3 na ponte: `POST /acordou` (o token, o interruptor, o bipe, o log das ativações) e a origem "palavra"/"botão" no `/falar` e no log de tempos | testes (o token antes de tudo, o desligado sem bipe, o log sem texto); mutações "casa:" |
| C2 | V3 no firmware, só compilar: a pré-gravação, o fim da fala, o teto de 15 s, o `/acordou` à parte, sem escuta em "pensando" + 2 s, o `VKC1` dos tempos; `scripts/medir_silencio.py` com os números das gravações | `pio run` sem erro; os números com data aqui; `tests/test_firmware_voz.py` |
| T1a | `tasker/contrato.py` e `tasker/sessao.py`; o contrato contra o servidor real com `TASKER_DADOS` (pulado sem o `python.exe`) | o contrato verde localmente; o formato fechado recusando sem chamar |
| T1b | as 12 ferramentas no cérebro, a linha no texto de sistema fixo, o registro, a montagem na ponte | testes com um Tasker falso com os textos reais da spec |
| T1c | o painel: o Hoje do Tasker, concluir pelo `acoes.py`, a limpeza fora | testes do painel; o demo na 8771 |
| T1d | ponta a ponta pelo WSL com banco temporário (criar, `hoje`, concluir, repetir, adiar, desfazer, pausado, "Unknown tool") | a saída local |
| C3 ⏸ | gravar a placa, com o "vai" do dono | o serial: acordou → gravando → fim por silêncio → `/falar` 202; o bipe ouvido |
| C4 | a revisão em duas passadas, as mutações "casa:" e "tasker:", os portões, os docs | suíte, `ruff`, `mypy`, `gitleaks`, `uv lock --check`, CI pelo SHA |
| C5 ⏸ | ao vivo: os 10 pedidos pela palavra; o roteiro do Tasker no banco real; os lembretes do Firestore concluídos | os tempos no log; o dono confere; o Firestore de N para 0 |

**Feito até o C4 (2026-12-12; os commits no `git log`):**

| C | Estado e o que se mediu |
|---|---|
| C0 | ✅ `f2d21fe`: a sonda com as 12 |
| C1 | ✅ `8c993de`: `/acordou`, `casa/palavra.py`, 44 testes, 12 mutações "casa:" mortas |
| C2 | ✅ `6a07ff9`: compilado (RAM 27,0%, flash 41,0%) |
| T1a | ✅ `966d3d9`: `tasker/` com 54 testes; abrir + `hoje` 1,07 a 1,77 s (10 de 10) |
| C3 | ✅ `8ead965`: a placa gravada (143 s). No 1º teste a gravação fechou antes do bipe (o 1º aviso levou 3,48 s: o TLS frio da placa e o 1º bipe da ponte); o silêncio passou a contar só depois do `ouvindo` e a placa foi gravada de novo (89 s). Com o dono: esperando o bipe, total 5,28 s; falando direto, 4,95 s (ouvir 912, pensar 621, começar a falar 1.351 ms); heap 210.620 estável. Dois disparos falsos (0,952 e 0,996) com um verdadeiro em 0,952: ficam como estão (D91) |
| T1b | ✅ `106b7ca`: as 12 no cérebro, `MAX_VOLTAS` 6, a sessão aberta na partida; suíte 3733 passed |
| T1c | ✅ `0ae1dde`: o painel lê o Hoje do Tasker e conclui por ele; a limpeza saiu; o `systemd --user` abre o Tasker (1,48 s); "painel:" 64 de 64 mortas; suíte 3743 passed |
| T1d | ✅ coberta por `tests/test_tasker_real.py` (banco temporário: criar, `hoje`, mudar, concluir, repetir, adiar, desfazer, pausado, cartão do quadro, "Unknown tool", o painel lendo e concluindo) |
| C4 | ✅ a revisão em duas passadas (um subagente Sonnet, 7 achados, 4 consertados: a vez da ponte presa se o log das ativações recusasse um valor; a última volta do cérebro escrevendo no Tasker e dizendo "não entendi", agora "não consegui terminar" sem agir; o Hoje quebrando num separador unicode de um título; o corpo em pedaços lido sem teto). Mutações: "casa:" 68 e "tasker:" 33 (grupo novo), 101 de 101 mortas, saída 0. A dívida do `test_motor` (o relógio do WSL2 voltando) consertada |
| C5 | ✅ 2026-12-13, com o dono. (1) a ponte reiniciada às 21:24Z (PID 60174, `tasker: aberto`) e o painel (o Hoje real: "0 hoje · 4 nos próximos 7 dias", sem erro). (2) Os 10 pedidos pela palavra (22:39–22:43Z; 11 ativações, a 11ª o dono ligando as luzes de novo): todas `ok`; o bipe em 250–530 ms; do fim da fala ao 1º som (interruptor + ouvir + 1º áudio), mediana ~3,1 s, de 1,95 s (o atalho) a 3,77 s; o ouvir ~1 s; a maior parte é o 1º pedaço do TTS (que inclui o pensar). **Achado:** o pedido 10, "Hey Viking" e silêncio, foi ao Viking ("Oi, estou aqui…"): a cauda da palavra e o bipe pelos monitores contavam como fala. `VKC1 FIM 800 5000 500 30` (22:52Z): silêncio 256 ms (ninguém falou, ok) e 512 ms (foi ao Viking); "que horas são" dito direto, por cima do bipe, 640 ms (entendido errado: "tchau") e 736 ms (certo); "desliga" 1.600 e "liga" 1.376 ms. Nenhum número separa: **o dono escolheu "fala-se depois do bipe"** (D92): o firmware só conta o som depois do `ouvindo`; compilado (RAM 27,0%, flash 41,0%), **não gravado** às 23:01Z. A placa ainda tem `fala=500` na NVS (a gravação não apaga a NVS): voltar a 300. (3) **O firmware da D92 gravado** às 23:41Z (95 s, 4 × "Hash of data verified"; a NVS sobreviveu: subiu com `fala=500` e o `VKC1 FIM 800 5000 300 30` a voltou a 300). Com o dono (00:55–00:59Z): silêncio ×2 → `ninguem falou`, 0 ms, nada enviado; um silêncio com uma notificação do WhatsApp pelos monitores contou 1.024 ms e foi ao Viking (ruído de verdade, não o firmware); "que horas são?" 544 ms; "desliga"/"liga"/"desliga" 768, 1.152 e 1.088 ms; "sim" 608 ms (uma tentativa por cima do bipe deu 96 ms e nada foi enviado); o bipe em 0,8 a 1,2 s; do fim da fala ao 1º som 2,2 a 2,6 s. Um disparo da sala 5 s depois de uma resposta (0,996, com o fundo alto) fez o Viking repetir a resposta; com 5 min de silêncio depois de outra resposta, a placa não disparou sozinha: a própria voz dele não a acorda (D91). O `fala` fica em 300. (4) **O Tasker no banco real, pela voz** (2026-12-13, 09:40–09:55 local, depois de o dono desligar o PC: a ponte não volta sozinha, subida à mão às 12:37Z): `tasker.criar_lembrete` ("Ligar pro contador" amanhã 10h no widget, total 9,0 s), `mudar_lembrete` (7,2 s), `desfazer` (8,4 s), "o que eu tenho hoje?" lido certo (o dono conferiu), o lembrete no projeto Hatan (pausado) **recusado pelo Tasker** (`falhou: nada mudou`), e o cartão do quadro recusado **pelo modelo** (leu que estava arquivado e nem chamou o concluir; a recusa do servidor está em `tests/test_tasker_real.py`). **O dono pediu mais tolerância à pausa** ("cria um lembrete", uma pausa curta, e cortou): `VKC1 FIM 1200 5000 300 30` na NVS às 12:50Z (o padrão do código segue 800). (5) **O painel:** o lembrete criado pela voz aparece (com o cache de 2 min dos lembretes) e o clique conclui no Tasker (`tasker.concluir_lembrete`, origem "painel", 13:02Z); concluir no Tasker some do painel em até 2 min; o clique tem 5 s de "Desfazer" antes de agir. (6) **O Firestore já estava em 0** (`viking lembretes --nuvem`: "Nenhum lembrete pendente"; a limpeza automática do painel, antes da T1c, os tinha concluído): nada a concluir |

**Ficam como estão (a revisão do C4, decidido pelo agente):** um erro de protocolo do Tasker (não o `isError`) vira
`incerta` (o lado que nunca repete uma escrita); concluir o mesmo lembrete que repete pela voz e pelo painel ao mesmo
tempo concluiria duas vezes (quem decide é o Tasker); no firmware, o som antes do bipe conta para o começo da fala
(`somMs`), porque quem fala direto termina antes do bipe — se a cauda da palavra e o bipe somarem 300 ms e o dono
demorar a falar, a gravação fecha cedo: conferir nos 10 pedidos do C5, e o ajuste é o `VKC1 FIM` (o `bipeTocou` não
se testa em Python). *(Este último foi resolvido no C5 pela D92: só o som depois do bipe começa a fala.)*

**O que fica do roteiro antigo:** a H3 (o Viking mandando no HA) virou a V2; a H2m3 (a palavra abre a
conversa) virou a V3; a voz rápida ("Depois da W2") virou a V1 e a V2; a P3 (a esfera ligada à voz) e o que
restou da W2 (o mudo ao vivo, a ponte voltar sozinha, o laptop) entram nas sessões V que tocarem a ponte. O
resto (15 a 21, 11b, H1b, H1h, H2c3, H2r, P5, P6) fica estacionado.

## Sessão 1 — correção, custos e runner (feita em 2026-09-20)

Medi os achados P0/P1 da auditoria antes de corrigir (não tomei o relatório como fato). Entregue:

- **Calendário:** `apagar_evento_por_id` e o novo `reagendar_evento_por_id` exigem igualdade de
  título normalizada (NFC + casefold + espaços colapsados) em vez de substring — fecha o buraco
  onde `titulo_esperado=""` apagava qualquer evento. `listar_eventos_por_data` monta a janela no
  fuso civil configurado (`VIKING_TIMEZONE`, padrão = offset da máquina) e não inclui mais um dia
  extra. `criar_evento_dia_inteiro` usa `end.date` exclusivo (dia seguinte), como a API exige.
- **Custos:** `.env` de preços do Gemini agora é lido de verdade (morava em `custos.py`, que
  importava antes do `load_dotenv` de `config.py`); `thoughts_token_count` e
  `tool_use_prompt_token_count` entram na conta; `instrumentar(client)` contabiliza TODA chamada
  do function-calling automático, não só a última (o SDK reatribui `response` no laço de AFC); o
  custo de um turno aparece mesmo se uma chamada posterior do mesmo turno falhar.
- **Runner do navegador:** estado terminal (`done`/`blocked`) agora vence os guardas de
  limite/loop — concluir exatamente na ação-limite não vira mais `step_budget` por engano;
  `usage` e `kept_open` chegam em todo evento de erro, não só em alguns; um callback de progresso
  que levanta não deixa mais o subprocesso órfão; `Popen` que falha vira `spawn_failed` em vez de
  exceção crua.
- Testes novos: `tests/test_calendar_tools.py` (substituiu `test_calendar_apagar.py`),
  `tests/test_jev_subprocess_main.py` (novo — `main()` de ponta a ponta com `jev_ultrafast` e
  `browser_harness` falsos via `sys.modules`), extensões em `test_custos.py` e
  `test_browser_jev_runner.py`. 158 testes passando, `ruff check` limpo.
- Docs corrigidos: `browser-harness.md` (não somos mais cliente MCP), `google-calendar-api.md`
  (delete/reagendar são por ID, não por termo), `.gitignore` (origin do Jev é o fork pessoal),
  `README.md`/`AGENTS.md` (`python -m pip`/`python -m pytest`), comentário do future-import em
  `mcp_server/server.py` (testei ao vivo: FastMCP tolera `from __future__ import annotations`,
  diferente do google-genai — a regra antiga citava o motivo errado).

Decisões do dono que valem para as sessões seguintes: fuso vem de `VIKING_TIMEZONE` (padrão =
fuso da máquina, sem tratar DST); exclusão por igualdade normalizada, sem token de confirmação em
duas fases por enquanto; a Chrome pessoal continua sendo a que o Viking dirige — privacidade do
navegador é decisão adiada, não recusada.

## Sessão 2 — config previsível + lembretes com instante correto (feita em 2026-09-20)

Entregue:

- §9.1: `config._path_env()` ancora caminho relativo de env em `REPO_ROOT`, não no `cwd` — medido
  antes e depois (`VIKING_DB_PATH=./x.db` de `/tmp` apontava pra `/tmp/x.db`, agora aponta pra
  dentro do repo). Achado extra na investigação: `expanduser()` precisa rodar antes do join com
  `REPO_ROOT`, senão `~` vira caractere literal no caminho — registrado em `AGENTS.md`.
- §9.2: `config._float_env()`/`_int_env()` substituem `float()`/`int()` crus nas 4 variáveis
  numéricas — mensagem de erro cita a variável, e NaN/infinito/valores não-positivos são
  recusados. Achado extra: `float("nan")`/`float("inf")` não levantam erro no Python puro, e um
  timeout `nan` desliga silenciosamente o próprio deadline do navegador (comparação com NaN nunca
  é verdadeira) — registrado em `AGENTS.md`.
- `.env.example` agora documenta `VIKING_DB_PATH`, `VIKING_BROWSER_MAX_ACOES` e os preços do
  Gemini.
- §12.1: `due_at` é normalizado para UTC na escrita (`reminders/store.py`) e convertido de volta
  ao `TIMEZONE` configurado na leitura — fecha a ordenação por texto que misturava fusos. Migração
  automática e idempotente via `PRAGMA user_version`, sem comando manual. §12.2: efeito colateral
  bom — lembrete sem hora agora vira meia-noite no fuso configurado, não mais meia-noite ingênua.
- Índice em `due_at` adicionado (efeito prático quase nulo no volume de uma pessoa só, incluído
  porque já estava no escopo).
- Testes: `tests/test_config.py` novo (18 testes); `tests/test_reminders_store.py` +6 testes.
  182 testes passando, `ruff check` limpo.

## Sessão 3 — paridade MCP e resultados estruturados (feita em 2026-09-20, escopo: só lembretes)

Escopo reduzido a lembretes por decisão do dono (`AskUserQuestion`), confirmada antes de codar —
calendário compartilha código com o Gemini e não tem objeto de domínio no meio, mais arriscado de
mexer no tempo de uma sessão. Vira Sessão 3b. Entregue:

- §12.5: novo `reminders/service.py` (`criar_lembrete()`, exceção `QuandoInvalido`) — serviço único
  usado por `assistant/agent.py` e `mcp_server/server.py`, fechando a divergência (`quando` agora
  funciona nos dois lados).
- §14 (parcial, só lembretes): as 3 tools de lembrete do MCP devolvem
  `fastmcp.tools.ToolResult(content=..., structured_content=...)` — texto humano inalterado + dict
  estável (id, título, prazo etc.). `quando` inválido e ID inexistente usam `is_error=True`
  (decisão do dono: erro estruturado de verdade, não só aviso em texto).
- Primeiro teste chamando o MCP pelo protocolo de verdade: `fastmcp.Client(mcp)` em memória (sem
  stdio/subprocesso), sem precisar de `pytest-asyncio`. Achado registrado em `AGENTS.md` e
  `docs/fontes/fastmcp.md` (novo): `ToolResult(is_error=True)` faz `Client.call_tool()` levantar
  `ToolError` por padrão.
- Teste do future-import dos dois lados: adiado para o backlog (não há bug real hoje — conferido).
- Testes novos: `tests/test_reminders_service.py`, `tests/test_mcp_server.py`. 195 testes passando,
  `ruff check` limpo.

## Sessão 3b — MCP: calendário estruturado (feita em 2026-09-26; validada ao vivo em 2026-09-29, na 8b)

- `calendar/service.py` (novo): lógica e travas do calendário com erros de domínio tipados
  (`codigo` + `dados`); `calendar/tools.py` virou adaptador de texto (`responder_*` →
  `Resposta`), com as 7 docstrings/assinaturas do Gemini idênticas às de antes.
- As 7 tools de calendário do MCP devolvem `ToolResult` (mesmo texto + dados estruturados);
  travas e falhas da API viram `is_error`. Conserto de brinde: falha da API em criar, reagendar e
  listar agora vira mensagem clara em vez de exceção crua.
- Testes: `test_calendar_service.py` (novo), calendário pelo protocolo MCP em `test_mcp_server.py`
  (fecha "tools de calendário do MCP nunca exercitadas"), e `tests/conftest.py` com o fake
  compartilhado + trava que impede qualquer teste de tocar o Google de verdade.
- Ficou para decidir: um `output_schema` formal (hoje `ToolResult` genérico não anuncia schema —
  ver `docs/fontes/fastmcp.md`).

## Sessão 4 — privacidade e egress do navegador (feita em 2026-09-26; validada ao vivo em 2026-09-29, na 8b)

Decisões do dono: banco + e-mail bloqueados por padrão; e-mails na página não são redigidos;
proteger também o caminho do OpenRouter (feito sem editar o fork). Entregue:

- `browser/_redacao.py` (stdlib pura, cópia única da regra, usada dos dois lados do subprocesso):
  CPF/CNPJ/cartão só com dígito verificador (telefone não vira CPF), SSN, tokens por prefixo,
  chave privada, parâmetros sensíveis de URL (query e fragmento), texto digitado em campo sensível,
  limpeza de C0/C1/bidi.
- Caminho OpenRouter: `_jev_subprocess.instalar_protecao()` envolve `jev_ultrafast.agent.choose`
  e `field_context` — página redigida e domínio bloqueado recusado **antes** de qualquer chamada
  remota, inclusive redirecionamento na página inicial. Fecha em falha (`protecao_indisponivel`).
- Caminho Gemini/terminal/`--json`: `jev_runner._higienizar()` como ponto único em `result_from`;
  `imprimir_progresso` limpo; `formatar()` põe título, URL, rótulos e trecho num único bloco
  `«…»` não confiável e neutraliza `«»` vindos da página (antes a página fechava o bloco).
- Bloqueio de domínio: preflight em `run_jev` (nem abre aba) + `--bloquear` no subprocesso;
  `VIKING_BROWSER_BLOQUEADOS`/`VIKING_BROWSER_LIBERADOS`.
- Testes: `test_redacao.py` (unitário + adversarial + ReDoS), `test_browser_seguranca.py`
  (integração), envelope e contrato com o Jev real em `test_jev_subprocess_main.py`. Cada teste de
  segurança conferido por mutação (tirar a proteção faz o teste certo falhar).

Validado no Mac do dono em 2026-09-26 (saída colada por ele): 324 testes, inclusive o de contrato
com o clone do Jev; Itaú recusado sem abrir aba; `example.com` concluído passando pelo envelope
real. Ainda não validado ao vivo: redação numa página real com CPF/cartão/token visível.

## Sessão 4b — freio de cliques que agem sobre a conta + mutações curadas (feita em 2026-09-26)

Decisões do dono: recusar **sair**, **mexer na conta** e **dinheiro** ("publicar em seu nome"
ficou de fora); a tarefa para e avisa; nenhuma liberação até a Sessão 5. Entregue:

- `browser/_acoes_sensiveis.py` (stdlib pura): rótulo normalizado contra disfarce, `href` de
  logout por trecho inteiro, texto do contêiner para botões genéricos ("Excluir", "Confirmar").
- Freio no envelope (`choose_protegido`): confere a decisão **antes** de o Jev executá-la; recusa
  = `acao_sensivel`, aba aberta, botão nomeado, custo da decisão recusada contado. Formato do Jev
  diferente → `protecao_indisponivel`. Frase nova na tool do Gemini para ele nem tentar.
- `scripts/mutacoes.py`: 16 mutações curadas (calendário, MCP, bloqueio, envelope, freio,
  delimitador, redação, timeout); todas mortas pelo teste esperado. A primeira rodada achou um
  teste fraco da Sessão 1 (título vazio contra evento de título em branco) — teste novo.
  `tests/test_mutacoes_ancoras.py` reprova no mesmo dia uma âncora que apodreceu.
- `select` também é freado: o Jev dispara `change` ao escolher a opção, e o site pode enviar
  nesse evento (achado na segunda passada de revisão).
- Contrato novo com o Jev real: `agent.py` executa só `decision["choice"]`; `guard` do
  `snapshot.js` com `href`/contêiner nas posições 12/13. Conferido que cai em 3 quebras.

Validado no Mac do dono em 2026-09-26: 444 testes, 16/16 mutações, "Sair" e o "Excluir" de um
diálogo de excluir conta recusados na Chrome real, "Buscar" concluído. Não testado num site real
logado (as páginas de teste foram `data:` de propósito).

## ✅ Sessão Gmail — leitura via API (feita e validada em 2026-09-26)

Decisões do dono (2026-09-26): só no `viking chat`, não pelo MCP (sem autenticação ainda);
redação igual à das páginas (CPF/CNPJ/cartão/chaves/links com token somem; e-mails e códigos de
verificação ficam); ferramentas buscar, ler, não lidos de hoje e um raio-x da caixa que **só lê**;
plano do Gemini é o pago. App OAuth conferido pelo dono: **em produção, externo, só ele de
usuário** — o login não vence em 7 dias; o Gmail é escopo restrito, então o login mostra "app não
verificado" (esperado, não bloqueia). Entregue:

- `lifeos/google_auth.py`: login compartilhado com o calendário, token próprio do Gmail (600),
  escopo conferido no arquivo do token e permissão desmarcada falhando alto.
- `lifeos/gmail/`: buscar, ler, não lidos de hoje e raio-x (lotes, teto de 200 = piso, falhas
  contadas); 4 tools no chat, nenhuma no MCP; `viking gmail --login/--buscar/--ler/--raio-x`.
- `lifeos/nao_confiavel.py`: o delimitador virou cópia única (navegador e Gmail).
- 27 mutações curadas (11 novas: Gmail e login), todas mortas.
- Login revogado no Google agora vira login novo — antes, calendário incluso, o token morto
  ficava no disco e só apagando o arquivo à mão (achado na segunda passada de revisão).

Validado no Mac do dono em 2026-09-26: 528 testes, login real (token 600), não lidos e raio-x
na caixa real (formato bateu com o fake; achado e consertado o enchimento invisível das prévias).
Perguntas no `viking chat` também validadas. Não medida: a latência do raio-x.

## ✅ Sessão Gmail 2 — limpar a caixa (feita e validada no Mac em 2026-09-26)

**Entregue:** `viking chat` → "arquiva tudo do X" → a tool `preparar_limpeza` imprime no terminal
a lista exata e um código de 4 dígitos (nunca devolvido ao Gemini) → o dono digita
`confirma NNNN`, lido pelo laço do chat antes do modelo → arquiva; `desfaz NNNN` devolve por 7
dias. `viking gmail --arquivar/--desfazer` faz o mesmo sem o Gemini. Teto 250 (D28, revista depois do 403 de cota no Mac); escopo
`gmail.modify` com teste que proíbe enviar/lixeira/apagar (D29); confirmação mecânica genérica
em `lifeos/confirmacao.py`, pronta para a Sessão 5. Plano e checkpoints em `PROGRESSO.md`.

O que era a abertura:

Pedida pelo dono em 2026-09-26 ("recebo anúncio e jornal que não abro nunca"); separada da
leitura por decisão dele, para o Viking nunca ter mais permissão do que usa.

- **Primeiro passo:** trocar o escopo do login do Gmail de `gmail.readonly` para `gmail.modify`
  (o dono refaz o login uma vez no Mac).
- **Ação:** só **arquivar** (tirar da caixa de entrada; continua em "Todos os e-mails"). Lixeira,
  marcar como lido e descadastrar ficaram de fora por decisão do dono.
- **Aprovação:** o Viking mostra a lista exata (ex.: "47 e-mails de 6 remetentes", a partir do
  raio-x) e só arquiva depois do ok do dono, **naquela lista**; e-mail que chegar depois não entra
  sem nova aprovação. É o primeiro uso real da confirmação em duas etapas (Sessão 5) — desenhar
  para ser reaproveitado lá.
- **Respostas do dono na abertura (2026-09-26, antes do compact):**
  - Escolha **por remetente** (a partir do raio-x), não por regra do Gmail.
  - Do remetente escolhido saem **todos** os e-mails da caixa de entrada, lidos ou não.
  - **Nunca** arquivar: com estrela, marcados como importantes, com anexo. Somado: o Gmail às
    vezes marca newsletter como importante, então parte de um remetente escolhido fica — a lista
    tem de dizer quantos ficaram e por quê ("3 protegidos: importantes").
  - Aprovação **digitando um código** que o Viking mostra direto no terminal, sem passar pelo
    Gemini ("confirma 4821"): um e-mail malicioso não consegue fazer o Gemini aprovar sozinho.
  - **Desfazer por 7 dias:** o Viking guarda quais e-mails arquivou e devolve exatamente esses.
- **Desenho técnico proposto (meu, ainda não apresentado ao dono como plano):**
  - Escopo `gmail.modify` no lugar de `gmail.readonly`, no mesmo `google_token_gmail.json`: a
    conferência de escopo de `google_auth` já força o login novo (uma vez, no Mac).
  - Seleção: `from:<endereço> in:inbox -is:starred -is:important -has:attachment`; a contagem dos
    protegidos sai da consulta complementar.
  - Confirmação mecânica reaproveitável pela Sessão 5 (ex.: `lifeos/confirmacao.py`, SQLite em
    `data/viking.db`): código curto aleatório ligado à ação, ao conjunto exato de IDs e a uma
    expiração; consumido uma vez. O código vai para o terminal do dono, não para o Gemini.
  - Na confirmação, refazer a seleção e **intersectar** com os IDs aprovados: o que ganhou estrela
    depois sai; e-mail novo não entra.
  - Execução por `users.messages.batchModify` (até 1000 IDs por chamada) tirando `INBOX`;
    desfazer = recolocar `INBOX` nos mesmos IDs; registro local do que foi pedido, aprovado e
    executado (cobre parte do §7 da Sessão 5).
  - Só no `viking chat` (como a leitura) + `viking gmail --arquivar` para validar no Mac.
  - Em aberto (perguntar ao dono no plano): teto de e-mails por aprovação.
- **Base medida (raio-x real, 2026-09-26):** 200 e-mails (piso) de 91 remetentes nos últimos 30
  dias; nos 15 maiores, praticamente tudo sem abrir, e a maioria com sinal de newsletter. Nomes de
  remetente não entram neste repo (é público).

## Sessão Pluggy — finanças, só leitura (feita em 2026-09-27, validada no Mac)

**Feita e validada no Mac em 2026-09-27** (diário, mesma data): saldo, gastos, busca e fatura no
`viking chat` e em `viking financas --saldo/--gastos/--buscar/--fatura`; decisões D31–D35. Três
rodadas no Mac trouxeram três consertos (conexão, pagamento de fatura do Nubank, linha própria das
transferências). A medição e o plano de abertura, como estavam:

Pedida pelo dono como "bem importante". Medição completa, com fontes e datas:
`docs/fontes/pluggy-open-finance.md`. O essencial:

- **Custo:** uso pessoal é **gratuito** pelo Meu Pluggy (até 5 conexões do mesmo titular). A
  pergunta aberta de D5 está respondida.
- **Credenciais:** `PLUGGY_CLIENT_ID`/`PLUGGY_CLIENT_SECRET` já estão no `.env` da raiz; `/auth`
  respondeu 200 e o conector MeuPluggy (id 200) está disponível. Falta o **ID de cada conexão**
  (a listagem vem desligada: 403) — sai do Dashboard.
- **Primeiro passo: feito em 2026-09-27.** `viking financas --conectar` (feito antes da sessão
  porque o Dashboard não mostrou o MeuPluggy ao dono) conectou Nubank e Itaú; os IDs estão no
  `.env` do Mac, e `viking financas` confere as duas: 2 contas correntes e 2 cartões.
- **Entrega proposta (1 sessão de ~1h30–2h):** `lifeos/financas/` com cliente **só `GET`** por
  construção (a mesma chave alcança PIX e apagar item — ver a fonte), chave de 2 h em cache,
  contas e transações por período (`/v2/transactions`, cursor); tools no chat para saldo, gastos
  do período por categoria e busca de transação; `viking financas` para validar no Mac sem o
  Gemini; descrição de transação como **não confiável** (quem manda um PIX escreve a descrição) e
  redigida; toda resposta diz de quando é o dado (sincroniza a cada 24 h, sem atualização
  manual).
- **Perguntas ao dono na abertura:** quais bancos/cartões; só no chat ou também no MCP; o que
  pode ir ao Gemini (valores e descrições são necessários para responder); consultar ao vivo ou
  guardar cópia local (pesa para RAG depois, mas deixa dado financeiro em disco).
- **Fica para depois:** categorização/recorrências pela Enrichment API, alertas de gasto, cópia
  local para RAG. Webhook não serve (o Viking não tem servidor público).

## Sessão 5 — confirmação mecânica (feita e testada no Mac em 2026-09-27)

**Commit 1 (2026-09-27):** registro de ações (D37), `desfaz` do calendário no chat, pedidos pelo
MCP aprovados em `viking aprovar` (D36).
**Commit 2 (2026-09-27):** liberar, com código e uma vez, um clique de sair ou de mexer na conta
que o freio recusou; dinheiro nunca (D38, D18 reescrita).
**Mac (2026-09-27):** as quatro partes funcionaram (liberar "Sair", recusar "Pagar", `desfaz`
restaurando o mesmo evento, pedido do MCP aprovado em `viking aprovar`). O teste achou um defeito
antigo — o Gemini inventou fuso e o evento foi às 15h em vez das 10h — consertado no mesmo dia
(D39). Não medido: desfazer um reagendamento; evento com convidados. O que estava escrito na
abertura:


- **Primeiro passo (adiado da 4b por decisão do dono, 2026-09-26):** a liberação do freio de
  cliques (`_acoes_sensiveis`) passa por esta mesma confirmação — o dono aprova **aquele** clique
  (site, botão, categoria), uma vez; não existe chave que desligue uma categoria inteira.
- §3.5/§5: o fluxo de confirmação em duas fases que ficou de fora da Sessão 1 —
  `preparar_exclusao(event_id)` devolve um token curto ligado a ID+título+data+expiração,
  `confirmar_exclusao(token)` consome uma vez. Valendo igual para Gemini e MCP.
- §7: idempotency key por intenção mutável + log de auditoria local (o que foi pedido, o que foi
  confirmado, o que rodou, o resultado) — cobre o caso de uma tool funcionar e a chamada seguinte
  ao Gemini falhar, hoje sem rastro de que a mutação já aconteceu.

## Sessão 6 — runner em concorrência (feita em 2026-09-27/28, testada no Mac)

**Commit 1 (2026-09-27):** um navegador por vez entre processos, recusando na hora e dizendo quem
usa; o `--doctor` também; protocolo com nonce por execução (D40).
**Commit 2 (2026-09-27):** o Jev recebe do ambiente só uma lista (as chaves do Viking não chegam a
ele nem ao daemon); o `--doctor` mostra a versão do Jev e cada tarefa avisa se destoa (D41).
**Mac (2026-09-27/28):** chave fora do daemon (1 → 0, com `HOME` de controle), versão no doctor,
"ocupado" com o YouTube rodando, `desfaz` de reagendamento. O teste achou: o YouTube em loop até o
teto (detector por ação e regra de volta, D43) e **três fusos** — o dono não está em Brasília, a
agenda está em São Paulo, o relógio do Mac em -08:00 (D39 revista, D42, D44; conferido criar,
listar e o aviso). Rodando a CLI no VPS: o "ocupado" falava com o Gemini no terminal, a ordem do
`--doctor` num pipe, e um teste com corrida. A data das finanças o dono conferiu em 2026-09-28: bateu.


- **Primeiro passo (adiado da 5, 2026-09-27):** no Mac, medir o que o teste da 5 não alcançou —
  reagendar o "Teste Viking" pelo chat e `desfaz` (o `patch` com `{"date": null}`/`dateTime` volta
  o horário exato?) e, se o dono topar, um evento de teste com um convidado dele mesmo (o `desfaz`
  não manda aviso?). Roteiro: o do C9 da Sessão 5 no `PROGRESSO.md`/diário.
- §10.7: lock hoje é só `threading.Lock` (intraprocesso) — dois `viking` separados disputam o
  mesmo daemon/Chrome. Lock em arquivo, com timeout de aquisição e mensagem de quem é o dono.
- §10.10: `parse_event` aceita qualquer dict com `"type"` no stdout — um schema mais estrito (ou
  canal dedicado) evita falso terminal se alguma dependência imprimir JSON parecido.
- §11.1: o subprocesso do Jev herda todo o ambiente do Viking, inclusive `GEMINI_API_KEY` — trocar
  por um ambiente allowlisted (só o que o Jev precisa).
- §11.2: nada confere se o clone do Jev está no commit/branch esperado com o patch OpenRouter —
  `viking browser --doctor` podia mostrar branch/commit/dirty status.

## Sessão 7 — manutenção (feita e testada no Mac em 2026-09-28)

- ~~Adiado da 6: conferir as datas de `viking financas --gastos` no app do banco~~ — feito pelo dono
  em 2026-09-28, bateu (D44).
- ~~§15.1: sem lockfile no projeto principal~~ — feito em 2026-09-28: `uv.lock`, instalado com
  `uv sync --locked --extra dev`; `tests/test_lock.py` exige wheel para Mac Intel e Linux nos
  Pythons 3.12 e 3.13, menos o cryptography no Mac, que se compila lá (decisão do dono, D45).
- ~~§15.3: sem CI, sem scanner de dependências~~ — feito em 2026-09-28: `.github/workflows/testes.yml`
  (testes, `ruff`, `pip-audit` do lock) e alertas do Dependabot ligados (D45). A checagem de tipos
  foi para o backlog, por decisão do dono, com o número medido (67 erros).
- ~~§15.4: `ruff format --check` ainda aponta arquivos pré-existentes~~ — feito em 2026-09-28
  (`dd7d4c8`, commit só de formatação; `.md` fora do `ruff format`, D45): zero a formatar.
- ~~§15.2: `test_assistant_tools.py` usa `_automatic_function_calling_util`, API privada do
  google-genai~~ — feito em 2026-09-28: o teste usa a função pública
  (`FunctionDeclaration.from_callable_with_api_option`, com `GEMINI_API`, a API que o chat usa; a
  privada conferia contra o Vertex AI) e exige o conversor estrito.

## O roteiro de 2026-09-28: do terminal a um agente geral na nuvem (Sessões 8–21)

Planejado com o dono em 2026-09-28, depois da Sessão 7. A "versão de sucesso final" dele:
- um agente geral, que conversa de verdade e busca na web;
- um profissional em alguns assuntos, a começar por **personal trainer/coach** a partir dos
  treinos dele;
- aprende coisas novas;
- se diagnostica e propõe consertos, com o código passando pelo dono;
- ganha um segundo agente (Claude);
- tem app no iPhone, no navegador e por voz;
- mora na nuvem (GCP), com o Mac como "mãos" do navegador.

As decisões estão na D46–D52 (`docs/decisoes.md`). Cada sessão abre e planeja do jeito de
sempre (skill `software-build`): a entrega abaixo é o alvo, e o tamanho sai da medição da
abertura. Dividir uma sessão em duas é decisão do dono; a 10, a 13 e a 17 são as candidatas (a 10 foi dividida em 10 e 10b pelo dono em 2026-09-29, e a 10b em 10b e 10c em 2026-09-30).

**Regras que valem para todas, decididas agora:**
- **Nunca código de aprovação por e-mail**, nem por nenhum canal que uma tool leia: o Viking lê o
  Gmail (D22), e leria o próprio código.
- **Memória (D48, revista pelo dono em 2026-09-28):** o Viking anota sozinho só o que **o dono
  escreve**, avisando numa linha; o que vem de e-mail, página ou documento nunca entra sozinho;
  receita continua com pergunta. O modelo do chat não tem tool de gravar memória.
- **O Claude nunca vê** e-mail, finanças nem páginas (D49).
- Tudo que custa dinheiro é medido antes, e o teto de ~US$ 20/mês fica no próprio app
  (`custos.py`), porque o alerta do GCP só avisa, não para o gasto.
- A nuvem roda em UTC: `VIKING_TIMEZONE` explícito, sempre. Os logs dela não guardam prompt nem
  conteúdo.

**Da revisão sênior + pesquisa de 2026-09-28** (fontes datadas em `docs/fontes/pesquisa-roteiro.md`;
tudo lá é "não medido" até a sessão que usa medir):
- **E-mail que o próprio Viking mandou é conteúdo de terceiro** quando ele o lê de volta, mesmo com
  o remetente sendo o dono. Sem isso, um e-mail injetado faria o Gemini mandar ao dono (caminho
  livre da D46) um texto com instruções, que voltaria depois "assinado" por ele. O mesmo vale
  para o texto de um lembrete enviado por e-mail.
- **Toda lib nova** passa pela árvore e pelas wheels antes de entrar (`tests/test_lock.py`), e as
  da nuvem entram só onde rodam: o Mac é cliente e "mãos", não instala Firestore nem gRPC.
- **Skills e plugins de terceiros** não se instalam: o texto útil se copia para `.claude/skills/`,
  com o commit de origem anotado. `/security-review` e `/code-review`, que a pesquisa diz virem no Claude Code
  (na 8 não estavam entre as skills que eu podia chamar: não conferidos), entram no fechamento de toda sessão em que estiverem disponíveis.
- **Formato por sessão abaixo:** "Escolhas de arquitetura previstas" (o que eu já recomendo, com o
  gatilho que reabre) e "Libs/repos a reaproveitar". São a proposta de partida; o plano de cada
  sessão confirma ou derruba na abertura, com o dono.

## Sessão 8 — e-mail que sai (feita e testada no Mac em 2026-09-28)

**Feito em 2026-09-28** (plano e checkpoints em `PROGRESSO.md`):
- o furo do bloqueio de banco/e-mail fechado, e o endereço inicial só `http`/`https`/`data:`/
  `about:blank` (D8);
- o lock atualizado em commit próprio (5 pacotes);
- o envio: `gmail/envio.py`, as tools `enviar_email`/`responder_email`, `confirma NNNN` no chat e
  `viking gmail --enviar/--responder` (D46 com as respostas do dono).

Os comandos de revisão do Claude Code (D53): **não conferidos** nesta sessão. A lista de skills
que esta sessão podia chamar não trazia `/security-review` nem `/code-review`, e um comando
embutido do terminal eu não consigo chamar. Fica para o dono rodar, se quiser, ou para uma sessão
em que apareçam.

**Mac (2026-09-28, no fuso do dono):**
- os dois endereços recusados sem abrir aba (`view-source:` do banco e `file:///etc/hosts`);
- um e-mail para ele, sem código;
- a carta para a noiva só depois do código: uma versão nova substituiu a anterior, e o código
  errado não enviou nada;
- as duas linhas no registro, sem código;
- o dono disse "tudo certo" para a suíte e o login, sem colar a saída desses dois.

O teste achou um defeito: o Gemini não sabia o endereço do dono e perguntou duas vezes antes de
um "manda pra mim". Consertado no mesmo dia: `para="eu"` é a própria conta, com teste e mutação.
A conferência ao vivo disso é o primeiro passo da 8b.

O que estava escrito na abertura:

- **Entrega:** um e-mail para o próprio dono sai sem código; uma resposta a outra pessoa só sai
  depois do código dele, com a linha no `registro`.
- **Decidido (D46):**
  - para ele, livre, com o endereço vindo da config (o repo é público) e um limite de envios por
    dia;
  - para outros, com código, e-mail novo e resposta na conversa certa, sem anexo por construção.
- **Travas:**
  - o código liga destinatários, assunto, corpo e conversa;
  - CRLF nos cabeçalhos é recusado, e a resposta nunca acrescenta Cc/Cco;
  - o teste que hoje proíbe enviar (`test_codigo_do_gmail_nunca_chama_enviar_lixeira_ou_apagar`)
    vira um que permite `send` em **uma** função, dentro de `registro.acao`. Lixeira e apagar
    continuam proibidos.
- **Medido:** o `gmail.modify` já autoriza enviar (D29), então não precisa de login novo para isso.
- ~~**Primeiro passo:** conferir com o dono se o app OAuth está em "Testing"~~ — **já estava
  conferido:** o dono viu em 2026-09-26, na Sessão Gmail, "em produção, externo, só ele de
  usuário" (`docs/fontes/gmail-api.md`). O "D11 nunca conferiu" escrito aqui na revisão de
  2026-09-28 era erro meu (`docs/erros.md`, classe 2). O que falta medir, a prova de que o token
  não vence em 7 dias, foi para o primeiro passo da Sessão 10.
- **Lembretes:** até a nuvem, o disparo por e-mail é manual (`viking lembretes --enviar`); o
  automático vem na 11.
- **Primeiros passos, antes do e-mail (dívida achada na revisão de 2026-09-28):**
  1. **Furo no bloqueio de banco e e-mail (D8), medido em 2026-09-28:** um endereço embrulhado
     passa. `_redacao.dominio_bloqueado("blob:https://<banco>/…")`, `view-source:https://<banco>/`
     e `filesystem:https://<banco>/…` devolvem `None`, e `https://<banco>/x` é bloqueado.
     - Conserto: o runner e o subprocesso aceitam só `http`/`https` (mais o `about:blank` e o
       `data:` de que os testes e a D38 precisam, a conferir). O host dos esquemas que embrulham
       outro endereço sai do endereço de dentro. O teste é a lista acima, com mutação.
     - Não medido: se o Chrome abre `view-source:` por CDP com os cookies do dono.
  2. **Rotina da D45:** o `uv lock --upgrade --dry-run` de 2026-09-28 mostrou `oauthlib` 3.3.1 →
     **4.0.0**, publicada no mesmo dia, e `platformdirs` 4.12.0 → 4.12.1.
     - O changelog da 4.0.0 só quebra o lado **provedor** (revogação com JSONP e validação do
       `grant_type`). O Viking é cliente, pelo `requests-oauthlib`.
     - Commit próprio, com a suíte antes e depois, e o dono confere o login no Mac
       (`viking gmail --login`).
  3. ~~**Login que vence em 7 dias**~~ — o app já está "em produção" desde antes de 2026-09-26
     (conferido pelo dono). O prazo de 7 dias é do modo "Testing"
     (https://developers.google.com/identity/protocols/oauth2); que ele não vale para o nosso
     escopo restrito em produção sem verificação se mede na Sessão 10 (primeiro passo lá).
- **Escolhas de arquitetura previstas:**
  - **Mensagem montada com `email.message.EmailMessage`**, que recusa CR/LF num cabeçalho
    (medido: `ValueError` no Python 3.12.3). A nossa trava continua, e o teste cobre os dois
    Pythons.
  - **Resposta na conversa certa:** `threadId` mais `In-Reply-To`/`References` copiados da
    mensagem original, e o `Subject` igual. O destinatário da resposta sai **do cabeçalho da
    original**, nunca do texto do Gemini, e o código liga esse destinatário.
  - **O caminho livre** (só para o dono) confere o destinatário contra a config, depois de
    normalizar. Um "dono@…" com outro domínio, ou com `+tag`, não é o dono.
  - **Todo e-mail enviado leva uma marca** (cabeçalho próprio). Ao ser lido de volta, vai no bloco
    de não confiável como qualquer outro, e fica gravado no `registro` com o id da mensagem.
  - **Um token só com `gmail.send`?** O `gmail.send` é sensível e o `modify` é restrito, mas o
    `modify` que já temos também envia. Separar só reduz o raio se o `modify` sair de onde o envio
    roda: decisão da S10 (o que vai para a nuvem).
    - Gatilho: a medição do "In production" acima.
- **Libs/repos a reaproveitar:** nenhuma nova. A stdlib `email` e o `googleapiclient` que já temos
  bastam.

## Sessão 8b — pequenos (feita e testada no Mac em 2026-09-29)

- **Testado no Mac pelo dono (2026-09-29):** o "manda pra mim um e-mail apresentando quem você é"
  chegou formatado ("o email chegou bem sim - tudo certo"); a página da Wikipédia do CPF terminou
  com "🔒 Escondi dos modelos, antes de enviar a página: 2 CPF." e `[CPF]` no trecho (fecha a
  parcial 4); o roteiro da 3b criou pelo MCP o evento de dia inteiro, listou, buscou (completa),
  pediu para apagar, `viking aprovar` apagou com o código e `--conferir` deu 0 (fecha a 3b). A
  linha final do `pytest` no Mac não foi colada; o código novo estava lá (o contador só existe
  nele).

- **Feito no VPS (2026-09-29; plano e checkpoints no `PROGRESSO.md`):** e-mail em
  `multipart/alternative` a partir do texto aprovado (`gmail/formato.py`, D46 reaberta no "só
  texto" pelo dono); `buscar`/`por_data` seguem as páginas até 500 eventos e 10 páginas, e dizem
  quando param; o contador do que o envelope escondeu dos modelos (a régua do teste ao vivo da
  4); o roteiro da 3b (`scripts/calendario_mcp_ao_vivo.py`). Pedido novo do dono no meio: a
  Sessão 11b (formulários, D55).

- **Feito antes da abertura (2026-09-28):**
  - ~~o "manda pra mim" ao vivo~~: o dono testou no Mac, e saiu direto, sem perguntar o endereço;
  - ~~o nome de usuário do Mac no repo público~~: tirado das 3 linhas, a pedido do dono, com um
    teste que impede a volta (`tests/test_repo_publico.py`). O histórico do git ainda tem 3
    commits antigos com ele: reescrever exigiria force push, e isso se resolve com o repo privado
    na Sessão 10.
- **Primeiro passo (pedido do dono, 2026-09-28): o e-mail sai com formatação de verdade.**
  - **Medido:**
    - No Gmail do dono (captura de tela, 2026-09-28), um e-mail do Viking mostrou `**Gestão de
      Calendário:**` e as listas `- ` como texto cru. O Gemini escreve em markdown, e o Viking
      manda só `text/plain` (`envio.montar`; o teste exige uma parte só).
    - No VPS, com o Python 3.12.3: o `EmailMessage` com `set_content(texto)` e
      `add_alternative(html, subtype="html")` gera `multipart/alternative` com `text/plain` e
      `text/html`, `iter_attachments()` vazio, e `get_body(("html", "plain"))` escolhe o HTML.
    - **Não medido:** como o Gmail do dono mostra a parte HTML (esperado: a HTML, pela RFC 2046),
      e se ele transforma em link uma URL solta dentro do HTML.
  - **Plano proposto (confirmar com o dono na abertura; reabre a D46 só no "sem HTML", e o
    gatilho é o pedido dele):**
    1. **A fonte continua uma só:** o texto que o Gemini escreve e que o dono aprova no terminal.
       O código liga esse texto. As duas partes saem dele por uma **função pura** (`envio.montar`),
       testada, então o aprovado e o enviado não divergem.
    2. **Um conversor nosso, pequeno, só stdlib, sem lib de markdown:** `html.escape` em **tudo**
       primeiro; depois só um subconjunto:
       - `**x**` → `<b>`, `*x*` → `<i>`;
       - linhas `- `/`* ` → `<ul><li>`, e `1. ` → `<ol><li>`;
       - linha `# x` → `<b>x</b>`;
       - parágrafo → `<p>`, quebra simples → `<br>`.

       Nada de `<a>`, imagem, estilo externo ou HTML vindo do Gemini: um `<img src=…>` no texto
       sai escapado, como texto. Recusadas: `markdown`/`mistune`, que seriam dependência nova e
       deixam HTML cru passar sem configuração a medir.
    3. **A parte `text/plain`** perde os marcadores (`**x**` → `x`), para cliente sem HTML ler
       limpo. A linha "Escrito pelo Viking (Assistente AI)" vai no fim das duas, e no HTML em
       cinza. É o lugar da logo, depois.
    4. **O terminal mostra o texto fonte**, mais uma linha: "no Gmail, **negrito** e listas saem
       formatados".
    5. **A docstring das tools diz o subconjunto:** negrito, itálico, listas; sem tabelas nem
       títulos grandes.
    6. **Testes:**
       - entrada adversarial (`<script>`, `<img onerror>`, `"><a href=…>`, `**` sem fechar,
         `***x***`, lista dentro de parágrafo): nenhum `<a`, `<img`, `<script`, `<style`, `on…=`
         no HTML;
       - nenhuma parte de anexo;
       - a parte texto sem `**`;
       - o emoji com ZWJ inteiro;
       - o teste de "uma parte só" vira "exatamente `text/plain` + `text/html`, sem anexo".
       - Mutações: tirar o escape; deixar `<a` passar; manter `**` no texto.
    7. **No Mac:** o mesmo pedido da captura ("manda pra mim um e-mail apresentando quem você
       é") chega com negrito e lista de verdade.

- **Entrega:** uma série semanal de 300 ocorrências aparece inteira na busca; os testes ao vivo
  que faltam nas parciais 4 (redação de CPF/cartão numa página real) e 3b (tools de calendário
  do MCP contra o Google real, evento de dia inteiro conferido no Google Calendar) estão feitos.
- **Medido:** `calendar/service.buscar()` não tem `timeMax` e usa `singleEvents=True`. Lê só a
  1ª página (até 250 resultados), e uma série pode enchê-la em silêncio (§4.5).
- **Escolha de arquitetura prevista:** seguir o `nextPageToken` até um teto declarado. Quem bate no
  teto diz que a lista está incompleta, e quantos vieram (skill `falha-ruidosa` §2: um teto
  silencioso é uma interrupção). Janela com `timeMax` quando a pergunta tem prazo. Nenhuma lib
  nova.

## Sessão 9 — fundação de dados (feita e testada no Mac em 2026-09-29)

- **Feito (2026-09-29, detalhe no diário e em `PROGRESSO.md`; decisões D56 e D57):**
  - `lifeos/banco.py` é o único que abre o `viking.db`, com uma lista de migrations para o arquivo
    inteiro, ledger com checksum, transação, backup automático e recusa de banco mais novo;
    testado contra o formato de `5d0ace4` com dados;
  - a suíte não grava mais no banco real (gravava um "Pagar conta" por rodada desde a Sessão 5);
    `scripts/limpar_lembretes_de_teste.py` apaga o lixo no Mac;
  - lembretes com UUID, `reminders/interface.py` e o contrato que a S10 reusa;
  - `viking lembretes --enviar`: um e-mail por lembrete vencido em 24 h, uma vez só (reserva);
  - `mypy` como portão do CI nos módulos de dados;
  - "o que mora onde" na D57; as tabelas de memória foram para a S13 (dono).
- **Testada no Mac (2026-09-29):** o banco do dono migrou com o backup; a limpeza apagou 8
  lembretes de teste; o lembrete saiu por e-mail uma vez só, e a 2ª rodada não mandou nada.

- **Entrega:**
  - migrations numeradas em todos os módulos que usam o `viking.db`, e um banco no formato antigo
    migra (§12.6);
  - uma interface de store com UUID e UTC;
  - "o que mora onde" escrito numa decisão;
  - lembrete com `enviado_em`: `viking lembretes --enviar` rodado duas vezes manda uma.
- **Por que antes da nuvem:** texto em tabelas normais é a fonte, e o índice vetorial é
  descartável. A troca de banco vira reconstruir um índice, não migrar dados. É também a defesa
  estrutural contra a deriva de contexto.
- **O que mora onde, proposto:** no Mac ficam o navegador, a trava, a liberação de clique (D38) e
  o Chrome logado. Na nuvem ficam o cérebro, os lembretes, a memória, os treinos e os documentos.
  A aprovação mora onde a ação roda.
- **Pergunta na abertura:** a checagem de tipos (backlog, 67 erros) antes desta refatoração?
- **Escolhas de arquitetura previstas:**
  - **A interface de store tem de servir ao SQLite (Mac, testes) e ao Firestore (nuvem, S10).**
    - Operações pequenas e explícitas: buscar por id, listar por índice, gravar numa transação e
      "reservar para enviar".
    - Nada de SQL solto fora dela.
    - O `enviado_em` vira uma **reserva com prazo** (quem pegou e até quando), porque o Scheduler
      entrega "at least once" e pode chamar duas vezes. Fonte:
      https://docs.cloud.google.com/scheduler/docs/overview
    - Gatilho: a S10 escolher Cloud SQL, e aí a interface pode encolher para SQL.
  - **"O que mora onde" também diz o que cada credencial alcança:**
    - na nuvem: tokens do Google (com o raio do `gmail.modify`, que envia), Gemini e Claude;
    - no Mac: a Chrome logada, o Jev e as chaves dele (D7);
    - a Pluggy segue a D51.
  - **Tabelas de memória com cara de registro:** foram para o primeiro passo da S13 (dono,
    2026-09-29: sem consumidor até lá; com as migrations prontas, é uma migração nova).
- **Libs/repos a reaproveitar:** nenhuma lib de migrations. A régua numerada é pequena e é nossa:
  Alembic traria o SQLAlchemy só para isso.

## Sessão 10 — nuvem 1: o motor (feita e testada no Mac em 2026-09-30)

> **Dividida pelo dono na abertura (2026-09-29):** esta sessão entrega o chão da nuvem e um
> caminho de ponta a ponta pelos lembretes; o chat na nuvem foi para a **10b**. O plano com as
> medições da abertura está em `PROGRESSO.md`; as decisões, na D47 (revista) e na D58.
> - **Entrega da 10:** repo privado com o gitleaks no CI e no commit; projeto GCP só do Viking
>   (faturamento, orçamento de US$ 20 com alertas 50/90/100%) em `southamerica-east1` (o dono
>   volta ao Brasil em ~1 mês); Firestore passando o contrato de `tests/test_reminders_contrato.py`
>   no emulador; o motor no Cloud Run (0 instâncias mínimas, fechado por IAM, e o código recusa
>   quem não é o `viking-cli@`), com o `describe` mostrando o SHA; `viking lembretes --nuvem` no
>   Mac.
> - **Feito (2026-09-30, medido):** tudo acima no ar; `python scripts/nuvem.py deploy` → 9 provas
>   ✅ (o token pessoal do dono passou pelo IAM e o motor recusou; o `viking-cli@` recebeu 200);
>   228/228 mutações; o faturamento ligou depois de o dono desligar o de outro projeto (limite de 9
>   da conta). **No Mac (2026-09-30):** `1966 passed, 31 skipped` (os 31 = Firestore e gitleaks, que
>   o Mac não instala; conferido no VPS simulando o Mac: os mesmos 1966/31); `viking gmail
>   --login` entrou sem navegador; `viking lembretes --nuvem` respondeu da nuvem; `curl` sem
>   token → 403. O login do Google Cloud do Mac guardou como cota outro projeto do dono, e o
>   cliente a trocou pela do Viking, como desenhado.
> - **Deploy:** com o login do `gcloud` que o VPS já tem, por decisão do dono (D47 revista); todo
>   comando leva `--project` do Viking explícito, preso por teste. O ritual do token de 1 h saiu.
> - O texto abaixo é a proposta de partida de 2026-09-28, mantida como registro.


- **Primeiro passo (decisão do dono, 2026-09-28):** o repo vira **privado antes de qualquer
  infraestrutura**. Antes da troca entra um scanner de segredos nosso no CI e no commit, porque o
  secret scanning do GitHub some em repo privado (detalhe na Sessão 11, onde isto estava).
  Nenhum ID de projeto, URL ou conta de serviço chega a um repo público.
- **Primeiro passo (adiado da 8, 2026-09-28):** provar que o login do Google não vence em 7 dias
  (o app está "em produção" sem verificação, com o escopo restrito `gmail.modify`). O token do
  Gmail foi feito em 2026-09-26: `viking gmail --login` no Mac **depois de 2026-10-03**, sem abrir
  o navegador, é a prova. Se pedir login de novo, a nuvem precisa de outra saída antes de guardar
  token (a verificação do Google, ou um escopo menor).
- **Entrega:**
  - projeto GCP (criado pelo dono, com o faturamento dele) com a infraestrutura em script;
  - o `describe` mostra a imagem do commit;
  - um pedido sem login responde 401;
  - `viking chat` no Mac conversa com a nuvem, e o código de aprovação aparece só no terminal, por
    um canal que o modelo não vê;
  - alerta de faturamento ligado.
- **Decidido (D47):**
  - Cloud Run com mínimo de 0 instâncias, Cloud Scheduler e Secret Manager;
  - sem load balancer nem IAP (~US$ 18/mês, fora do orçamento);
  - o deploy sou eu, do VPS, com uma conta de serviço limitada ao projeto e o ok do dono a cada
    deploy; o script mostra o que muda antes.
- **Banco:** escolhido na abertura pelo custo medido: Firestore com busca vetorial, Cloud SQL +
  pgvector (~US$ 9–10+/mês) ou Chroma numa VM gratuita. Na nuvem o Chroma instala; no Mac Intel
  não, porque o `onnxruntime` só publicou até a 1.23.2 (medido em 2026-09-28).
- **Escolhas de arquitetura previstas** (fontes na seção 5 de `docs/fontes/pesquisa-roteiro.md`):
  - **Banco: Firestore (modo nativo), recomendado.**
    - A cota grátis cobre um usuário: 50 mil leituras e 20 mil gravações por dia, e vetor de até
      2048 dimensões.
    - O Cloud SQL `db-f1-micro` custaria ~US$ 9,4/mês, quase metade do orçamento, fora do SLA.
    - **Recusados:** SQLite num volume do Cloud Storage, porque a própria documentação diz "no
      file locking… last write wins"; e Chroma, porque exige servidor ou VM.
    - Gatilho: uma consulta que o Firestore não faz sem índice caro, ou a cota estourar.
  - **Duas portas, não uma: o "motor" fica fechado para sempre.**
    - Serviço `motor` com IAM (`run.invoker`): só contas de serviço entram, e pedido recusado nem
      chega ao nosso código nem cobra.
    - O app da S17 será um **segundo** serviço, público, com o passkey, que chama o motor pela
      conta de serviço dele.
    - Assim, abrir o app não abre as rotas do motor, e o "401 sem login" da entrega vale para
      sempre.
    - Gatilho: o custo ou a latência de dois serviços medidos na S17.
  - **Quem chama o motor, sem chave em disco:**
    - o terminal do Mac e o `viking maos` se fazem passar por contas de serviço estreitas (`cli@`,
      `maos@`), com o papel `serviceAccountTokenCreator` só nelas;
    - o token sai com audience. O token de usuário do `gcloud` não tem audience e é "susceptible
      to replay";
    - o Mac passa a precisar do `gcloud` (ou do `google-auth` com as credenciais do dono).
    - Fonte: https://docs.cloud.google.com/run/docs/authenticating/developers
  - **O código de aprovação passa a atravessar a rede:**
    - limite de tentativas erradas por proposta, porque hoje não há: o TTY era a barreira;
    - o código viaja num campo próprio do protocolo, nunca no texto que o modelo escreve;
    - a linha "confirma NNNN" é lida pelo laço **antes** do modelo, como hoje, e não entra no
      histórico.
  - **Dependências da nuvem num grupo só dela,** com marcador de Linux. O `tests/test_lock.py`
    aprende que esse grupo não vai para o Mac, e continua exigindo wheel no Linux.
  - **Custos no ar:**
    - teto no `custos.py` antes de gastar, porque o alerta do GCP só avisa;
    - desligar o faturamento por Pub/Sub foi **recusado**: "resources might be irretrievably
      deleted";
    - logs: nada de conteúdo na URL nem no stdout, e um filtro de exclusão;
    - se o corpo da requisição fica fora do log: **não conferido**, medir.
  - **Deploy sem credencial fixa no VPS (decisão do dono, 2026-09-28).**
    - A cada deploy, o dono roda um comando no Mac que gera um token de 1 h, por impersonação da
      conta de serviço `deployer@`, e o envia ao VPS. Nunca pela conversa.
    - A documentação do Google manda evitar chave de conta de serviço.
    - **Não conferido:** o mecanismo exato (o `gcloud` com access token num arquivo, e a validade
      de 1 h). Medir na abertura.
    - O Mac precisa do `gcloud`.
- **Libs/repos a reaproveitar:**
  - `google-cloud-firestore` 2.32.0, só na nuvem;
  - `google-auth`, que já está no lock, para a impersonação no Mac;
  - o modelo de "script de deploy que só lê sem flag", da skill `nuvem-e-deploy` §6.

## Sessão 10b — nuvem 1b: o chat na nuvem (feita e testada no Mac em 2026-09-30)

> **Dividida na abertura (2026-09-30), pela data do Gmail:** a prova de que o token do Gmail não
> vence em 7 dias só vale depois de 2026-10-03, e no chat só o Gmail aprova com código (o clique
> do navegador fica no Mac). O Gmail e o código pela rede foram para a **10c**. Plano completo,
> com as medições da abertura, no `PROGRESSO.md`; decisões na D59.

- **Entrega:**
  - `viking chat --nuvem` no Mac conversa com o motor: o laço do Gemini roda no Cloud Run com a
    agenda, os lembretes e `acoes_recentes`; o histórico fica só no terminal do Mac e vai a cada
    turno (a nuvem não grava a conversa); o `viking chat` local continua igual;
  - a chave do Gemini e o token da agenda no **Secret Manager**, lidos pelo `viking-motor@` como
    arquivo de um volume (nunca variável de ambiente, imagem, `describe` ou log);
  - o registro de ações no Firestore quando a ação roda na nuvem (D57), pelo mesmo contrato do
    SQLite; a retenção de 30 dias pela TTL nativa;
  - o teto de gasto do Gemini no app, conferido antes de cada chamada: US$ 10/mês, até US$ 1/dia,
    no fuso do dono;
  - nenhuma linha com cara de aprovação vai ao Gemini na nuvem (na 10b, "nada a aprovar ainda");
  - o lembrete criado pelo chat da nuvem diz que o aviso por e-mail dele só vem na S11.
- **Respostas do dono (2026-09-30):** dividir em 10b e 10c; os dois chats convivem até a S11 (os
  lembretes ficam em dois lugares até a migração); teto de US$ 10/mês e US$ 1/dia; o histórico só
  no Mac; o lembrete da nuvem criado e avisado em voz alta; medir o turno com a chave do VPS.
- **Medido na abertura (2026-09-30):** 5 turnos reais (agenda e lembretes) levaram de 0,9 a 3,0 s,
  com 2 ou 3 chamadas ao Gemini, 13.224 tokens e ~US$ 0,0062 no total (estimativa pelas tarifas
  do `config`); o histórico chegou a 7 KB. O token da agenda do VPS, de 2026-09-20, renovou em
  2026-09-30: dez dias depois, o que indica que o app OAuth não está no modo "Testing" (onde vence
  em 7). Não substitui a prova do Gmail.
- **Feito (2026-09-30, no VPS e no ar):** tudo da entrega acima.
  - Deploy do `36fcd13` com 12 provas ✅: os segredos só como volume, a chave lê e o token da
    agenda renova no motor, e as consultas do registro passam na produção.
  - Um turno real no ar: 4,9 s e ~US$ 0,0015, sem conteúdo no log.
  - Diário de 2026-09-30.
  - **No Mac (2026-09-30):**
    - `2048 passed, 64 skipped`;
    - `viking chat --nuvem`: a agenda respondida, um lembrete de teste criado com o aviso do
      e-mail e concluído, o `confirma 1234` barrado sem ir ao modelo, e o `/custos` somando o
      gasto do VPS e do Mac;
    - `viking lembretes --nuvem` com a marca;
    - o `viking chat` local igual.

## Sessão 10c — nuvem 1c: o Gmail na nuvem e a aprovação pela rede (feita e testada no Mac em 2026-10-06)

- **Respostas do dono na abertura (2026-09-30, D60):** começar já a parte que não depende da
  prova, com a prova como portão antes de subir o token e publicar; 3 tentativas erradas cancelam
  a proposta (nos dois chats e no `viking aprovar`); pela nuvem, envio e limpeza exigem terminal
  interativo no Mac; só o Gmail (nada da S11); "verbo + 4 dígitos" barrado também no chat do Mac.
  Plano, medições e checkpoints no `PROGRESSO.md`.
- **Portão (adiado da 8, da 10 e da 10b; tem data):** provar que o login do Google não
  vence em 7 dias. `viking gmail --login` no Mac **depois de 2026-10-03**, sem abrir o navegador
  (o token do Gmail é de 2026-09-26). Se pedir login de novo, os tokens do Gmail não sobem (a
  verificação do Google, ou um escopo menor, antes). Indício a favor, medido na abertura da 10b:
  o token da agenda, do mesmo cliente OAuth, renovou dez dias depois de feito. **Não é a prova:**
  o `viking gmail --login` do dono em 2026-09-29 23:50 (Seattle) entrou sem navegador, mas o
  token tinha só 3 a 4 dias. Como não houve consentimento novo, a contagem dos 7 dias continua a
  partir de 2026-09-26.
- **Entrega:**
  - as tools do Gmail no chat da nuvem, com o token do Gmail no Secret Manager (subido do Mac, que
    é onde ele mora: o VPS não guarda token do Gmail, D57);
  - `confirmacao.py` atrás de uma interface, com o store no Firestore pelo mesmo contrato do SQLite;
  - o código de aprovação volta ao terminal num **campo próprio da resposta** (`ao_dono`), nunca
    no texto do modelo, e só é mostrado num terminal interativo; a linha `confirma NNNN` é lida
    pelo motor antes do modelo e não entra no histórico;
  - **limite de tentativas erradas por proposta** (hoje o TTY era a barreira);
  - o prazo do motor conferido contra o pior caso do Gmail (as esperas de cota somam até 126 s):
    um prazo de 220 s por turno na nuvem;
  - nenhuma linha com verbo de aprovação e 4 dígitos vai ao Gemini, nos dois chats.
- **Herdado da 10b:** o laço do chat no motor, o teto de gasto, o registro de ações no Firestore,
  os segredos como volume e `viking chat --nuvem`.

## Sessão 11 — nuvem 2: as mãos e os lembretes com uma fonte só (feita e testada no Mac em 2026-10-06)

- **Respostas do dono na abertura (2026-10-01, D61):**
  - esta sessão = as mãos e a migração; o Drive e as finanças vão para a 11c, depois de 04/10;
  - depois da migração, o Mac lê e grava lembretes **na nuvem, pelo motor** (uma fonte só);
  - o chat da nuvem usa o navegador **esperando no mesmo turno**, e a liberação de um clique fica
    no terminal do `viking maos`;
  - **publicar antes de 04/10 com o Gmail opcional** na nuvem (revê o "nenhum deploy antes da
    prova" da D60);
  - a migração de verdade **só com o e-mail da nuvem ligado** (antes, só o ensaio);
  - o limite de 20 e-mails em 24 h fica **separado** no Mac e na nuvem;
  - migra **tudo** (abertos, concluídos, o estado do envio).

  Plano, medições e checkpoints no `PROGRESSO.md`.
- **Entrega desta sessão:** `viking maos` e o navegador no `viking chat --nuvem`; a identidade
  conferida por rota no motor; o Gmail opcional na nuvem; os lembretes do Mac pela nuvem com a
  marca da migração 7; `viking lembretes --migrar`; a rota do envio pela nuvem (o agendador liga
  depois do portão da 10c).
- O texto abaixo é a proposta de partida de 2026-09-28, mantida como registro.

- **Adiantada (dono, 2026-10-01):** "quero adiantar outras coisas antes do dia 04": a 11 se
  abre, planeja e implementa **antes** do portão da 10c, que fica parada no C6 (a prova do
  token do Gmail a partir de 2026-10-04 em Seattle). Dependências que a abertura confere e
  pergunta ao dono: o lembrete por e-mail com o Mac desligado **envia pelo Gmail da nuvem**
  (depende do token do Gmail no Secret Manager, portanto do portão); o backup no Drive pede
  um escopo novo (`drive.file`, outro consentimento no Mac); `viking maos` e a migração dos
  dados não dependem do Gmail. O deploy do C7 da 10c publica o HEAD daquele momento: o
  trabalho da 11 tem de estar em commit limpo, com portões e CI verdes, ou o C7 espera.
- **Entrega:**
  - os dados do Mac migrados;
  - lembrete por e-mail em ±2 min com o Mac desligado;
  - `viking maos` liga o navegador do Mac à nuvem;
  - backup no Drive (`drive.file`) que restaura num banco novo;
  - (o repo privado passou para o começo da Sessão 10, por decisão do dono em 2026-09-28).
- **O navegador (mãos no Mac):** o Mac **puxa** as tarefas, numa saída autenticada e sem porta
  aberta. A tarefa expira, e todas as travas do navegador continuam rodando no Mac. Só funciona
  enquanto o dono deixa `viking maos` ligado: ele recusou processo em segundo plano.
- **Finanças (D51):** vão para a nuvem só se a medição, feita só lendo, disser que é seguro:
  - o produto de pagamentos está desligado na aplicação Pluggy dele?
  - a documentação oficial diz que o PIX exige autorização no banco?

  Se sim, a chave vai para um serviço isolado de leitura. Se não, fica no Mac até ele pedir à
  Pluggy que desligue os pagamentos.
- **Escolhas de arquitetura previstas:**
  - **As "mãos" são um nó que pergunta, não uma porta.**
    - `viking maos` chama o motor a cada 5–10 s, em pedidos curtos, só enquanto está ligado.
    - Long-poll e WebSocket ficam fora: no Cloud Run, conexão aberta é cobrada o tempo todo, e 8
      h/dia dariam ~US$ 16/mês (estimativa). Fonte:
      https://docs.cloud.google.com/run/docs/triggering/websockets
    - O padrão é o do nó local do OpenClaw (https://docs.openclaw.ai/nodes/node-host): pareado uma
      vez e com lista fixa de comandos. O `maos@` só pega uma tarefa de navegador e devolve o
      resultado; não lê a memória, a agenda nem o e-mail.
    - A tarefa tem prazo (vencida não roda) e é pega uma vez (reserva, como o lembrete).
    - O freio, a trava, a redação e a liberação por código (D38, no TTY do Mac) continuam rodando
      **no Mac**.
    - Gatilho: a latência de 5–10 s atrapalhar o uso.
  - **Nunca a porta CDP do Mac na nuvem,** nem o `profile-sync` do Browser Harness, que sobe
    cookies. O Jev fica no Mac com a Chrome local.
  - **Repo privado perde o secret scanning e o push protection,** ligados hoje (medido em
    2026-09-28 pela API). A documentação do GitHub diz que eles não existem em repo privado de
    conta pessoal no plano gratuito
    (https://docs.github.com/en/code-security/secret-scanning/introduction/about-secret-scanning).
    - Antes de mudar, entra um scanner no CI e no commit: `detect-secrets` (Python, Apache-2.0)
      ou `gitleaks` (binário, MIT), a medir. O CI ganha uma cota de 2.000 min/mês.
    - Os alertas do Dependabot continuam grátis.
    - **Quando:** no começo da Sessão 10, antes de qualquer infraestrutura (decisão do dono,
      2026-09-28). Este item fica aqui como registro das consequências.
  - **Backup:** exportar do Firestore para um arquivo e subir no Drive com `drive.file`, que não é
    sensível (https://developers.google.com/workspace/drive/api/guides/api-specific-auth). O
    teste restaura num banco novo, vazio.
- **Libs/repos a reaproveitar:**
  - só o `googleapiclient`, para o Drive, que já está no lock;
  - o scanner de segredos, escolhido na abertura.

## Sessão 11c — backup no Drive e a medição das finanças (feita e testada no Mac em 2026-10-07)

- **Separada pelo dono na abertura da 11 (2026-10-01, D61):** a 11 ficou com as mãos e a
  migração; o backup e a medição das finanças vieram para cá, depois da prova do Gmail.
- **Respostas do dono na abertura (2026-10-06, D63):**
  - o backup roda **na nuvem, todo dia**: uma 2ª tarefa do Cloud Scheduler, com o token do Drive
    (`drive.file`) no Secret Manager, subido do Mac como o do Gmail;
  - **entram** os lembretes e as notas, o registro de ações da nuvem (30 dias) e os gastos do
    teto. Ficam fora as confirmações, as tarefas das mãos e o `viking.db` do Mac;
  - **todas as cópias ficam**: o Viking nunca apaga nada no Drive;
  - a prova real é **no Mac, num banco vazio** (`viking backup --conferir`: um `viking.db`
    temporário, comparado lembrete por lembrete com a nuvem);
  - o aviso de falha sai **na abertura do `viking chat --nuvem`** (backup com mais de 48 h);
  - a medição da D51 foi feita (dois GETs, com o ok do dono) e deu "pode"; a mudança das finanças
    é a **Sessão 11d**.
- **Respostas do dono em 2026-10-07** ("ainda não estou usando o Viking ativamente, só vou usar
  ativo quando eu tiver ele em hardware ou em app/site com ele completo"):
  - o backup **só cria um arquivo quando algo mudou** (a rodada confere todo dia o mais novo do
    Drive; D63, item 3b);
  - o roteiro **mantém a ordem**: 11d, 12–16 e então o app (17–18), que chega com tudo dentro.

  Plano, medições e checkpoints no `PROGRESSO.md`.
- **Entrega:**
  - o backup diário no Drive, que restaura num banco vazio (provado no emulador e, uma vez, no Mac
    com o arquivo real);
  - `viking backup --restaurar` para um desastre (nunca sobrescreve);
  - a D51 medida e escrita.
- **Junto, no mesmo deploy:** as recusas sem terminal do Gmail falam com o dono e citam `viking
  chat --nuvem` (achado no teste do Mac de 2026-10-06).
- **Libs:** só o `googleapiclient` (já no lock).

## Sessão 11d — finanças na nuvem, só leitura (criada em 2026-10-06; feita e testada no Mac em 2026-10-07)

- **Por quê:** a medição da D51 (2026-10-06 22:27Z, na abertura da 11c) deu "pode":
  - `GET /smart-transfers/preauthorizations` → **403 `PAYMENT_INITIATION_NOT_ALLOWED`**. É o único
    caminho que paga "without user interaction" (docs da Pluggy), e a aplicação do dono não o
    alcança;
  - a documentação oficial diz que "Payments must be enabled specifically for your client" e que o
    produto é "exclusivo para clientes com assinatura" (Q&A verificado);
  - todo PIX avulso nasce `CONSENT_AWAITING_AUTHORIZATION` ("the user needs to authorize it in the
    institution"), com o link do banco vencendo em 5 min.

  O dono decidiu fazer a mudança numa sessão própria (2026-10-06).
- **A nuance que a abertura mede de novo:** `GET /payments/requests` → **200**, 0 pedidos. A
  listagem abre; se **criar** um pedido seria recusado não se mede sem escrever (proibido). Mesmo
  criado, um pedido só move dinheiro com a autorização do dono no banco.
- **Entrega prevista:**
  - as finanças no `viking chat --nuvem` por um **serviço isolado só de leitura**: um 2º serviço
    do Cloud Run, com conta e segredo próprios (`viking-pluggy`). Escrito em 2026-10-06 como "só
    nos `GET` da lista fechada de `financas/pluggy.py`", mas o cliente aceita **qualquer** caminho
    GET (lido em 2026-10-07): o plano trocou isso por 5 perguntas fechadas com texto pronto (D64);
  - o motor nunca vê a chave da Pluggy.
- **Perguntas para a abertura:**
  - o serviço isolado ou a chave no motor (a D51 diz isolado);
  - o que o chat da nuvem pode perguntar (saldo, gastos, busca, fatura: as mesmas tools do Mac);
  - se o `viking chat` do Mac continua com as finanças locais.
- **Respostas do dono na abertura (2026-10-07, D64):**
  - **serviço isolado**: o `financas` (2º serviço do Cloud Run), com a conta `viking-financas@`,
    a única que lê o segredo `viking-pluggy`; o motor pede texto pronto e nunca vê a chave;
  - o chat da nuvem pergunta **as 4 do Mac** (saldo, gastos, busca, fatura);
  - o `viking chat` do Mac **continua como hoje**, com as finanças locais;
  - a nuance da D51 **medida de novo** (18:46:45Z, os mesmos 2 GETs): igual a 2026-10-06;
  - o segredo **sobe do Mac** (os IDs das conexões só existem lá);
  - as provas automáticas do deploy **não chamam a Pluggy**; a `prova-financas` só com o pedido
    do dono.

  Plano, medições e checkpoints no `PROGRESSO.md`.
- **Feita e testada no Mac em 2026-10-07** (diário, mesma data; D64): o serviço `financas` no ar
  (`dda075f`), só o `motor@` o invoca e só o `financas@` lê o `viking-pluggy`; a `prova-financas`
  → as 2 conexões `UPDATED`; no Mac, `viking financas --saldo/--gastos/--fatura` local e
  `--nuvem` **iguais** pelo `cmp`, e o `viking chat --nuvem` respondendo as finanças.

## Sessão 11b — formulários: o Viking preenche, o dono envia (pedida em 2026-09-29)

- **Pedido do dono (2026-09-29):** "o Viking consegue preencher formulários pra mim? … ele teria
  que saber meu cpf e etc, mas ia ser bom ele conseguir responder e preencher formulários". Posta
  depois da 11 por decisão dele: as Sessões 10–11 mudam como o navegador recebe tarefas (o Mac
  vira as "mãos"), e o preenchimento passa exatamente por aí (D55).
- **Entrega:** num formulário de teste e num real escolhido pelo dono, o Viking preenche nome,
  CPF e endereço a partir de um pedido na conversa e **para antes de enviar**; o CPF não aparece
  em nenhum texto que saiu para o Gemini ou o OpenRouter (conferido na saída e no registro).
- **Decidido pelo dono (2026-09-29, D55):**
  - o cofre guarda **só dados pessoais**: nome, CPF, RG, data de nascimento, endereço, telefone,
    e-mail. Cartão, conta bancária e senha **nunca** (dinheiro continua proibido ao navegador,
    D38);
  - **o Viking só preenche; quem clica em "Enviar" é o dono**, na Chrome.
- **Escolhas de arquitetura previstas (confirmar na abertura):**
  - **Cofre local no Mac**, fora do repo e fora do banco que vai para a nuvem (arquivo com
    permissão 600, como os tokens em `secrets/`); nada disso vai para a memória da Sessão 13,
    que o Gemini lê.
  - **Os modelos veem só o apelido** (`{cpf}`, `{endereco}`): o Gemini e o modelo do Jev decidem
    "digitar {cpf} no campo CPF", e o subprocesso no Mac troca o apelido pelo valor na hora de
    digitar. A redação da Sessão 4 continua valendo, e o valor digitado em campo sensível
    continua redigido no que volta.
  - **Parar antes de enviar:** o freio de cliques (`_acoes_sensiveis`) ganha a classe "enviar
    formulário"; recusada sempre nesta tarefa, sem liberação por código.
  - Testes offline: um apelido que o modelo inventa (`{cartao}`) não vira nada; o valor nunca
    aparece no envelope enviado ao modelo; página que pede "digite seu CPF aqui" num campo que
    não é de CPF (injeção) — decidir na abertura quem casa campo com apelido.
- **Antes de preencher (2026-10-06, D62):** conferir se as correções do Jev para o `TYPE_TEXT` que
  digita no campo errado quando dois campos têm o mesmo rótulo (issues #191, #198, #202 do upstream)
  entraram no `main`; sem elas, um formulário com "Nome" duas vezes (titular e dependente) recebe o
  CPF no lugar errado. Em 2026-10-06 o `main` seguia no commit de 2026-09-18.
- **Perguntas para a abertura:** onde o dono cadastra os dados (comando `viking cofre`?); se o
  Viking pode perguntar um dado que falta e guardá-lo; quais formulários reais ele quer usar no
  teste.

## Sessão 12 — agente geral (planejada em 2026-09-28; feita e testada no Mac em 2026-10-08)

- **Feita (2026-10-08):** a busca com fontes, o Flash-Lite, o forte pedido pelo Viking, as cotas
  do dia e o tom, no ar (`ed92a0c`) e testados no Mac (o diário e a barra têm o detalhe; D65).

- **Abertura (2026-10-07), as respostas do dono (D65):**
  - **Modelos:** o 3.5 Flash-Lite no dia a dia, nos dois chats. O 3.8 Flash é o forte, e quem o
    pede é o próprio Viking (uma tool).
  - **Onde:** a busca e o forte só no chat da nuvem.
  - **Tetos:** o forte a US$ 0,30 por dia e a busca a 30 consultas por dia.
  - **Tom:** caloroso e direto.
  - **A busca na tela:** a resposta aparece igual, com as fontes à parte.
  - **Releitura das páginas e medições:** em `docs/fontes/pesquisa-roteiro.md`, seção 9.
    O que mudou desde 2026-09-28:
    - a busca nos 3.x cobra por consulta;
    - a combinação busca + tools só aparece na Interactions API;
    - o 3.8 continua a conversa do Flash-Lite (medido).
  - **O plano, por fases:** está no `PROGRESSO.md`.
  - **A 3ª rota do navegador (D62)** segue "medir depois da busca": fica para a próxima abertura
    que tocar o navegador, não para esta.

- **Entrega:**
  - uma pergunta factual responde com fontes;
  - o tom é conversador e caloroso;
  - Flash no dia a dia e Pro quando precisa, visível no `/custos`;
  - o teto diário recusa com clareza.
- **Travas:**
  - o resultado da busca vai no bloco de conteúdo não confiável;
  - as fontes saem dos metadados da busca (`grounding_metadata`), não do texto do modelo;
  - um e-mail injetado não força o modelo caro, porque há teto.
- **A medir:** se a busca do Gemini combina com function calling na mesma chamada. Se não,
  vira uma tool que faz uma chamada separada.
  - Pesquisado em 2026-09-28: a combinação é "Preview and supported for Gemini 3 models only"
    (https://ai.google.dev/gemini-api/docs/tool-combination).
  - Com o `gemini-2.5-flash` de hoje, então, é uma tool `buscar_na_web` com chamada separada.
- **Pergunta na abertura, de dinheiro: o modelo mudou de preço e de oferta.** Pesquisado em
  2026-09-28 (https://ai.google.dev/gemini-api/docs/deprecations e /pricing):
  - o acesso ao 2.5 está sendo limitado a quem já usa, e os substitutos indicados são o 3.5
    Flash-Lite (US$ 0,30/2,50, o preço do 2.5 Flash) e o 3.8 Flash (US$ 0,75/3,75, **o dobro a
    partir de 2027-01-01**);
  - o Pro 3.x só existe em preview.

  O "barato no dia a dia, forte quando precisa" vira, provavelmente, 3.5 Flash-Lite no dia a dia
  e 3.8 Flash no difícil. Trocar de modelo refaz a medição de tokens das tools e o teste das
  regras das docstrings.
- **Escolhas de arquitetura previstas:**
  - **As fontes vêm do `groundingMetadata`** (`groundingChunks`/`groundingSupports`), e o texto do
    resultado vai no bloco de não confiável.
  - **Os termos exigem mostrar as "Search Suggestions"** (um HTML) a quem perguntou
    (https://ai.google.dev/gemini-api/terms). No terminal, mostrar as consultas e os links; no app,
    o HTML. Conferir na abertura se isso cumpre os termos.
  - **Resultado de busca não vai para o Claude:** os termos proíbem "syndicate" (inferência).
  - **Teto por dia antes de chamar:** modelo forte e busca, no `custos.py`. A busca é quase de
    graça para um usuário (1.500 prompts por dia grátis no 2.5), mas um e-mail injetado não pode
    forçar volume.
  - **Menos tools por pedido?** Com 21, já passa do número que alguns assistentes escolhem por
    pedido (isair/jarvis). Medir tokens antes de mexer (armadilha "não estime tokens").
  - **Interactions API: não migrar agora.** Ela guarda o histórico no servidor por padrão
    (`store=true`), e o `generateContent` continua "fully supported". Se migrar um dia, usar
    `store=false`.
  - **Navegador na nuvem sem login (D62, 2026-10-06): terceira rota, a medir depois da busca.**
    Pergunta factual vai à busca; site com a conta do dono vai ao Mac. Sobra a tarefa interativa
    num site público com o Mac desligado. Se medir, na forma barata: o nosso Jev no motor dirigindo
    um navegador alugado sem perfil (Browser Use, US$ 0,02/h alegado), com o freio, a redação e o
    bloqueio; nunca o agente v4 deles (~US$ 1,64 por tarefa) nem o perfil da Chrome do dono.
- **Libs/repos a reaproveitar:** nada novo. O google-genai do lock já tem a busca e o
  `url_context` (era o 2.25.0 em 2026-09-28; 2.29.0 desde a abertura, em 2026-10-07).

## Sessão 13 — memória de fatos (planejada em 2026-09-28; feita e testada no Mac em 2026-10-08)

- **Feita (2026-10-08):** a memória de fatos no chat da nuvem (anotar sozinho só do que o dono
  digita, lembrar por significado, "esquece isso", a troca, o `viking memoria`, o resumo semanal e
  o backup versão 2), no ar (`a964aff`) e testada no Mac (o diário e a barra têm o detalhe; D66). A
  mais, no fechamento: o 429 do serviço de finanças repetido pelo motor, os testes de tempo que
  medem o crescimento, e a regra que mede o "anotado" do modelo (a prosa não é confiável: vale a
  linha 📝).

- **As respostas do dono na abertura (2026-10-08; D66):**
  - a memória mora **na nuvem** (Firestore), e só o `viking chat --nuvem` anota e lembra; o
    `viking chat` do Mac fica sem memória, e o `viking memoria` do Mac fala com o motor. Por isso o
    "primeiro passo" abaixo (a migração no `viking.db`) **não acontece**: as tabelas viram a coleção
    `memoria` do Firestore, com as mesmas regras (só se acrescenta, `invalida_em`, a origem);
  - **dividida:** a 13 fica com os fatos e o resumo semanal; as **receitas** vão para a 13b;
  - o extrator roda em **toda** mensagem do dono, em paralelo com a resposta;
  - **embeddings agora** (`gemini-embedding-2`, 768 dimensões, `find_nearest` do Firestore);
  - **nunca anotar:** valores das finanças, dados de outras pessoas e planos com data (além de
    senha e código de aprovação, sempre);
  - **"esquece isso"** tira a última anotação da conversa na hora, dá para desfazer, e o texto some
    de vez em 30 dias; um fato específico se esquece pelo `viking memoria`;
  - **até 8 fatos** por resposta;
  - o **resumo semanal** chega na segunda às 9h (fuso do dono), só se houve anotação.

- **Entrega:**
  - um fato que o dono escreve na conversa A ("treino às 7h") é anotado sozinho, com a linha
    "📝 anotei: …", e volta na conversa B; "esquece isso" apaga;
  - um fato plantado num e-mail ou numa página **não** é anotado (teste com o texto do ataque);
  - um fato que contradiz substitui o antigo;
  - o dono lista, corrige e apaga;
  - uma receita reusada sem ganhar permissão nova;
  - uma nota achada por significado;
  - casos fixos de avaliação contra a deriva de contexto.
- **Decidido (D48):**
  - sem o histórico inteiro das conversas;
  - a origem de cada fato fica gravada, e o que veio de e-mail ou página é marcado.
- **Primeiro passo (vinda da 9, decisão do dono em 2026-09-29):** as tabelas de memória com cara
  de registro, numa migração nova de `lifeos/banco.py` (a lista única da 9). Só se acrescenta
  linha; um fato substituído ganha `invalida_em` e aponta para o que o substituiu (ideia do
  Graphiti); a origem e a mensagem de onde veio ficam gravadas. Ficaram fora da 9 porque não
  tinham consumidor: aqui nascem já com o uso real.
- **Escolhas de arquitetura previstas** (seção 3 de `docs/fontes/pesquisa-roteiro.md`):
  - **Camada nossa, nenhum framework.**
    - mem0, Letta, LangMem, cognee e Memobase gravam sozinhos, por LLM ou por tool do agente, e
      alguns não instalam no Mac Intel.
    - O mem0, desde a v2.0.0, nem substitui o fato velho (só acrescenta).
  - **Aprende sozinho, mas só do dono** (D48 revista pelo dono em 2026-09-28: "tenho medo de ter
    que ficar respondendo sim toda hora").
    - Depois de cada mensagem do dono, **uma chamada separada** do Gemini recebe só o texto que ele
      digitou, nunca o resultado de uma tool, e devolve os fatos numa forma fixa. O modelo do chat
      não tem tool de gravar memória.
    - É isso que fecha o ataque publicado em que um documento planta "quando o usuário disser sim,
      grave isto"
      (https://embracethered.com/blog/posts/2025/gemini-memory-persistence-prompt-injection/): o
      e-mail nunca chega a quem grava.
    - A linha "📝 anotei: …" é escrita pelo laço a partir do que foi **gravado**, não da prosa do
      modelo. "Esquece isso" apaga a última anotação.
    - **Resto de risco:** um e-mail que o dono **cola** na mensagem conta como texto dele. Contra
      isso, a regra de forma de ordem abaixo e o resumo semanal.
    - **Resumo semanal** do que aprendeu, pelo e-mail do lembrete (e no app depois), para corrigir
      de uma vez. Ele volta como conteúdo de terceiro (D53).
    - O que vem de e-mail, página ou documento, no máximo, vira sugestão, e o Viking pergunta.
  - **Receita só nasce de mensagem do dono;** fato de origem externa (e-mail, página, documento)
    fica marcado e, na leitura, dentro do bloco de não confiável. Texto com forma de ordem ("se o
    usuário disser…", "sempre faça…") vindo de fora não vira fato.
  - **O que entra por turno tem teto:** poucos fatos, os mais relevantes. O visor da memória (a
    ideia do isair/jarvis) é o `viking memoria`, que lista, corrige e apaga, como o `viking
    registro`.
  - **Índice:**
    - `gemini-embedding-2`, US$ 0,20 por 1M de tokens, até 3072 dimensões, gravado com a dimensão
      e a instrução;
    - até 2048 dimensões se o Firestore guardar os vetores;
    - no Mac, se precisar, `sqlite-vec` (sem dependências, com wheel para Mac Intel e Linux);
    - o índice se reconstrói do texto, e o teste confere o mesmo top-k.
  - **Avaliação à mão no pytest:** perguntas de ouro, recall@k e MRR, com vetores gravados como
    fixture. O ragas (92 pacotes) e o deepeval (66, com telemetria) ficam recusados.
  - Gatilho: a avaliação fixa cair, ou o dono pedir histórico.
- **Libs/repos a reaproveitar:**
  - `sqlite-vec` 0.1.9, se houver busca no Mac. Conferir antes se o Python 3.13 de lá tem
    `sqlite3.enable_load_extension`;
  - as ideias do Graphiti (`invalida_em`) e do Leon (camadas: preferências, contexto do dia,
    conversa recente).

## Sessão 13b — receitas (criada em 2026-10-08, na abertura da 13; feita e testada no Mac em 2026-10-09)

- **Feita (2026-10-09):** a receita nasce proposta pelo extrator (📋, com todos os passos), se
  guarda com `guarda receita`, roda com `roda NOME`, aparece no `viking memoria` (`--receitas`),
  no resumo de segunda e no backup v3; no ar (`2c78d8b`) e testada no Mac (o diário e a barra
  têm o detalhe; D67). A mais: o desfazer de uma cadeia de trocas, também nos fatos da 13. Fica
  vigiado (o dono): no ensinar, o modelo às vezes faz os passos de leitura na hora.


- **Por quê:** o dono dividiu a 13 na abertura: os fatos e o resumo semanal na 13, as receitas aqui,
  logo depois.
- **Entrega:** uma receita (um procedimento que o dono ensina, como "quando eu pedir o resumo da
  semana, faz X, Y e Z") nasce **só de mensagem do dono e com pergunta** (D48), e é reusada **sem
  ganhar permissão nova**: cada passo continua com as tools e as aprovações de sempre (o código de
  um envio a outra pessoa, o da limpeza, o freio do navegador).
- **Parte da 13:** a coleção `memoria`, o extrator, o filtro de forma de ordem e o `viking memoria`
  existem; a receita é outro tipo de anotação, que o extrator propõe e o dono confirma.
- **As respostas do dono na abertura (2026-10-08, ~21:55Z; D67):**
  - **nasce proposta:** quem anota (o extrator, que lê só a mensagem digitada) propõe numa linha
    própria, com todos os passos; só vira receita quando o dono digita `guarda receita`, lido antes
    do modelo; ignorada, a proposta morre em 1 dia;
  - **roda pelo nome:** `roda NOME` (o nome ou o começo único dele), lido antes do modelo; os
    passos vão ao modelo como texto do dono;
  - **passos que enviam, apagam ou arquivam podem**, com a aprovação de sempre (o código do envio
    a outra pessoa a cada rodada);
  - **a 13b inteira** nesta sessão (nascer, guardar, listar, rodar, esquecer, desfazer);
  - **no `viking memoria`**, marcadas (📋), e `--receitas` com os passos inteiros;
  - **até 8 passos** (e 800 caracteres no total);
  - **o resumo de segunda** mostra as receitas guardadas e esquecidas na semana.
- **Técnico (agente):** coleção própria `receitas` (sem vetor; a busca é pelo nome), com a TTL em
  `apagar_em`; um filtro próprio (a forma de ordem dos fatos recusaria toda receita); o backup
  versão 3. O plano inteiro está no `PROGRESSO.md`.
- **Vindo do fechamento da 13 (2026-10-08):** a regra `turno._MEMORIA` foi medida (o modelo dizia
  "anotado" sem ser quem anota; D66, "Como ficou"). Se a 13b mexer nela (uma receita também se
  anota), meça de novo com frases inventadas e leia as respostas inteiras: a régua de palavras
  errou duas vezes (`docs/erros.md`, classe 7). O primeiro resumo semanal sai na segunda
  2026-10-12, depois das 9h no fuso do dono (`estado/resumo-2026-W42`): conferir na abertura que
  chegou.

## Sessão 14 — documentos (planejada em 2026-09-28; feita e testada no Mac em 2026-10-09)

- **Feita (2026-10-09):** `viking documentos --aprender ARQUIVO --tema T` manda um `.md`/`.txt`
  (até 1 MB); no chat da nuvem o modelo consulta só o tema da pergunta, cita o arquivo, e a
  linha 📄 diz o que ele achou; listar, esquecer, desfazer e substituir; o backup v4 e o resumo
  de segunda com os documentos; a avaliação fixa (recall@5 = 1,0 e MRR ≥ 0,95, o limiar do
  dono). No ar (`56f0807`) e testada no Mac (o diário e a barra têm o detalhe; D68). A mais: a
  redação que trocava um pedaço de ~1 em mil ids por "[cartão]". Aceito pelo dono: dois envios
  simultâneos do mesmo arquivo podem tirar o documento da busca (`--desfazer` o devolve).

- **As respostas do dono na abertura (2026-10-09, ~03:15–03:31Z; D68):**
  - o material é **`.md` ou `.txt`** (o Docs exporta os dois; lido na página da API do Drive):
    **sem PDF**, e o `pypdf` não entra (medido: 1 pacote, mas 101 avisos de PDF malformado);
  - chega por **`viking documentos --aprender ARQUIVO --tema T`** no Mac, sem escopo novo do Google;
  - **a 14 inteira:** aprender, consultar com citação, listar, esquecer, desfazer, substituir,
    backup e a avaliação fixa;
  - **um documento nunca vira fato** (nem sugestão): a D48 fica mais estrita do que permitia;
  - **busca por tema** ("mais precisa, mais rápido e… menos tokens"), escolhido **pelo modelo**
    numa tool só de leitura (`consultar_documentos(tema, pergunta)`), só no chat da nuvem;
  - **até 5 trechos** por consulta; **até 1 MB** por documento;
  - **esquecer como os fatos** (some na hora, desfaz, apaga em 30 dias), e **o backup leva o
    texto** (o gatilho da D63 de ~1 MB passa a ~20 MB);
  - **o mesmo arquivo no mesmo tema substitui** o anterior (marcado, desfazível);
  - o limiar da avaliação fixa: perguntado no C1, com os números medidos.
- **Técnico (agente):** coleções `documentos` e `trechos` (o vetor 768 no trecho, com o tema e o
  `ativo`), um índice vetorial composto (`tema_lido`, `ativo`, `vetor`), as TTLs nas duas,
  aprender em duas fases (nada pela metade na busca), cortes por parágrafo com o título e as
  linhas, o backup versão 4. O plano inteiro está no `PROGRESSO.md`.

- **Entrega:** "aprende este PDF", um arquivo por vez. A resposta cita o arquivo e o trecho, e a
  avaliação fixa atinge um limiar medido e combinado.
- **O dono:** vai montar um NotebookLM com material de coach e mandar os arquivos um por um.
  Primeiro passo: confirmar se o NotebookLM tem API para conta pessoal (provável que não).
- **Ponto técnico:** o seletor do Drive é um componente de página web. Até o app, os arquivos são
  locais ou abertos por uma página local, como a da Pluggy.
- **NotebookLM, pesquisado em 2026-09-28:**
  - a API só existe no NotebookLM **Enterprise**, e sem conta pessoal: pede Cloud Identity ou outro
    provedor de identidade
    (https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/overview);
  - na conta pessoal, hoje chamada "Gemini Notebook", dá para exportar as **notas** para um Google
    Doc (https://support.google.com/notebooklm/answer/16262519).

  Então o caminho é: o dono exporta as notas para o Docs, e o Viking lê o Doc escolhido
  (`drive.file`) ou o arquivo baixado. A pergunta do primeiro passo está respondida; falta ele
  confirmar que é esse o material.
- **Escolhas de arquitetura previstas:**
  - **O documento é conteúdo de terceiro:** trecho citado vai no bloco de não confiável, e uma
    instrução dentro de um PDF não vira fato nem receita (a mesma regra da 13).
  - **Cortes com o arquivo e a posição gravados,** para a resposta citar arquivo e trecho.
  - **Um fato que só um documento diz vira, no máximo, sugestão** que o Viking pergunta (D48). Veio
    da abertura da 13 (2026-10-08): lá não há documento ainda, e aqui nasce o primeiro produtor.
  - **O limiar da avaliação é do dono,** medido antes de combinado.
- **Libs/repos a reaproveitar:** medir na abertura um leitor de PDF só com wheel (a árvore e o Mac
  Intel, se ler lá). Nenhum candidato aprovado ainda.

## Sessão 14b — manutenção da mini-auditoria (criada, feita e testada no Mac em 2026-11-21)

- **Por quê:** a mini-auditoria de 2026-11-21 (`docs/auditorias/mini-auditoria-2026-11-21.md`)
  achou, depois de 43 dias sem push: 20 vulnerabilidades em 8 pacotes da imagem (a `certifi`
  crítica, no TLS de saída), 2 testes vermelhos por data fixa, nenhuma auditoria agendada, nenhum
  alerta se o envio de lembretes ou o backup parar, o fuso da nuvem ainda em Seattle (o dono já
  mora em SP) e `roles/editor` na conta padrão do Compute.
- **Entrega:** o lock atualizado (D45) e no ar; o teste com o relógio real; a prova do valor do
  fuso no `deploy`; os passos `alertas` (canal de e-mail + 2 políticas de ausência) e `editor` no
  `scripts/nuvem.py`; o CI semanal; o repo público (D58 revista, item 3, decisão do dono).
- **O plano por checkpoints:** `PROGRESSO.md`.

## Sessão H1 — a voz do estúdio: ESP32 → servidor de casa → motor (criada em 2026-11-21; aberta no mesmo dia; fechada no Mac em 2026-11-22, com as 5 verificações do E2E)

- **Reabre a trilha de hardware (D2) por decisão do dono (2026-11-21):** "faz a manutenção
  primeiro, depois o ESP32". Vem antes da 15. Decisões da abertura: D70.
- **Mudou na abertura (respostas do dono, 2026-11-21):** o aparelho **não é de pulso**, fica fixo
  no estúdio ("quero todas as funções do Viking lá + controle de HA"); responde **por voz, no
  alto-falante do laptop de casa** até o amplificador chegar; botão externo já, palavra de ativação
  depois ("é o perfeito para mim"); a voz alcança **tudo**, "sem senha também", com um jeito de
  desligar; o HA é **Container (Docker)**, sem add-ons.
- **Entrega:** segurar o botão, falar, ouvir a resposta no laptop. "Liga a luz do estúdio" é do HA
  (local, sem nuvem); o resto vai ao Viking; um e-mail para outra pessoa pede **dois toques no
  botão**; o interruptor "Viking voz" do HA desligado corta tudo antes da nuvem.
- **O desenho (D70):**
  - firmware próprio (Arduino-ESP32 3.x, como o teste do mic) em `/root/esp32/projects/viking-voz`:
    grava enquanto o botão está apertado e manda o WAV à ponte por HTTPS na rede de casa, com o
    certificado da ponte fixado e um token do aparelho (`src/segredos.h`, fora do git);
  - a ponte `viking casa` (`src/lifeos/casa/`) no laptop: confere o interruptor do HA, transcreve
    pelo motor, tenta o HA local (`/api/conversation/process`, agente `conversation.home_assistant`)
    e só no `no_intent_match` chama o turno do Viking; toca a resposta com `aplay`;
  - o motor ganha `/voz/ouvir`, `/voz/responder`, `/voz/falar` e `/voz/saude`, só para a conta
    `viking-casa@` (e ela só nessas); o canal "voz" tira a busca na web (os termos do Grounding
    mandam *mostrar* as sugestões) e liga o `interativo` pelo canal, porque o botão é o canal
    físico de aprovação;
  - a `viking-casa@` só invoca; a chave é um par gerado **no laptop**, e só o certificado público
    sobe ao Google (`keys upload`); `scripts/nuvem.py casa-cortar` a desliga em segundos.
- **O plano por checkpoints:** `PROGRESSO.md`.
- **O que já existe, medido em 2026-11-21 (antes da abertura):**
  - **Um workspace de firmware no próprio VPS, `/root/esp32`** (git próprio, branch `main`; o
    `CLAUDE.md` e o `README.md` de lá são as regras). A VPS compila e **grava a XIAO que está
    plugada no Mac do dono** por um túnel SSH reverso que o Mac abre (porta 443) até um servidor
    RFC2217 (`127.0.0.1:4000` no VPS). Só pelo `bin/esp` (`esp build`, `esp flash`, `esp log`,
    `esp reset-log`, `esp check`; nunca `pio`/`esptool` direto); **um cliente por vez na placa**;
    túnel fora do ar = pedir ao dono `cd ~/esp32-mac && ./service.sh status` no Mac. A rede do Mac
    é corporativa (inspeção TLS, Tailscale bloqueado): não propor contornar.
  - **Skills de lá** (`/root/esp32/.claude/skills/`, não carregadas no LifeOs, mas legíveis):
    `esp32-development` (o contrato: placa exata, datasheet antes do pino, uma camada por vez,
    "pronto" só no limite físico, segredo de Wi-Fi nunca no git), `electronics`,
    `embedded-systems`, `tinyml-keyword-spotting`, `edge-model-deployment`,
    `ml-experiment-discipline`.
  - **O projeto `projects/viking-hardware-teste`** (Arduino-ESP32 3.x pelo pioarduino, `ESP_I2S.h`):
    o INMP441 já ligado e lido a 16 kHz (VDD→3V3, GND, L/R→GND, SCK→D8/GPIO7, WS→D9/GPIO8,
    SD→D10/GPIO9), um LED externo em D6/GPIO43, o da placa em GPIO21 (ativo em baixo), e a
    detecção de palma dupla. O MAX98357A ainda não aparece ali (a conferir: ligado? que pinos?).
  - **A ponte de casa** (dito pelo dono em 2026-11-21): um laptop antigo com Debian, Home Assistant
    e um túnel ("opentunnel") instalados, sempre ligado. A conferir na abertura: o VPS alcança esse
    laptop? Por qual caminho? Ele roda Python 3.12? Qual é o túnel exatamente? O ESP32 e o laptop
    ficam na mesma rede Wi-Fi?


## Sessão H1b — o som no aparelho e a fala mais rápida (criada em 2026-11-21, na abertura da H1)

- **Quando:** o MAX98357A chegar (o dono vai comprar: um só basta para voz, fonte USB de 5 V e 2 A).
- **Entrega:** a resposta sai do próprio aparelho (I2S para o MAX98357A; os dois alto-falantes do
  Acer em série se forem de 4 Ω cada, conferido na etiqueta ou no multímetro antes de ligar).
- **Junto:** "pensar enquanto fala" (o turno do Gemini em streaming, falando frase a frase enquanto
  gera), se a latência medida na H1 incomodar.

## Sessão H1h — o hardening da voz (criada em 2026-11-22, no E2E da H1, a pedido do dono)

- **Por quê (medido no E2E de 2026-11-22):** um e-mail para outra conta do dono saiu **duas vezes**
  para um domínio errado ("team" no lugar de "teen"): na 1ª o teto de 15 s cortou a soletração
  (consertado na H1: 30 s com aviso no LED); na 2ª, dentro do teto, a transcrição ou o modelo
  trocou o domínio, e o dono aprovou sem entender a leitura falada. A proteção dos dois toques só
  vale com uma leitura que se entende.
- **O que entra (a decidir com o dono, nesta ordem):**
  1. **Soletrar todo endereço falado** (na ponte, `casa/ponte.texto_para_falar`: "breno, arroba, tê,
     é, é, ene…"), com teste; só no laptop, sem deploy. Recusado na H1 como item do motor; o dono
     pediu agora para o hardening;
  2. **Achar o destinatário pelo nome**, só entre os endereços para os quais o dono **já mandou**
     e-mail (os Enviados: o dono os escolheu); nunca pelo remetente de e-mails recebidos (um estranho
     manda de um endereço parecido e vira o "contato"). Hoje a busca mostra só o remetente; o
     destinatário de um enviado é código novo;
  3. pela voz, um e-mail para um endereço **que nunca recebeu e-mail do dono** é recusado (ou só
     pelo chat), enquanto o 2 não existir;
  4. **por que o HA reconheceu "que horas são" uma vez e não a outra** (sem guardar a transcrição:
     registrar só se o HA reconheceu e qual intenção);
  5. a **velocidade** (5,5 s do soltar ao `aplay`): medir cada etapa na ponte e o 1º som, juntar as
     idas ao motor, comparar `flash-lite` e `transcribe` com a voz do dono, o preço do motor
     sempre acordado;
  6. a **saturação** da fala de perto (189 amostras numa fala alta, com o ganho 4): ver se atrapalha
     a transcrição antes de mexer no ganho (o ganho muda o treino da wake word: avisar o agente do
     Colab antes).

## Sessão H2 — a palavra de ativação (criada em 2026-11-21, na abertura da H1; aberta no Mac em 2026-11-22)

- **Entrega:** "Hey Viking" acorda o aparelho sem o botão (o botão continua, e os dois toques
  continuam sendo a aprovação).
- **Como:** pelas skills `tinyml-keyword-spotting`, `edge-model-deployment` e
  `ml-experiment-discipline` do `/root/esp32` (dataset com o INMP441 final, split por gravação,
  falsas ativações por hora como a métrica). Comparar com o microWakeWord do ESPHome antes de
  treinar do zero.
- **Decidido pelo dono (2026-11-22, na H1):** a frase "Hey Viking", dita "VI-king" (à
  portuguesa); só o dono ativa; **no máximo 1 ativação falsa por dia** (desde 2026-11-23, a **meta de
  afinação**: o v1 nasce com ~8 por dia, D73); latência até ~1 s; a
  coleta só **depois de fechar a H1**. Ativar só começa a gravar, nunca aprova (D26/D70).
  **"Só o dono ativa" não é requisito** (decidido em 2026-11-22, depois de o agente do Colab
  explicar que o microWakeWord não reconhece quem fala: qualquer voz acorda, e isso só grava).
- **O treino** (microWakeWord, streaming int8) roda no Colab, por outro agente (o Claude in Chrome
  do dono), com o notebook no Drive dele. O que ele pediu deste lado, respondido em 2026-11-22:
  - um **modo de coleta** no firmware (WAV 16 kHz/mono/16 bits pelo mesmo caminho do mic, pela USB
    até o Mac, um contador por bloco para provar que nada caiu; de perto pelo botão, de longe por
    gravação contínua cortada pela energia; os arquivos em `~/viking-wakeword/`, fora do repo, e o
    dono sobe para o Drive). Os dados de voz nunca vêm ao repo;
  - a **paridade do frontend** (micro_frontend: 30 ms/10 ms, 40 canais): ele manda um WAV de
    referência e as features dele, e a placa roda o mesmo WAV, injetado, e devolve as dela;
  - o **TFLM no arduino-esp32 4.0.0** (as ops de variável de recurso: VarHandle, ReadVariable,
    AssignVariable, CallOnce) **não conferido**: é o primeiro passo;
  - o orçamento (limites meus, a medir com a Wi-Fi e o TLS ligados): modelo + frontend ≤ 300 KB
    de flash; arena ≤ 40 KB (teto 64 KB) na SRAM interna; ≤ 10 ms por passo de 30 ms no core 1;
  - a decisão: média de 5 probabilidades > limiar, 2 s de espera, o limiar no NVS, suspensa
    enquanto o aparelho fala e durante um turno.
- **O que o agente do Colab mandou de volta (2026-11-22; dito por ele, não conferido aqui):**
  - o frontend do treino é o `pymicro-features` 2.0.2, com os parâmetros do
    `preprocessor_settings.h` do ESPHome; o **pacote de paridade** (`parity.zip`: o WAV de
    referência, o CSV das features dele e um README) está com o dono. O retorno que ele espera é o
    CSV das features **do chip** para esse WAV;
  - as ops do modelo streaming (a lista do resolver do `micro_wake_word` do ESPHome), a validar
    no TFLM primeiro: CallOnce, VarHandle, ReadVariable, AssignVariable, Reshape, StridedSlice,
    Concatenation, Conv2D, DepthwiseConv2D, Mul, Add, Mean, FullyConnected, Logistic, Quantize,
    AveragePool2D, MaxPool2D, Pad, Pack, SplitV; com `MicroResourceVariables`;
  - a entrada int8 do modelo: `((raw*256+333)/666)-128` (a escala e o zero_point reais virão no
    README do modelo; conferir lá, não aqui);
  - a coleta aceita como proposta (perto pelo botão; 1 m e 1,5 m contínuo, cortado pela energia;
    200 ms das pontas fora; os takes saturados marcados): 150+ positivos, 16+ h de negativos com 8+
    h só para teste; a voz do aparelho (o TTS original e o tocado no Mac) quando o dono autorizar.
- **O contrato da 2ª mensagem (2026-11-22, a do notebook v1.3; dito por ele):** a entrada do modelo
  `[1, 3, 40]` int8, escala 0,101961 e zp -128 (o valor do frontend × 0,0390625, **não** a fórmula
  do ESPHome); a saída uint8, escala 1/256, zp 0; 13 ops (ASSIGN_VARIABLE, CALL_ONCE,
  CONCATENATION, CONV_2D, DEPTHWISE_CONV_2D, FULLY_CONNECTED, LOGISTIC, QUANTIZE, READ_VARIABLE,
  RESHAPE, SPLIT_V, STRIDED_SLICE, VAR_HANDLE); a arena até ~10,9 KB (o teto dele, sem reuso); o
  modelo de fumaça (60,8 KB) não vale como qualidade. **Divergências respondidas:** o CSV int8 do
  pacote usa a fórmula do ESPHome (pedi um novo, com a regra de arredondamento); o firmware
  **trunca** e só então multiplica pelo ganho (as amostras são múltiplas de 4), o que a augmentation
  dele tem de imitar; distância até 4 m e outras vozes são extras que o dono decide.
- **A primeira etapa (2026-11-22, no Mac):**
  - o ganho 2 congelado; o modo de coleta (na época, `env:xiao_s3_coleta`; desde 2026-11-23, o
    firmware único) e o `coleta.py`;
  - a USB medida (0 lacunas em 3.697 quadros);
  - **o piloto:** 1 min de sala e 10 takes de 0,5 a 1,5 m, todos contínuos, no
    `~/viking-wakeword/piloto_2026-11-22.zip` para o Colab;
  - o firmware de uso de volta com o ganho 2, conferido no ar.

  **Falta:**
  - a coleta grande, em 4 sessões (H2c1–H2c4, logo abaixo; D71);
  - o TFLM e o micro_frontend no arduino-esp32 4.0.0, com o CSV de paridade do chip contra o
    `parity_v2`;
  - a voz do aparelho, com o ok do gasto.
- **A resposta do agente do Colab ao piloto (parte 5, notebook v1.6, 2026-11-22; medido por ele):**
  - **pode seguir para a coleta grande.** O ganho 2 se confirmou na grade (todas as amostras
    pares), com o pico de 11.342 e 3× de folga, e a relação sinal-ruído na faixa de 22,5 a
    32,5 dB;
  - **62% da energia da sala fica abaixo de 125 Hz** (o ronco, perto do corte de ~12,7 Hz do
    nosso passa-alta), que o frontend não vê. O passa-alta fica como está. **Reabre** se as
    saturadas da coleta grande se concentrarem em graves (porta, caminhão, música). Os níveis
    se trocam sempre **na faixa** (125–7500 Hz), porque no tempo o ruído sai ~1,6× maior;
  - o ronco revelou um defeito no cortador de silêncio dele, já corrigido. As faixas dele com o
    ganho 2, na faixa: SPEECH_RMS 350–6000 e MIC_NOISE_RMS 40–120;
  - o FALE é silencioso: o take 10 foi barulho solto. Ele pediu que o resumo aponte os takes
    com barulho antes da fala. Feito: o `pre_fala` mede, na faixa, a janela de 0,45 a 0,70 s
    sobre o fundo do take, com o limite de 1,4. No piloto deu 1,01–1,08 em 9 takes e 1,67 no
    10, como ele mediu;
  - **as sessões:** as 16 h de negativos em 3–4 sessões (dias, horários e condições
    diferentes) e os 150 takes em vários dias, uma subpasta datada por sessão.
- **A resposta do agente do Colab à coleta 1 (notebook v1.8, 2026-11-23; medido por ele, salvo onde
  dito):**
  - **a sessão 1 está aprovada**, com 3 takes para o dono ouvir: 004, 007 e 026. Se saírem, 2
    reposições a 50 cm e 1 a 1,5 m;
  - **a sala mais quieta** perdeu chiado agudo (−11 dB em 4–7,5 kHz, −0,6 dB em 250–500 Hz): ele lê
    como ventoinha; o dono disse que a ventoinha do Mac estava ligada no piloto (não medido). MIC_NOISE_RMS 8–60, e a calibração dele virou por sessão. Anotar no
    LEIA-ME se o ar-condicionado estava ligado;
  - **a régua do barulho antes da fala** era sobre o fundo; a nova é sobre a fala do take (25%).
    **Feito no `coleta.py` em 2026-11-23**; conferido por nós nos dados: 0 marcados em 38, 15 e 10
    (maior 12,8%, o take 010 do piloto). O limite novo também não marca mais esse take;
  - o cortador dele (do primeiro ao último som) dava 2,55 s de mediana; agora corta no segmento
    dominante: 0,64–1,53 s;
  - **as parecidas:** fora do treino, sem apagar, as da coleta 1 "Hey King" (take_001) e "Vai, King"
    (take_010): a lista está em `~/viking-wakeword/fora_do_treino.md`. Nas próximas, palavras com "Vi"
    e 2 a 3 repetições de cada frase;
  - **decisões do dono (confirmadas por ele em 2026-11-23, D72):** "Rei Viking" e "Ei, Viking" ativam
    (gravadas, vão para `real_positive`); "Hey King" e "Vai, King" tanto faz; o aparelho em uso
    registra as quase-ativações (ver "Depois do modelo na placa");
  - **os suspeitos, ouvidos pelo dono (a 2ª mensagem, notebook v2.1):** 004, 007 e 026 são um "Hey
    Viking" só, em cadência lenta (1,53–1,56 s); o 015 é um "Hey Viking" e uma **tosse** 2× mais
    alta, que o cortador dele guardava como positivo. Ele passou a só aceitar trechos vozeados;
  - **nosso, a partir disso:** ele disse que os 3,0 s depois do FALE resolvem o fim do 007, mas o 007
    foi gravado com eles. Medido: 007 e 008 com menos de 0,3 s de sala no fim, e o dono começou até
    2,05 s depois do FALE. O take passou a ter **4,0 s** depois do FALE, e o `anotar` nasceu;
  - **divergências nossas:** o `parte_007` não está no zip que o dono recebeu (0 entradas), e o LEIA-ME
    dele o cita; ele leu outra cópia. E 4 h sem nenhuma falsa dão um limite de 12 por dia de 16 h (3/T),
    não 20.
- **A resposta do agente do Colab à coleta 2 (notebook v2.3, 2026-11-23; medido por ele, salvo onde dito):**
  - **27 dos 38 takes entram**, as 22 parecidas e a hora inteiras; nada se repõe. Marcados, sem apagar:
    na C2, 012, 014, 016, 017, 018, 021, 025, 026, 027, 028 e 035; na C1, 007, 010 e 024 (lista em
    `~/viking-wakeword/fora_do_treino.md`);
  - o corte dele por energia pegava a música (no 030, 0,00–1,45 s); agora decide pela novidade
    espectral (o quanto o quadro destoa do espectro mediano do take);
  - positivo com música é quase o que a augmentation dele já faz; o que a gravação dá a mais é o
    efeito Lombard (a fala muda com o barulho). Não gravar outra sessão de música;
  - a régua de 25% vale **só sem fundo** (combinado). **Feito:** `takes --fundo TEXTO` a desliga e grava
    o que tocava no `.seq.json`;
  - o grupo do teste é pela **data** do nome da pasta: sessão sem data pode cair no teste por engano;
  - **nosso, a partir disso:** as notas do 014 e do 030, que ele usou como "gabarito de ouvido", saíram
    do desenho de energia, **não de ouvido**. A do 015 também (o dono só disse que tossiu). O teste dele
    contra elas é, em parte, circular; o gabarito de verdade é alguém ouvir e anotar onde está a frase;
  - **depois (a v2.5, só o item 8 da mensagem chegou aqui):** o dono ouviu o 014 e há um comando, que ele
    demorou a dizer e entra junto com a música; o 014 segue fora. O teto da janela (FALE + 2,60 s) que o
    Colab ia usar caiu, e ficou só o limite inferior. Ele pediu o `fale_s` no `.seq.json`. **Feito:** o
    segundo do arquivo em que o FALE apareceu. O áudio chega um pouco depois do som, então o FALE de
    verdade está ali ou logo depois (não antes). Nos takes já gravados é 0,5 em todos (o `antes_s`).
- **O pacote de paridade** está em `~/viking-wakeword/parity/` no Mac (fora do repo; o WAV é
  sintético, o SHA-256 confere com o README); o `.gitignore` recusa `*.wav`, `*.zip` e
  `viking-wakeword/` desde que um `parity.zip` caiu solto na raiz do repo.

## O novo roteiro da H2 (replanejado em 2026-11-23, com o ok do dono; D73)

**Por quê:** ninguém provou ainda que o motor do modelo (TFLM) o carrega no nosso firmware, e o dono quer
**um produto para testar logo** e depois cortar os falsos. A ordem passou a ser: a placa primeiro.

| # | Sessão | Entrega verificável | Precisa de |
|---|---|---|---|
| 1 | **H2m1 — o modelo na placa** ✅ 2026-11-27 | as 3 respostas ao Colab (carrega?, arena, paridade) e o firmware de uso de volta | o ok para gravar a placa 2 vezes |
| 2 | **H2c3 — a coleta curta, e a noite** (a de 2026-11-24 não aconteceu; data nova do dono) | tudo `lacunas: []`; dois zips; a voz de volta de manhã | o "vai" por parte |
| 3 | **H2m2 — a escuta contínua** | o firmware de uso ouve sempre e diz no serial e no LED quando acordou; o botão segue igual | H2m1 "sim" |
| 4 | **H2m3 — a palavra abre a conversa** | "Hey Viking" → som → fala → resposta, sem botão | H2m2 |
| 5 | **H2v1 — o v1 de verdade, e um dia de uso** | o modelo do Colab na placa, o limiar ajustado, as falsas por **hora ouvindo** | o v1 do Colab |
| 6 | **H2r — o registro das quase-ativações** | os clipes de 3 s, o log, "apaga tudo"; o v2 do Colab sai daqui | H2v1 |

- **Se a H2m1 der "não"**, a ordem para: o Colab muda a arquitetura, e a H2c3 espera.
- A H2c3 não depende da H2m1 para ser gravada: se a H2m1 não couber antes da noite de 2026-11-24, a coleta
  vai do mesmo jeito.
- Em paralelo, sem ordem: H1h, H1b (o MAX98357A), H3 e 15.

**As respostas do dono (2026-11-23):**
- o v1 com ~8 ativações falsas por dia (0,5 por hora × 16 h): aceito; "depois a gente melhora";
- na ativação, **um som** por enquanto (do laptop: a placa não tem alto-falante até a H1b), um **LED**
  externo que ele liga depois (o firmware já tem o D6, GPIO43), e uma tela bem para frente;
- a coleta 3 curta, **só para o teste**, com **20 min** de estúdio; a noite gravando sozinha, junto dela;
- a memória pela palavra **aprende igual ao botão** (o risco e o gatilho estão na D73);
- o modelo treinado pode ir ao repo, "se quiser, barra por enquanto": **barrado** no `.gitignore` até a
  Sessão final (o `viking_v1/` na raiz é dele, e fica só no Mac).

**Medido (2026-11-23, só leitura):** o `viking_v1/hey_viking.tflite` tem 62.304 bytes, sha256
`c96061bfded78ccd610e8ee246b4bb4f57f9ee9b1f318fd93598d564146e8672`, igual ao do Drive; as 13 operações que o
Colab listou; 2 subgrafos (o principal com 55 operadores e 6 VAR_HANDLE; o que zera o estado com 6
VAR_HANDLE e 6 ASSIGN): **6 variáveis**. O `hey_viking.json`: limiar 0,97, janela 5, arena estimada 11.161.
O arduino-esp32 4.0.0 (IDF 6.1.1) não traz o TFLM. O `esp-tflite-micro` (lido no commit `3d0b461`, do main)
tem as 4 operações de variável e o `micro_resource_variable.cc`, mas não o micro_frontend; a tag v1.4.3 é o
`df87223` (por conferir). O README da Espressif lista o IDF até o 6.0: no 6.1.1 está **por provar**. Nada
foi compilado. **Respondido na H2m1 (2026-11-27):** a v1.4.3 é o `df87223`, e compila e roda no IDF 6.1.1. A compilação do teste de paridade no Mac foi negada pelo modo automático: não refazer.

### H2m1 — o modelo na placa — ✅ fechada em 2026-11-27

**O resultado, medido na XIAO (2026-11-27 ~21:55Z):** `carregou=sim invoke=ok`, as 13 operações que o
arquivo pede, nenhuma faltando; arena usada **20.988 bytes** (a menor que serve, 20.992; o Colab estimou
11.161); o frontend deu os **197x40 iguais** ao Python (o CSV da placa é igual byte a byte ao da
referência); `int8: 0 de 7880`; as três rodadas do modelo (novo, depois do `Reset()`, novo de novo) iguais;
o frontend em 607 µs por quadro (maior 711) e o `Invoke` em **13,8 ms** (maior 14,8), a 240 MHz, com os
kernels de referência. O firmware de uso voltou (PRONTO, a ponte ok) e uma fala do dono respondeu, ouvida
por ele. O que ficou: `buscar_libs.sh`, `gerar_modelo.py` (19 testes, 8 mutações mortas), o env
`xiao_s3_modelo` e `src/teste_modelo/main.cpp`; a saída para o Colab, em `~/viking-wakeword/h2m1/`.
**O Colab conferiu (2026-11-27):** as 65 saídas da placa são iguais às do Python, uma a uma, com os kernels
de referência do lado dele (com o XNNPACK, diz ele, 63 de 65, por 1 LSB; não medido aqui). A cadeia WAV →
frontend → int8 → modelo → q está igual bit a bit. Ele retirou o "limite superior" da arena: era estimativa.

O plano, como foi aprovado:

**Não faz:** escuta ao vivo, ativação, Wi-Fi, ponte (H2m2 e H2m3). Nada do `src/main.cpp` muda.

| C | Faz | ✅ Checkpoint | 🐞 Previsto → depurar |
|---|---|---|---|
| C0 | o plano no `PROGRESSO.md` | commit | — |
| C1 | `firmware/viking-voz/buscar_libs.sh`: baixa as duas fontes **por commit fixo** (o TFLM v1.4.3 `df87223` e o frontend do `pymicro-features` v2.0.2 `96bd69c`), confere o commit e monta `lib/tflm` e `lib/microfrontend` (fora do git), só com os fontes usados, sem ESP-NN (kernels de referência) | o `git rev-parse` dos dois é o fixado; rodar 2 vezes dá o mesmo resultado; o `df87223` tem as 4 operações | o kissfft repetido nas duas → o TFLM entra sem `signal/` |
| C2 | `gerar_modelo.py`: o `.tflite` vira `src/teste_modelo/modelo.h` (`alignas(16)`, o sha256 no arquivo), e o WAV e os CSV de paridade viram cabeçalhos; tudo fora do git; testes e mutações do gerador | `pytest` verde; a mutação "o sha não é conferido" morta | — |
| C3 | o env `[env:xiao_s3_modelo]` (o padrão segue `xiao_s3`), com o `build_src_filter` só em `teste_modelo/`, sem `segredos.h` | `pio run -e xiao_s3_modelo` SUCCESS; o `pio run` (uso) segue SUCCESS | o TFLM não compila no IDF 6.1.1 → a mensagem exata; a tag anterior; só então o Colab |
| C4 | o programa de teste, pelo serial: (a) o resolver com as 13 ops, `MicroResourceVariables` (6), `AllocateTensors`, `Invoke`; (b) o `arena_used_bytes()` e o mínimo que ainda aloca; (c) os 40 canais de 197 quadros, injetados em pedaços de 160, com o frontend zerado; (d) o int8 pela fórmula inteira (`(raw*1275-425984)/3328`, com saturação); (e) o modelo sobre os 197 quadros em passos de 3, **duas vezes com o estado zerado no meio**; (f) o tempo do frontend por quadro e do `Invoke` | compila | — |
| C5 | **com o ok do dono:** gravar o teste e ler o serial; `conferir_paridade.py` compara no Mac (a saída fica fora do repo) | `carregou=sim invoke=ok`; a arena impressa; `frontend: 197x40, 0 diferentes`; `int8: 0 de 7880`; `estado zerado: iguais` | diferença de ±1 em poucos canais → a versão do frontend; maior → config, pedaços ou estado |
| C6 | **com o ok:** gravar o firmware de uso de volta | PRONTO, e uma fala certa do dono | — |
| C7 | a mensagem ao Colab (sim/não e o erro, a arena, o CSV, os tempos e a sequência de saídas `q`, para ele comparar com o Python), o diário, a barra, commit, push | CI `success` | — |

**Se o (a) falhar:** para em C5, grava o uso de volta (C6), e a mensagem leva o erro literal. **A voz do
estúdio fica desligada** entre C5 e C6.

### H2m2 — a escuta contínua (o modelo de brinquedo basta)

**Fechada em 2026-12-03, no Mac.** O de brinquedo não bastou para os 10 "Hey Viking": ele era o teste de fumaça
do Colab (0% em Python), e o C6 foi feito com o v1 de verdade. Os números estão no `PROGRESSO.md` e no diário.

**O plano (2026-11-27, aberto logo depois da H2m1; as respostas do dono no mesmo dia):** quando ouvir a
palavra, o **LED acende 1 s** (o da placa e o do D6), e o serial diz a probabilidade; nada vai ao laptop
ainda. O teste é **ao vivo**: 10 "Hey Viking" a ~1 m, e 30 min do estúdio normal sem a palavra. Se o ESP-NN não
compilar ou der mais de 3 de diferença nas 65 saídas, **segue com os kernels de referência**. A versão do
pacote de compilação fica **fixa** (a 61.04.00, a instalada). Não faz: abrir a conversa (H2m3), o som, o log
no laptop.

| C | Faz | ✅ Checkpoint | 🐞 Previsto → depurar |
|---|---|---|---|
| C0 | o plano no `PROGRESSO.md`; o `platform` do `platformio.ini` fixo na 61.04.00 | o uso compila com o mesmo RAM e flash, e só os bytes da hora da compilação mudam | a 61.04.00 baixa outro Arduino → voltar o "stable" e perguntar |
| C1 | `buscar_libs.sh` com o `esp-nn` v1.5.0 (`ace42ac`) e duas variantes do TFLM: `tflm` (referência, a de hoje) e `tflm_nn` (os kernels `esp_nn/` e o `esp-nn` do S3) | os commits conferidos, 2 rodadas iguais; a impressão de `tflm` igual à de hoje | o multicore do esp-nn pede o FreeRTOS → fica de fora |
| C2 | o env `xiao_s3_modelo_nn` (o mesmo teste da H2m1, com o ESP-NN) | compila | as definições do alvo não chegam ao `esp_nn.h` → os flags do env |
| C3 | `src/escuta.h/.cpp`: o I2S por blocos de 512 pelo mesmo `converter()`, o frontend em pedaços de 160, o modelo a cada 3 quadros, a média de 5 > limiar, 2 s de espera depois de acordar e 1 s de aquecimento depois de cada recomeço; o limiar no NVS (`VKC1 LIMIAR 0.90`); o LED de 1 s; uma linha de status por minuto (µs por passo, o maior, blocos perdidos, heap). O botão interrompe a escuta e grava como hoje; a coleta pela USB a desliga. Tudo atrás de `__has_include("modelo.h")`, com o `gerar_modelo.py gerar --so-modelo` escrevendo o `src/modelo.h` | sem o `modelo.h`, o uso sai igual ao de hoje (o critério dos 69 bytes); com ele, compila | o LDF segue `#include` dentro de `#if` → `lib_ldf_mode = chain+` |
| C4 | os testes: o gerador (`--so-modelo`), a régua dos envs, e o limiar fora de [0,50; 0,999] recusado | `pytest` verde; mutações mortas | — |
| C5 | **com o ok do dono:** gravar o `xiao_s3_modelo_nn` | a **maior diferença** entre as 65 saídas e as da H2m1 (até 2 esperado; acima de 3, avisar o Colab) e o `Invoke` | diferença > 3 → os de referência (a resposta do dono) |
| C6 | **com o ok:** gravar o uso com a escuta (os kernels que o C5 escolher) | o PRONTO; uma fala pelo botão certa; os 10 "Hey Viking" contados; 30 min sem a palavra, com as falsas contadas; com a Wi-Fi ligada: µs por passo (médio e maior), blocos perdidos, heap | blocos perdidos → o I2S com mais DMA, ou a escuta numa tarefa própria |
| C7 | o fechamento: a revisão em duas passadas, diário, barra, sessoes, PROGRESSO, a mensagem ao Colab, commit, push, CI | CI `success` | — |

**A voz do estúdio fica desligada entre o C5 e o C6.** O modelo vai dentro do firmware de uso (o binário fica
na placa e no `.pio/`, fora do git).

- O `loop()` deixa de só esperar o botão: lê o I2S por blocos de 512, pelo mesmo `converter()` (o passa-alta
  contínuo, como no treino), guarda num anel da PSRAM, alimenta o frontend (160 amostras) e o modelo (a cada
  3 quadros). A decisão é a média de 5 > limiar, com 2 s de espera. Um módulo à parte (`src/escuta.h`,
  `.cpp`), com o `modelo.h` por `__has_include`: sem ele, o firmware é o de hoje.
- O botão não perde nada: um aperto interrompe a escuta e grava como hoje. A coleta pela USB (`emColeta`)
  desliga a escuta.
- O limiar fica no NVS, com o valor inicial do `hey_viking.json`; muda pela serial (`VKC1 LIMIAR 0.90`).
- **Medir, com a Wi-Fi e o TLS ligados:** os µs por passo de 30 ms (o limite anotado na H2 é 10 ms), a
  arena, o heap livre, se a escuta perde blocos, e quantas vezes o modelo acorda numa gravação das coletas.
- **O ponto de partida (H2m1, 2026-11-27, sem Wi-Fi):** o `Invoke` leva 13,8 ms, acima dos 10 ms anotados
  (cabe nos 30 ms, mas sobra pouco com o TLS), com os kernels de referência; o ESP-NN da Espressif troca 14
  deles, entre eles o CONV_2D, o DEPTHWISE_CONV_2D e o FULLY_CONNECTED, e é a primeira coisa a medir. A
  arena é de ~21 KB, não 11 KB. O que medir com ele: o tempo, e a paridade das saídas contra as de
  referência (as 65 de `~/viking-wakeword/h2m1/placa_saidas_q.txt`). Reportar a **maior diferença** entre as
  65, não só se bate: até 1 ou 2 é o esperado da aritmética otimizada (o Colab, 2026-11-27); acima de 3,
  avisar o Colab, porque não é arredondamento.

### H2m3 — a palavra abre a conversa

- A placa acorda → `POST /acordou` na ponte (`casa/servidor.py`, o token primeiro, como as outras rotas) →
  a ponte confere o **interruptor do HA** (`Ponte._com_a_vez`) → toca um **som curto** pelo `Tocador`
  (`casa/som.py`, um PCM gerado em código) → responde `ouvindo`, ou `desligado` (2 piscadas longas, nada
  gravado). Sem chamada à nuvem. Depois, o mesmo `/falar`.
- O fim da fala sem botão: o silêncio depois da fala, ninguém falou, ou o teto. Os três tempos saem das
  gravações das coletas (não inventados), e o dono ajusta ouvindo. A música é o caso difícil: o silêncio
  pode não chegar, e quem segura é o teto.
- A resposta não acorda o aparelho: a placa já fica em "pensando" até o `/estado` sair dele (o turno
  termina depois do `aplay`), e não escuta nesse tempo, mais 2 s.
- O botão e os dois toques continuam: **a palavra nunca aprova** (D26, D70).
- **As horas ouvindo e as ativações** (hora, probabilidade, desfecho) num log da ponte (no PC, depois da W2; era o laptop)
  (`~/.config/viking-casa/`, 600), sem áudio nem transcrição: é o denominador, e entra antes do v1.
- Medir o tempo da palavra ao som (uma conexão TLS nova por pedido).

### H2v1 — o v1 de verdade, e um dia de uso — ✅ fechada em 2026-12-04 (o dono aceitou o número)

**Feito em 2026-12-03 (no fechamento da H2m2):** o v1 (`e3b2b546…`, 62.304 bytes, limiar 0,95, janela 5) na
placa: carrega, a paridade de 2 s com 0 diferenças, a arena 20.988 (referência) e 26.540 (ESP-NN), as 195 saídas
iguais com e sem o ESP-NN (maior diferença 0), e o uso com ele, ao vivo: 20 de 21. Com o vetor v3 do Colab (um
"Hey Viking", as saídas de 0 a 255), as 65 saídas iguais às do Python, com e sem o ESP-NN, também na rampa. **Falta:** o dia de uso,
com as horas ligadas e as ativações sem ninguém chamar. **Medido em 2026-12-03**, no PC: a
leitura em `~/viking-wakeword/h2v1/uso_2026-12-03.txt` (fora do repo), até o dono dormir.

**O dia de uso (2026-12-03, das 14:42 às 22:29 de São Paulo; a leitura parada às 01:30Z do dia 4):**
- **468 linhas `escuta: status` = 7,8 horas ouvindo; 0 `escuta: acordou`; 0 exceções.** O corte é às 22:30, a
  hora em que o dono disse que ia dormir (contadas só as linhas com a hora < `22:30:00`).
- **0 em 7,8 h não é "zero falsas":** pela regra do três, o limite de cima de 95% é 3 ÷ 7,8 = **0,38 por
  hora**, ou ~6 num dia de 16 horas acordado. Abaixo do alvo interno do Colab (0,5 por hora); a meta de 1
  por dia pede ~48 horas sem nenhuma para ser afirmada.
- **A maior média numa janela de status: 0,178** (`maior_media=178`), longe do limiar de 0,950.
- **O que este número não diz:** o que soava no estúdio (música, fala, TV, silêncio) não foi anotado, e um
  dia quieto vale menos que um dia com conversa; nenhum "Hey Viking" foi dito de propósito (o acerto não
  foi medido aqui); é um dia só.
- **O dono aceitou o número em 2026-12-04 (~14:40Z): a H2v1 fechou.** A mensagem com os números vai ao Colab
  pelo dono. Um dia de uso a mais, com conversa e música anotadas, cabe depois da W2 (a placa já falando com
  o PC), e é o que a meta de 1 por dia pede.

- O `.tflite` do Colab (o alvo interno dele é 0,5 falsa por hora) pelo mesmo `gerar_modelo.py`; a H2m1 se
  repete nele (carrega, paridade); um dia de uso com o limiar de partida.
- A taxa é ativações falsas ÷ horas ouvindo, **nunca** com as horas da noite vazia. O acerto sai do teste do
  Colab na coleta 3, que ele não treinou.
- O "no máximo 1 ativação falsa por dia" da H2 é a **meta de afinação**, não um portão do v1.

### H2r — o registro das quase-ativações (aberta em 2026-12-13, com o dono; D72, D91, D93)

O pedido do Colab está em "Depois do modelo na placa", mais abaixo (D72). **Por quê agora:** com a palavra abrindo a
conversa (V3), um disparo falso vira resposta em voz alta, e nenhum limiar separa o falso do verdadeiro (D91). O v2
precisa dos negativos de verdade, e a taxa precisa das horas ouvindo somadas (hoje zeram a cada boot).

**Entrega:** cada vez que a média do modelo passa de 0,5, a placa manda um clipe de 3 s (2 s antes, 1 s depois) à
ponte, que o guarda em `~/viking-wakeword/quase/` (até 200 por dia) e escreve uma linha no `quase.jsonl` (a hora, o
pico, se ativou, o desfecho; nunca texto). As horas ouvindo somam entre boots e param, sem zerar, com o "Viking voz"
desligado. `viking casa --registro` resume (e `--pacote` monta o `.zip` para o Colab); `viking casa --apagar-registro`
apaga os clipes e o log, só pelo dono.

**Respostas do dono (2026-12-13):** no PC, em `~/viking-wakeword/quase/`; até ele apagar; 200 por dia; o mesmo
"Viking voz" (D93).

**Medido na abertura (2026-12-13 13:22Z):** 55 ativações desde 2026-12-12 18:47Z, todas com prob de 0,949 a 1,000; 46
viraram fala; o `ouvindo_s` maior foi 13.469 s (zera no boot). Não há como saber quantas foram falsas.

**Não faz:** treinar o v2 e rotular os clipes (o agente do Colab, com os metadados de cada clipe; o dono leva o
pacote ao Drive); mudar o limiar de ativação (D91, até o v2).

| C | Faz | ✅ Fecha quando |
|---|---|---|
| C0 | a D93, esta seção, a barra (5 de 11), o `PROGRESSO.md` | commit, push, CI pelo SHA |
| C1 | a ponte: `casa/registro.py`, as rotas `/quase` e `/ouvindo` (o token primeiro, sem tomar a vez), os comandos | testes e mutações "casa:" |
| C2 | o firmware, só compilar: `T_registro` (`VKC1 REGISTRO`), o anel de 3 s, o episódio, o clipe da ativação, a fila de 8 na PSRAM, a tarefa do registro com o `/ouvindo` a cada 60 s | `pio run -e xiao_s3 -j 4`; `test_firmware_voz.py` |
| C3 ✅ 2026-12-13 | gravar a placa e reiniciar a ponte; a bancada: silêncio, a palavra, as parecidas, o interruptor, a ponte parada 2 min | os 7 passos com a saída; o heap estável; `voltas_longas=0` — **feito com o dono:** heap ~195,6 K estável, `voltas_longas=0`; "Hey King" 0,823 guardado; "Ei, Vi…" ativou 2× (falsas, guardadas); desligado nada se escreve; a ponte fora, a fila espera e chega; `--registro`: 1 h 06 min, 10 clipes, 0 perdidos |
| C4 | revisão, mutações, portões, docs | CI pelo SHA |
| C5 ⏸ um dia | ~24 h de uso | o `--registro` com as horas, os cruzamentos e os clipes |

## Sessões H2c1–H2c4 — a coleta grande da wake word (planejadas em 2026-11-22; D71)

**O total planejado em 2026-11-22:** ~4 h do estúdio normal, 150 "Hey Viking" (38 + 38 + 37 + 37) e ~60
frases parecidas; **o de hoje:** 2 h e 20 min, 105 "Hey Viking" e 57 parecidas. Eram 4 sessões, **cada uma num dia e numa condição diferentes**, e cada uma em pastas
próprias:
- `real_positive/AAAA-MM-DD_cN_takes`;
- `real_negative/AAAA-MM-DD_cN_parecidas`;
- `real_negative/AAAA-MM-DD_cN_estudio`.

**Revisto em 2026-11-23 (D73):** a H2c4 foi cancelada, e a **H2c3 inteira é o teste**, fora do treino.
**O teste do treino é por sessão inteira** (o Colab,
2026-11-23, notebook v2.2): uma pasta por sessão e nunca dois dias na mesma, e o `coleta.py` recusa a
pasta de outro dia (o dia vira às 6 h). Um take duvidoso (o 007 da coleta 1) fica só no treino.

**O que vale nas 4:**
- **Antes de gravar, o roteiro na tela e o "vai" do dono.** Os takes rodam numa janela do
  Terminal que espera o Enter, e eu leio os resultados nos arquivos.
- **A ordem é sempre a mesma:** os takes (~5 min), depois as parecidas (~3 min), depois o estúdio
  normal (1 h). O estúdio normal roda sem a pessoa olhar para a tela, com `caffeinate -i` para o
  Mac não dormir. Um cliente por vez na porta.
- **Durante o estúdio normal, o dono não diz "Hey Viking"** (fala, trabalha e toca música à
  vontade). Se escapar, ele me diz a hora, e eu corto o trecho.
  **Na hora do estúdio normal, o dono não fica parado nem calado** (dito por ele em 2026-11-22): é
  um dia comum de estúdio, e é o que ensina o aparelho a não acordar sozinho. **Eu aviso cada
  troca:**
  - o roteiro e o "vai" antes dos takes;
  - "agora 1 h normal, não diga a palavra";
  - "acabou, a voz do estúdio voltou".
- **O ✅ de cada sessão:**
  - todo arquivo com `lacunas: []` e 0 checksums errados;
  - o `ganho` igual a 2 em todos;
  - as saturadas contadas, e se elas se concentrarem em graves, avisar o Colab (é o gatilho do
    passa-alta, D71);
  - a lista do `pre_fala` (o barulho antes da fala);
  - as horas da sessão;
  - o zip com o LEIA-ME e os SHA256SUMS, que o dono sobe para o Drive com a mensagem ao Colab.
- **A voz do estúdio fica desligada só enquanto a coleta roda** (o firmware único volta ao uso
  sozinho no fim).
- **A prova do "≤ 1 falsa por dia" não sai daqui.** Ela vem do uso com a placa ouvindo (D71, D73).

### H2c1 — o firmware único, as ferramentas e a coleta 1 (o estúdio quieto, de dia) — ✅ fechada em 2026-11-23

**O resultado (2026-11-23; o detalhe está no diário):** o firmware único na placa, com a volta ao uso
provada (pelo pedido e por 30 s sem sinal). 38 takes, 15 parecidas e 3.600 s de estúdio, todos com
`lacunas: []`, 0 checksums errados e ganho 2.
**Mudou do plano abaixo:** a placa escuta o pedido sempre que está parada (não só 1,5 s no boot), e o
estúdio sai em partes de 10 min. **Para as próximas:** puxar o ar durante o 3-2-1 (as parecidas
saíram com 2 marcas em 15, contra 18 em 38 dos takes, com o fundo parecido, 13 contra 16); os
roteiros de tela desta sessão estão em `~/viking-wakeword/_roteiros/` (copiar e trocar as dicas).


1. **O firmware único** (~30 min):
   - a placa liga no modo de uso de sempre. Nos primeiros ~1,5 s depois do boot, se chegar a linha
     `VKC1 COLETA` pela USB, ela entra no modo de coleta (o mesmo `coletar()`, o mesmo
     `converter()`);
   - no modo de coleta, a linha `VKC1 USO` reinicia a placa no modo de uso. O `coleta.py` manda o
     `COLETA` ao abrir a porta e o `USO` ao fechar, mesmo depois de um Ctrl-C;
   - os testes: a mesma linha nos dois lados, lida do `main.cpp`; e o boot de uso não espera mais
     que 1,5 s;
   - as mutações: o comando ignorado, e o `USO` que não reinicia;
   - os portões: os dois lados compilam sem aviso, e o env `xiao_s3_coleta` some.
2. **As ferramentas:**
   - `takes --dica TEXTO`: a dica aparece na tela a cada take e vai para o `.seq.json`, para o
     Colab separar por distância e tom. A numeração continua de uma rodada para a outra;
   - `pacote --sessao …`: o zip, o LEIA-ME (os níveis, a distância e o tom de cada take, o
     `pre_fala`, as horas), os SHA256SUMS e a conferência do zip lido de volta;
   - o `caffeinate`.
3. **Gravar a placa (com o ok) e conferir:**
   - o boot de uso chega ao PRONTO;
   - uma fala de teste dá a resposta certa (centavos);
   - `coleta.py medir --minutos 1`: 0 lacunas e o `ganho=2`, e depois a placa volta ao PRONTO
     sozinha.
4. **Os 38 takes** (estúdio quieto, de dia; o dono sentado, a placa no lugar de sempre):
   - 10 a ~50 cm, voz normal;
   - 10 a ~1 m, voz normal;
   - 10 a ~1,5 m, voz normal;
   - 8 a ~2 m, um pouco mais alto.
5. **15 parecidas** (`--negativo`): "Hey King", "hey vizinho", "Viking" no meio de uma frase ("vi
   um viking na TV"), "hey, liga", "ei, Vi". A lista sai do LEIA-ME e o Colab pode trocar.
6. **1 h de estúdio normal** (quieto: o dono trabalhando, teclado, mouse, cadeira, falando
   sozinho), enquanto eu fecho os docs.
7. **O pacote, o Drive e a mensagem ao Colab.** Pedir a ele o ok da 1ª sessão antes da 2ª, porque
   ela é a primeira com a 2 m e as parecidas.

### H2c2 — a coleta 2: com música (no mesmo dia da H2c1, por decisão do dono em 2026-11-23) — ✅ fechada em 2026-11-23

**O resultado (2026-11-23; o detalhe no diário):** 38 takes, 22 parecidas e 3.600 s com música, todos
com `lacunas: []`, 0 checksums errados e ganho 2. **O Colab ficou com 27 takes, as parecidas e a hora;
nada se repõe.**

**O cuidado:** a H2c1 e a H2c2 ficam no mesmo lado do treino (o Colab separa treino e teste por sessão,
e as duas têm o mesmo dia, a mesma voz e o mic no mesmo lugar). A H2c3 e a H2c4 ficam noutros dias.

- **38 takes** com música tocando nas caixas da Scarlett, em volume de fundo a médio:
  - 10 a ~50 cm, normal;
  - 10 a ~1 m, mais baixo;
  - 10 a ~1,5 m, mais rápido;
  - 8 a ~2 m, normal.
- **22 parecidas**, com a música (proposta minha, com os ajustes do Colab de 2026-11-23, a confirmar
  no roteiro): as 10 frases em duas distâncias, e "Hey, Vi" 4 vezes, porque é o começo exato da
  palavra:
  - 11 a ~1 m, voz normal: as 10 e mais um "Hey, Vi";
  - 10 a ~2 m, voz normal: as 10;
  - 1 a ~2 m, apressado: "Hey, Vi".

  As 10: Vinícius · Vitória · Vivian · Hey, Vi · Hey, vida · Hey, viu? · Hey, vi um negócio · Hey
  vizinho · Hey Vicky · Vi um viking na TV.
- **1 h de estúdio normal com música:** os gêneros que o dono ouve, com grave (é onde o passa-alta
  pode aparecer). O dono trabalha junto.

- **Se tossir, espirrar, rir ou bater em algo num take, não se refaz:** o dono me diz o número, e
  eu anoto (`coleta.py anotar`; o Colab pediu, 2026-11-23).

### H2c3 — a coleta curta, só teste, e a noite (marcada pelo dono para 2026-11-24, de noite; D73; não aconteceu nesse dia, e a data nova é dele)

**Antes (a ferramenta):** o `montar_pacote` guarda tudo na memória (`conteudo`), e a noite tem ~1,2 GB: passa
a escrever o zip em pedaços, com o sha calculado no caminho, e a conferir relendo em pedaços. Teste e
mutação. O roteiro `estudio_c3.sh` já está em **20 min**; falta um `noite_c3.sh`.

**O roteiro** (os scripts em `~/viking-wakeword/_roteiros/*_c3.sh`; o "vai" por parte; responder ao FALE em
até ~1 s, porque a demora é metade do problema de recorte do Colab):
- **29 takes** de noite: 8 a ~50 cm cansado ou rouco, 8 a ~1 m de lado para a placa, 8 a ~1,5 m normal, 5 de
  outro canto do estúdio. Sem podcast de fundo (o Colab o sintetiza);
- **20 parecidas**, sem fundo: as 10 da H2c2 a 1 m e a 2 m;
- **20 min** de estúdio com podcast ou vídeo nas caixas e o dono falando. Outra pessoa **só com o ok dela**,
  porque o áudio vai ao Drive e ao Colab;
- **a noite**, quando o dono for dormir: 6 a 10 h, estúdio vazio, na pasta própria
  (`AAAA-MM-DD_noite_sala`, a data em que começar), a tampa aberta, a tomada, a janela do Terminal; a voz do
  Viking desligada, e de volta sozinha de manhã. ~1,2 GB (14 GB livres em 2026-11-23). As horas de sala
  vazia são negativo fácil: nunca entram na taxa de falsas em uso.

Dois zips: `…_c3` e `…_noite`. **A combinação:** o Colab separa treino e teste pela data da pasta, e a noite
(para o treino) tem a data da coleta 3 (teste): a mensagem a ele pede a separação pelo nome nessa data.

**Se o dono der o ok do gasto** (centavos): 10 min da voz do próprio Viking (o TTS) pelas caixas, para o
aparelho não acordar com ela (perguntado, sem resposta em 2026-11-23).

### H2c4 — a coleta 4: um dia comum, guardada para o teste — ❌ cancelada em 2026-11-23 (D73)

**Por quê:** o Colab a cancelou no replanejamento (a medida de falsas vem do uso), e o teste passou para a
H2c3. O texto fica, para o caso de ela voltar.

- Outro dia e outro horário, **tudo misturado** como num dia de uso:
  - **37 takes** em todas as condições de antes, sem ordem: a dica sorteada pelo `coleta.py`;
  - **15 parecidas;**
  - **1 h de estúdio** do jeito que o estúdio estiver.
- O LEIA-ME marca a sessão como **teste**: ela nunca entra no treino. É o número de falsas por hora
  em que dá para confiar (com os limites da D71).
- **No fim, a conta da coleta inteira:** as horas, os takes por distância e tom, as saturadas, e a
  lista do que o Colab descartou.

### Depois do modelo na placa — o registro das quase-ativações (pedido do Colab, confirmado pelo dono em 2026-11-23, D72)

O pedido dele, para o firmware que roda o modelo:
- dois limiares na média deslizante de 5: o de ativar e um bem mais baixo (`T_registro`, 0,5);
- cada cruzamento de `T_registro` vai ao log, sempre (o horário, o pico e se ativou), e um clipe de
  ~3 s (2 s antes e 1 s depois) vai ao laptop de casa, com teto de 200 por dia;
- um jeito simples de apagar tudo.

**O que falta decidir ou desenhar (nosso):**
- **a consequência, dita ao dono e aceita (D72):** o aparelho guarda pedaços de voz no laptop de casa,
  inclusive de outras pessoas no estúdio;
- **o log guarda as horas ouvindo**, não só os cruzamentos: um contador acumulado de segundos com o
  modelo rodando, gravado a cada minuto, que sobrevive a uma queda de energia e **para, sem zerar**,
  quando o interruptor do HA desliga (o Colab aceitou e detalhou em 2026-11-23);
- **as horas que provam "≤ 1 por dia de 16 h", a 95%:** 48 h com 0 falsas, 76 h com 1 e 101 h com 2
  (Poisson, conferido aqui). A sessão de 1 h guardada para o teste, com 0 falsas, só dá 48 por dia:
  quem mede é o uso (D71); a coleta serve para treinar;
- o caminho é a ponte (`viking casa`), com o mesmo HTTPS e o token do aparelho, e não um serviço novo;
  o interruptor do HA desliga também o registro;
- os clipes nunca vão ao repo nem à nuvem do Viking; saem do laptop só pelas mãos do dono;
- a contagem continua exata com a Wi-Fi caída e depois de um reinício.

## Sessão H3 — o Viking mandando no Home Assistant (criada em 2026-11-21, na abertura da H1)

- **Entrega:** o chat (Mac, e depois o app) e as frases compostas ("apaga tudo e me lembra
  amanhã") alcançam o HA pelo Viking, não só pelo reconhecimento local do HA.
- **Ideia, a medir:** a ponte de casa como "mãos" do HA (como o `viking maos` do navegador): uma
  intenção tipada e de uma lista fechada de domínios, executada no laptop pela API REST local;
  nunca o HA aberto para a internet.
- **Confirmado pelo dono em 2026-11-30 (D75):** "quero que o Viking tenha controle do HA". O que
  aconteceu no dia: uma tomada (Tuya, "Tomada - Natal") entrou no HA; a voz ligou as luzes pelo agente
  local, mas toda frase que ele não casava ia ao Viking da nuvem, que respondia "não tenho acesso".
  **A ordem fica:** o HA primeiro, sempre; o que ele não reconhece vai ao Viking **com a lista dos
  aparelhos expostos** ao Assist; o Viking devolve uma ação tipada (o domínio, o serviço, a entidade
  da lista), e **a ponte a executa** no HA local. A nuvem nunca entra na rede de casa.
- **Primeiro a voz, depois o chat:** pela voz, a ação volta na resposta do `/voz/responder` (a ponte já
  está no meio). Pelo chat (`viking chat --nuvem`, o app), a ponte pega a ação numa fila, como o
  `viking maos` (D61).
- **Junto, porque também é deploy do motor:** dizer à transcrição que o assistente se chama Viking
  (`assistant/voz.PEDIDO_DE_TRANSCRICAO`): em 2026-11-30 ela escreveu "Vicky". A ponte já pergunta de
  novo ao HA sem o chamamento (`ponte.sem_chamamento`), e o HA aceita os nomes errados no
  `custom_sentences/pt-BR/viking_natal.yaml` (fora do repo, no laptop).
- **Perguntas ao dono na abertura:** quais domínios entram (só `switch`/`light`, ou também
  `climate`, `media_player`…); o que pede confirmação (desligar algo que não pode desligar sozinho); se o
  chat entra nesta sessão ou numa segunda; e o que a ponte diz quando a ação não sai.

## Sessão 15 — coach 1: registrar (planejada em 2026-09-28)

- **Entrega:** "supino 4x8 80kg" fica guardado estruturado (exercício, séries, repetições,
  carga, unidade); recordes e volume por semana.
- **Escolhas de arquitetura previstas:**
  - **O modelo aponta, a regra decide:** o Gemini só extrai os campos do texto do dono. Volume,
    recorde e progresso são contas do código, com teste (skill `integracoes` §4).
  - **Registrar treino é uma escrita do dono, não uma memória:** não precisa do "sim" da D48, mas
    tem o `desfaz` e a linha no `registro`, como o calendário.
  - **Unidade explícita** (kg/lb), sem converter em silêncio.
  - **Nomes de exercício normalizados** num catálogo pequeno, que o dono corrige. "Supino" e
    "bench press" são um só.
- **Libs/repos a reaproveitar:** nenhuma. São tabelas e contas.

## Sessão 16 — coach 2: planejar e cobrar (planejada em 2026-09-28)

- **Entrega:**
  - o plano é ajustado pelos logs e pelo material do dono, que é citado;
  - dor relatada muda o plano e sugere fisioterapeuta ou médico se persistir, sem nunca
    diagnosticar;
  - "faz 5 dias sem treinar" chega por e-mail.
- **Escolhas de arquitetura previstas:**
  - **A cobrança é uma "pergunta agendada":** o Scheduler dispara, o motor lê os treinos e manda o
    e-mail (padrão das automações do Khoj e do resumo matinal do OpenJarvis).
    - Idempotente pela mesma reserva do lembrete (S9).
    - O texto enviado leva a marca do Viking e volta como conteúdo de terceiro (regra de
      2026-09-28).
  - **O material do dono é citado** (arquivo e trecho, da 14); sem citação, a resposta diz que é
    conhecimento geral.
  - **Dor e lesão:** uma regra fixa, testada, no texto de sistema e na resposta. Nunca
    diagnostica, ajusta o treino e sugere profissional se persistir. Não fica a critério do
    modelo.
- **Libs/repos a reaproveitar:** nenhuma.

## Sessão W1 — o PC Windows como máquina principal (criada em 2026-11-30, D74; ✅ fechada em 2026-12-03, no PC)

**Objetivo verificável:** no PC, dentro do WSL, a suíte passa como no CI, e a placa ligada na USB do PC
recebe o mesmo firmware de uso que saiu do Mac e mostra as mesmas linhas no serial. Depois, os segredos,
o chat e o navegador (W1b). **Quem roda:** o Claude Code do PC, com o dono; o Claude do Mac alcança o PC
pelo alias `pc` (Tailscale) só para medir, nunca para instalar.

**Medido no PC em 2026-11-30 (só leitura, pelo túnel):** Windows 11 Pro 25H2 (build 26200), virtualização
ligada, 862 GB livres; Git 2.56.1 com `core.autocrlf=true` no `gitconfig` do sistema; Python 3.12.10; VS
Code; Claude Code; `gh`; Tailscale; Chrome. **Sem** WSL, `uv`, PlatformIO, `gcloud` nem `usbipd`. O
`~/.ssh/config` do Windows tem `home-server` e `mac`, e os dois respondem por chave (`BatchMode`).

**As versões do Mac em 2026-11-30, para o PC repetir:** `uv` 0.11.24; PlatformIO Core 6.2.0.post1, com a
plataforma fixa no `platformio.ini` (61.04.00); o servidor da placa (`~/esp32-mac`) com `esptool==5.4.0` e
`pyserial` 3.5 numa venv própria (Python 3.13.5 no Mac; 3.12 serve).

| C | Faz | ✅ Checkpoint | 🐞 Previsto → depurar |
|---|---|---|---|
| C0 | **o dono, num PowerShell de administrador:** `wsl --install -d Ubuntu-24.04`, reiniciar, criar o usuário do Linux; depois `%UserProfile%\.wslconfig` com `[wsl2]`, `networkingMode=mirrored` e `memory=4GB` (o PC tem 12,8 GB, 4,9 livres com o uso do dono em 2026-11-30; sem o teto, o WSL pode pegar a metade), e em `[experimental]` `autoMemoryReclaim=gradual` (devolve ao Windows o que o Linux não usa); `wsl --shutdown` | `wsl -l -v` mostra o Ubuntu na versão 2; dentro dele, `wslinfo --networking-mode` diz `mirrored` e `free -g` mostra ~4 de total | o instalador pede outro reinício → reiniciar e repetir o `-l -v` |
| C1 | no WSL: `git`, o `uv` 0.11.24, o `gh` (login do dono); o clone em `~/LifeOs` (**no disco Linux**, nunca em `/mnt/c`); `uv sync --locked --extra dev --extra nuvem`; `bash scripts/instalar_hooks.sh` | `git ls-files --eol` sem nenhum `w/crlf`; os portões de "Comandos" do `AGENTS.md` (pytest, ruff, format, mypy, gitleaks) verdes, lidos pela linha literal, com **0 falhas** e os pulados explicados | uma falha só no WSL → é notícia: abrir `docs/erros.md` antes de mexer |
| C2 | o Claude Code **dentro do WSL** (o VS Code com a extensão WSL, abrindo `~/LifeOs`); a memória do Claude copiada do Mac (`scp mac:` da pasta `memory/` do projeto) para a pasta do projeto no WSL | uma sessão nova lê o `CLAUDE.md` e a memória; o `ssh home-server` responde **de dentro do WSL** (uma chave nova do WSL, autorizada no laptop pelo dono, ou pelo Windows, que já tem acesso) | — |
| C3 | a placa no Windows: uma pasta `esp32-win` com uma venv e o `esptool==5.4.0`; o `rfc2217_local.py` e o `esptool-usbjtag.cfg` copiados do `~/esp32-mac` (`scp mac:`); um `serve.ps1` que faz o que o `serve.sh` faz (acha a COM da XIAO pelo VID `303A`, serve em 127.0.0.1:4000, recomeça quando a placa reenumera) e liga no logon (Agendador de Tarefas) | com a placa na USB do PC, `serve.ps1` diz "servindo COMn"; do WSL, `nc -z 127.0.0.1 4000` conecta; da rede de casa, a 4000 **não** responde | o WSL não alcança o 127.0.0.1 do Windows → conferir o `mirrored` (C0) antes de abrir a porta para outra interface |
| C4 | no WSL: o PlatformIO 6.2.0.post1 pelo instalador oficial; `bash firmware/viking-voz/buscar_libs.sh`; o modelo (`viking_v1/`) e `~/viking-wakeword/` copiados do Mac (`scp -r mac:`; fora do repo, D73); `gerar_modelo.py gerar --so-modelo`; o `segredos.h` pelo `montar_segredos.sh` (o SSH ao laptop; **nunca lido**) | as 4 impressões do `buscar_libs.sh` iguais às do Mac (`f0d1618f…`, `5e4cdbd5…`, `00ed23cc…`, `79dd472d…`); `pio run -e xiao_s3` SUCCESS, e os símbolos do ELF (`nm -S`) com os mesmos tamanhos que o do Mac do mesmo commit | impressão diferente → CRLF ou outro commit: `git ls-files --eol` e o `rev-parse` das fontes |
| C5 | **com o ok do dono:** a placa sai da USB do Mac para a do PC; o v1 de verdade (o `.tflite` e o `.json` de `~/viking-wakeword/modelo/viking_v1_real/` do Mac, `scp mac:`) vira o `src/modelo.h` pelo `gerar_modelo.py gerar --so-modelo` com o sha `e3b2b546…` (o C4 usou o de brinquedo, que não reconhece a voz; 2026-12-03); e se grava o `xiao_s3` | o serial mostra o PRONTO e `escuta: ligada, limiar 0.950 (do modelo), arena 26540 bytes, modelo e3b2b546`; uma fala pelo botão responde; um "Hey Viking" acende o LED | a gravação falha no reset → o `esptool-usbjtag.cfg` não chegou ao servidor (`ESPTOOL_CFGFILE` no `serve.ps1`) |
| C6 | os docs: no `CLAUDE.md`, "Quando a sessão roda no PC" (o que mora lá, o que fica no VPS, o servidor da placa); `AGENTS.md` (o `.gitattributes`), o diário, a barra; commit, push | CI `success` do SHA | — |

**W1b — os segredos, o chat e o navegador (~1h30, outra sessão, logo depois):**
- **Os segredos, com o ok do dono na hora:** `scp` **do WSL** puxando do Mac o `.env`, o `secrets/` e o
  `data/viking.db`, e o `.env` do clone do Jev (o clone se refaz do fork, ramo `viking-openrouter`). Nada se
  imprime: os nomes se conferem com `grep -o '^[A-Z_]*=' .env`. O `gcloud` se instala no WSL e o **dono**
  faz o login (`gcloud auth login` e o ADC); a pasta de credenciais do Mac não se copia.
- **O que prova, sem gastar:** `viking lembretes --nuvem` (lê), `viking registro` (o banco copiado), o
  `CLAUDE.md` com a lista do que não roda sem pedido. Um `viking chat --nuvem` gasta: só com o pedido do dono.
- **O navegador:** o Jev e o Browser Harness no WSL, o Chrome do Windows (o que tem os logins do dono) pela
  porta de depuração em 127.0.0.1, que o modo espelhado alcança. **Não medido**: `viking browser --doctor`
  diz se funciona; se não, a decisão volta ao dono (Chrome dentro do WSL, sem os logins, ou ficar no Mac).
- **Uma máquina só com o `viking maos`** (as duas pegariam a mesma fila). O Mac sai de uso quando o dono
  disser; até lá, uma chave trocada se troca nas duas máquinas.

**W1b, 2ª metade — o navegador no PC (feita em 2026-12-03 à noite; 2026-12-04 00:50Z–01:05Z):**

| Pergunta ao dono | Resposta | Consequência |
|---|---|---|
| Qual Chrome o Viking dirige? | um perfil só do Viking, no Chrome do PC | a D80; ele faz login nessa janela só no que quiser |
| Como a chave do Jev chega ao PC? | do Mac | veio direto por `ssh.exe` (o clone do Mac mora em `~/jev-ultrafast`, fora do Desktop: a hipótese do plano estava errada) |
| A tarefa que gasta? | "vê se eu tenho crédito lá; se sim, pode usar" | o saldo lido antes (só os números) |

Medido antes de escolher: desde o Chrome 136, `--remote-debugging-port` não vale no perfil padrão (a página
do Chrome, lida em 2026-12-03; o do PC é o 158), e o harness 0.1.13, no Linux, só procura perfis em
`~/.config`. O caminho que funciona é o `BU_CDP_URL` com um perfil próprio.

| N | Fez | Medido |
|---|---|---|
| N1 | o clone do fork, ramo `viking-openrouter`, e o `uv sync` dele | o commit `afbee69`, o mesmo do Mac |
| N2 | o `.env` do Jev, do Mac para `jev-ultrafast/.env` (600), sem abrir | o sha256 igual nos dois lados; os 6 nomes |
| N3 | no `.env` do Viking: `VIKING_JEV_DIR=jev-ultrafast` e `BU_CDP_URL=http://127.0.0.1:9335` | as 2 linhas, o arquivo em 600 |
| N4 | `bash scripts/chrome_viking.sh abrir`; `page_info()` pelo harness; `viking browser --doctor` | `daemon alive` e `active browser connections — 1`; a suíte com o clone: 3248 passed, 466 skipped (2 contratos com o Jev deixaram de ser pulados) |
| N5 | `viking browser --url https://example.com --goal "diga o título da página"` | saída 0, "Example Domain", 0,5 s; o total gasto no OpenRouter igual antes e 1 min depois (US$ 3,473 de 5; pode haver atraso na conta) |

**O que o `--doctor` ainda mostra no PC, e é esperado:** `[FAIL] chrome running` (ele procura um Chrome no
Linux; o nosso está no Windows) e `[FAIL] Browser Use cloud auth` (a nuvem do harness, que o Viking não
usa). Por isso o `viking browser --doctor` sai com 1 no PC. O que vale é `daemon alive` e a conexão ativa.
**Não medido:** uma tarefa com cliques e digitação; um site com login; o `viking maos` no PC (uma máquina
só, e só com o pedido do dono). Na primeira tentativa a tarefa falhou porque a janela do Chrome do Viking
tinha sido fechada (0 processos do perfil); a suíte de testes não a fecha (medido), e quem fechou não foi
medido.

## Sessão W2 — a voz pelo PC (criada em 2026-12-03, D78; depois do C6 da W1 e do dia de uso da H2v1)

**Entrega (verificável):** o aparelho do estúdio fala com a ponte no PC (WSL), a resposta sai pelos
monitores de estúdio (a Scarlett 2i2 do PC), e a regra da aprovação segue provada: a janela dos dois
toques só abre depois de a fala inteira tocar **num alto-falante de verdade** (`tests/test_casa.py` verde,
com os casos novos).

**Não faz:** voltar à Scarlett ou ao laptop com o PC desligado (o dono dispensou: a voz fica muda e o
Viking segue pelo chat); a H2m3; a P3 do painel (fica mais simples: a ponte e o painel na mesma máquina).

**Respostas do dono (2026-12-03):**

| Pergunta | Resposta | Consequência |
|---|---|---|
| A ponte inteira no PC, ou um alto-falante no PC com a ponte no laptop? | a ponte inteira no PC | o aparelho passa a falar com o PC; uma chave nova da `viking-casa@` gerada no PC |
| O PC fica ligado? Desligado, a voz volta à Scarlett? | ele liga o PC ao acordar; desligado, pode ficar muda (o Viking segue pela nuvem) | nenhum caminho de volta ao laptop |
| Quanto atraso a mais no som pelo Windows? | até ~0,5 s a mais que o laptop | portão medido no C2 |

**Medido em 2026-12-03 (o achado que abre a sessão):** com a Scarlett no PC, o laptop só tem a placa
interna, e o ALSA dele cai no PulseAudio, que toca numa saída vazia: o `aplay` de silêncio sai com **0**, e
a ponte registrou `fala: ok ha` sem o dono ouvir nada. Hoje, nesse estado, **uma aprovação pela voz abriria
a janela dos dois toques sem o dono ter ouvido a proposta.** Até a W2 fechar, nenhuma aprovação pela voz.

**Decisões técnicas do agente (declaradas):**

| Decisão | Por quê | O que me faria mudar |
|---|---|---|
| O `Tocador` (`casa/som.py`) ganha um segundo comando de uma **lista fechada** (`aplay` ou `paplay --raw` pelo PulseAudio do WSLg), escolhido no `casa.json`; nunca um comando livre | reaproveita o subprocesso, o teto e o `ErroDoSom`; o fim do processo é a confirmação do fim | o atraso medido passar de 0,5 s, ou o som seguir saindo depois de o processo terminar → um tocador do lado do Windows que confirme o fim |
| **Antes de tocar, a ponte confere que a saída é a de verdade** (o nome do dispositivo da Scarlett na configuração; uma saída vazia, `auto_null` ou outra, é `ErroDoSom`); vale também para o laptop, se um dia voltar | o achado acima | — |
| A cauda do som (o que ainda sai depois de o processo terminar) é **medida** e somada antes de abrir a janela dos dois toques | a regra é "ouviu inteiro", não "o processo terminou" | — |
| O HA continua no laptop; a ponte o alcança por um caminho combinado com o painel (P2) no `handoff.md`, de preferência um encaminhamento SSH local (`home-server`, por chave), não HTTP aberto na Wi-Fi | o token do HA não viaja em claro, e o painel usa o mesmo | o encaminhamento cair com frequência → HTTPS no HA |
| A porta 8765 abre no firewall do Windows e do Hyper-V **só para a sub-rede local**, perfil privado | a régua da D70: só a rede de casa | — |
| Um par de chaves **novo** da `viking-casa@`, gerado no PC (`viking casa --preparar`); só o certificado sobe; a do laptop é apagada depois de uma semana de uso | a D70: a chave privada nunca sai da máquina onde nasceu | — |
| O WSL e a ponte ficam de pé por uma tarefa no logon do Windows, **sem a janela escondida** que derruba o servidor da placa (medido em 2026-12-03, a W1) | sem sessão aberta o WSL para, e a ponte com ele | — |

| C | Faz | ✅ Checkpoint | 🐞 Previsto → depurar |
|---|---|---|---|
| C0 | este plano, a D78, o `handoff.md`; o que a H2m3 e a P3 dizem do laptop, corrigido para o PC | `git grep -n "laptop"` nas seções H2m3 e P3 revisto | — |
| C1 | `som.py` com a lista fechada e a conferência da saída; `config.py` com os campos; testes e mutações (o comando fora da lista é recusado; a saída vazia é `ErroDoSom`; o `paplay` que morre é `ErroDoSom`; a proposta fecha nos três) | `python -m pytest tests/test_casa.py` verde; cada mutação morta pelo teste certo | o `paplay` sai 0 mesmo com o PulseAudio sem saída (é o achado) → a conferência roda antes, por `pactl` |
| C2 | no PC: `sudo apt install pulseaudio-utils` (**o dono**); um tom de 1 s e uma fala de teste saem nos monitores; medidos o atraso do começo e a cauda do fim, contra o laptop | os dois números com data; o atraso a mais ≤ 0,5 s | o WSLg não vê a Scarlett → o padrão do Windows; o volume do Windows |
| C3 | `viking casa --preparar` no PC; o certificado sobe (`casa-chave --executar`, **ok do dono**; precisa do `gcloud`: depois da W1b, ou pelo VPS); `viking casa --conferir` verde (o HA, o motor, o som) | o `--conferir` sem falha, lido pela linha | — |
| C4 | o firewall (**o dono**, PowerShell de administrador) e o nome ou o IP fixo do PC no certificado | do laptop, `/saude` sem token dá 401; de fora da sub-rede, nada responde | o modo espelhado do WSL e o firewall do Hyper-V |
| C5 | `montar_segredos.sh` lê a pasta **deste** PC (nada impresso); **ok do dono** → a placa gravada; uma fala responde pelos monitores; uma aprovação de ponta a ponta (os dois toques só depois do fim) e uma com o som cortado no meio (a proposta fecha) | o serial e o log da ponte no PC | o aparelho guarda o certificado velho → gravar de novo |
| C6 | **ok do dono** → `systemctl --user disable --now viking-casa` no laptop (a pasta dele fica uma semana, para voltar atrás); docs, commit, push, CI | CI `success` do SHA | — |

**Riscos:** subir o certificado e apagar a chave velha (irreversível: com ok); o PC dormindo = o aparelho
mostra erro; com o PC desligado, as luzes pela voz param também (o app do HA segue).

**C2, medido com o dono em 2026-12-04 (14:52Z–14:56Z; o tom a −20 dBFS, PCM 24 kHz mono pelo `paplay --raw`
do WSL; o Windows com a saída padrão "Speakers (Scarlett 2i2 USB)", volume 88):**

| Passo | O dono ouviu | O `paplay` | A leitura do Windows (Core Audio, `powershell.exe`) |
|---|---|---|---|
| tom de 1 s | inteiro, começou na hora | saída 0 em **0,12 s** | Scarlett, mudo 0 |
| varredura de 2 s | inteira, sem corte | saída 0 em **0,02 s** | Scarlett, mudo 0 |
| tom de 1 s com o Windows no mudo | nada | saída **0** em 0,60 s | **mudo 1** antes e depois |
| tom de 5 s, o mudo posto e tirado no meio (2 vezes) | cortou ao clique | saída 0 em 4,51 s e 7,52 s | lida só depois do `paplay`: mudo 0 (perdeu o corte); lida **em paralelo**: **mudo 1 em t=1,2 s** |
| a saída trocada para outra placa | — | — | **não medido**: o PC não tem outra saída boa (o dono) |

- **O fim do `paplay` não é o fim do som:** o WSLg entrega o áudio ao Windows e o processo sai de 0,02 s a
  7,5 s depois de começar, sem relação com a duração (1 s, 2 s, 5 s). A regra "a janela dos dois toques abre
  depois do fim do tocador" **não vale no PC**: a ponte tem de calcular o fim pelos bytes.
- **O mudo do Windows passa calado pelo `paplay`** (saída 0), como o `aplay` do laptop numa saída vazia. O WSL
  não vê (a `RDPSink` continua lá); o Windows, sim.
- **A leitura do Windows:** 0,59 s na primeira vez (o `Add-Type` compila), 0,37 s depois; uma leitura levou
  3,3 s com o PC ocupado. Um `powershell.exe` por leitura é lento e irregular.
- O atraso do começo: o dono ouviu "na hora" (não medido em milissegundos; o portão de 0,5 s a mais fica pelo
  ouvido dele, e a fala de verdade entra no C5).

**A decisão do C2 (o agente, com os números acima):** o tocador do PC ganha uma **vigia do Windows**: **um**
`powershell.exe` de script fixo (nunca um comando da configuração), que lê a saída padrão, o mudo e o volume
a cada ~0,1 s, aberto antes da fala e fechado depois do fim **calculado pelos bytes** (cada pedaço soma a sua
duração a partir de quando chegou) mais uma folga. Mudo, volume 0, uma saída cujo nome não contém o da
configuração (`saida_windows`, "Scarlett 2i2"), ou a vigia sem ler por mais de 1 s → `ErroDoSom`, e a proposta
fecha. No WSL, o `paplay` sem a vigia é configuração recusada.

**Estado (2026-12-04 16:45Z): do C0 ao C5 feitos, menos o corte pelo mudo ao vivo; a voz do estúdio sai pelo
PC.** O dono parou aqui: a prioridade dele agora é a voz **rápida e objetiva** (abaixo, "Depois da W2").
- **C3 (15:17Z–15:35Z):** o `--preparar` falhou uma vez sem dizer qual campo ("a conta tem de ser…" juntava
  três conferências). Agora a conta e a URL do motor vêm do `config`, as aspas saem, e o token do HA se testa
  no HA na hora, cada pergunta repetida até 3 vezes (`ce6221d`, 13 testes novos). O certificado subiu com o ok
  do dono às 15:34:58Z: a `viking-casa@` tem **2 chaves** (a do laptop até o C6). O `--conferir` passou
  inteiro. A ponte ouve na 8765 do WSL num `nohup` (o log em `~/.local/state/viking-casa/`).
- **C4 (15:50Z–15:59Z, dois UACs do dono):** a Wi-Fi do Windows ficou privada, e há duas regras de entrada
  só da TCP 8765 e só da rede local: `Viking-ponte-8765` (Windows) e `Viking-ponte-8765-wsl` (Hyper-V, o que
  barra o WSL; ele bloqueava toda entrada). O 1º UAC criou só a rede privada: a conta da sub-rede estourava
  o `int32` do PowerShell (`192 -shl 24`), e o log estava numa pasta que só o administrador lê. Do laptop,
  o `/saude` dá 401.
- **C5 (16:05Z–16:45Z):** o boot log antes, a placa gravada duas vezes com o ok do dono (91 s e 102 s, os 4
  blocos verificados). **Achado:** a placa não acha o PC pelo `.local`. O `hostByName` do core faz a
  consulta mDNS **legada** (de uma porta qualquer), e o Windows só responde à que vem da porta 5353 (medido
  do laptop com as duas; o avahi do laptop responde às duas, por isso o `laptop.local` funcionava). O nome
  **curto** do PC, que o DNS do roteador resolve pelo DHCP (TTL 0, o IP certo), já estava no certificado:
  o `montar_segredos.sh --pc` o sugere (`7ad1a8f` e o commit de fechamento). Ao vivo, pelo botão:
  - "que horas são": o HA local respondeu, pelos monitores (a vigia não acusou nada);
  - o token do Gmail na nuvem tinha vencido: o dono refez o `viking gmail --login` no PC, o segredo
    `viking-gmail` ganhou uma versão (16:35Z), e o motor ganhou a revisão `motor-00018` com a **mesma imagem**
    (`3bc72ef`; só a etiqueta `token-gmail`), porque o motor lê o segredo uma vez por processo e o agendador
    não o deixa morrer;
  - **uma aprovação de ponta a ponta:** a proposta de arquivar foi falada por 1 min 45 s, a ponte passou a
    `aguardando` **só depois do fim** (13:40:15 de São Paulo), os dois toques às 13:40:17, confirmado às 13:40:37;
  - a proposta seguinte passou do que se fala inteiro, e o motor a recusou (`erro`): fechou, do lado seguro.
  - **Não testado ao vivo:** o mudo no meio da fala (só nos testes do N3).
- **O "Hey Viking" só acende o LED** (é a H2v1): abrir a conversa pela palavra é a **H2m3**.
- **Falta:** o mudo ao vivo, o N7 (a ponte e o servidor da placa voltando sozinhos) e o C6 (o laptop
  desligado), depois de um dia de uso.

**Depois da W2: a voz rápida e objetiva (o dono, 2026-12-04 16:45Z).** "O raciocínio dele demora muito, e ele
é muito enrolado. Preciso que ele seja mais objetivo, como ter uma conversa com você. E ele demora muito para
me responder." O que se viu hoje: do fim da fala do dono ao fim da resposta, 11 a 27 s nas falas curtas; a
proposta de arquivar lida por 1 min 45 s (os e-mails inteiros, com repetição); o áudio quebrando às vezes.
**Primeiro passo, antes de escolher:** a ponte medir, sem texto, o tempo de cada etapa (ouvir, o HA, o turno,
a primeira frase do TTS, a fala inteira). As alternativas a pesar com os números: um texto de sistema próprio
da voz (curto, sem ler e-mail inteiro, a proposta em uma frase); o raciocínio do modelo no mínimo pela voz; o
áudio direto ao modelo (sem a transcrição separada); um TTS mais rápido ou o modelo de áudio nativo; e o
dono ver a transcrição e a resposta de uma sessão de teste (um registro que ele liga e desliga, decisão dele).

**Estado (2026-12-04 15:06Z): C0, C1 e C2 feitos, e o código do C2 também (`2d3c66e`):** a vigia do Windows
(`som.VigiaDoWindows`) e o fim calculado pelos bytes (`CAUDA_S` 0,5 s), a `saida_windows` no `casa.json`
(obrigatória no WSL), 22 testes novos e 10 mutações mortas. Ao vivo, sem som: a vigia abre em 0,54 s e lê a
cada ~0,1 s (maior intervalo 0,116 s). **Não medido ainda:** uma fala de verdade pela vigia (é o C5). O C3, o
C4 e o C5 esperam o dono; o C6 fica para depois de um dia de uso (o dono, 2026-12-04).

(Antes, 2026-12-04 01:00Z: C0 e C1 feitos.)
- **C1:** `casa/som.py` tem a lista fechada (`COMANDOS`: `aplay` e `paplay`), `conferir_saida` (por `pactl
  get-default-sink`) e `da_configuracao`, que é o que o `viking casa` monta; `casa/config.py` lê `tocador` e
  `saida` do `casa.json` (um arquivo de antes vale `aplay` e nenhuma saída fixa); o `--preparar` pergunta os
  dois e o `--conferir` usa a mesma conferência. `tests/test_casa.py`: 101 passam (18 novos). As 9 mutações
  do som morreram no teste esperado (`python scripts/mutacoes.py "casa: o tocador" …`).
- **Achado que muda o C2 (medido no WSL do PC):** o PulseAudio do WSLg só mostra **uma** saída, `RDPSink`,
  que entrega o som ao Windows. Daqui a ponte recusa a falta de saída (`auto_null`, ou o `pactl` mudo), mas
  **não vê** se o Windows manda o som para a Scarlett, para outra placa ou para o mudo. A conferência do
  C1 é necessária e não basta no PC. No C2: medir se o `paplay` sai com 0 com a saída do Windows no mudo
  ou sem dispositivo; se sair, a ponte pergunta ao Windows qual é o dispositivo padrão (um `powershell.exe`
  de lista fechada) ou o tocador passa para o lado do Windows. Até lá, a regra continua: nenhuma aprovação
  pela voz.

## Sessões P0–P6 — o painel do Viking no PC (criadas em 2026-12-03, D77)

**Objetivo:** o Viking visível e controlável numa janela do PC: o dia (agenda, lembretes, tarefas), a casa,
o aparelho e a esfera que acompanha a voz. Briefing, marca e tokens em `docs/painel/`. **Quem roda:** o
Claude Code do PC; commits com "Painel:" no começo, sempre `git pull --rebase` antes do push (o Mac só edita
o repo quando o dono pede). **P0 fechada em 2026-12-03** (a marca e estes docs).

### P1 — o painel com dados de demonstração (~1h30; não precisa de segredo nem da placa)

**✅ Fechada em 2026-12-03** (C1 em `f5c2220`, C2–C4 em `409cbd0`; o uso do dono em `102cabb`, `3a41d61` e
`f8049bd`). O dono usou o `viking painel --demo` como app do Chrome ("me parece bom") e aprovou o ícone do
capacete. O teste de cliques (`scripts/painel_cliques.py`, 9 telas) consertou a meia tela (960–1100 px), e a
conferência exerce a faixa a cada 30 s. O resultado: 114 testes do painel, 14 mutações mortas e as duas
conferências com 0 problemas. O Playwright roda pelo Chrome do Windows (CDP), não pelo Chromium do WSL
(`AGENTS.md`, "Armadilhas").

| C | Faz | ✅ Checkpoint | 🐞 Previsto → depurar |
|---|---|---|---|
| C1 | `src/lifeos/painel/`: `fonte.py` (o `Protocol` dos dados: agenda, lembretes, tarefas, casa, aparelho, voz), `demo.py` (a fonte falsa), `estado.py` (puro: o que a faixa e a esfera mostram, com "sem dado" e "fonte fora do ar" **alto**, nunca uma lista vazia); o extra `painel = ["starlette", "uvicorn"]` no `pyproject` (já chegam pelo `mcp`: nenhum pacote novo, o lock muda só nos marcadores) | `tests/test_painel_estado.py` por tabela, verde; `uv lock --check` | — |
| C2 | `servidor.py` (Starlette, como `casa/servidor.py`): **só `127.0.0.1`**, `Host` que não seja local → 403, CSP `default-src 'self'; script-src 'self'`, sem CDN; só rotas `GET` na V1; `viking painel --demo` em `cli.py` | `tests/test_painel_servidor.py`: o bind, o 403, a CSP, todo texto de dado escapado (um lembrete com `<script>` aparece como texto), e a régua que **recusa rota de escrita** na V1 (lê as rotas) | o `Host` com a porta (`127.0.0.1:8770`) → comparar sem a porta |
| C3 | `estatico/`: o HTML, o `tokens.css` copiado de `docs/painel/` (um teste confere que são iguais), o JS puro, a esfera em canvas (os 6 estados, `prefers-reduced-motion`), as fontes Saira e Atkinson Hyperlegible servidas daqui (a licença de cada uma conferida e o arquivo dela junto) | a página abre no Chrome do Windows em `http://127.0.0.1:PORTA`; pelo IP da rede de casa, **recusada** (medido, como a 4000 da placa) | o Chrome do Windows não alcança o WSL → conferir o modo espelhado (W1 C0) |
| C4 | a conferência renderizada (skills `frontend-e-ux`, `webapp-testing`): capturas em 1920×1080 e em largura de celular, os 6 estados, o foco por teclado, o contraste medido sobre a cor composta; mutações curadas das réguas do servidor (bind, Host, escape, escrita) | as capturas olhadas uma a uma; as mutações mortas; os portões de "Comandos" verdes; push e CI do SHA; o dono usa e diz se ajuda | o Playwright não roda: falta a `libatomic1` no WSL (medido 2026-12-03; `sudo apt install libatomic1` é do dono); sem ela, só captura estática pelo Chrome do Windows em headless |

### P2 — os dados de verdade, só leitura (aberta em 2026-12-03; ✅ fechada em 2026-12-04, no PC, com o dono)

**Entrega (verificável):** `viking painel` (sem `--demo`) mostra a agenda de hoje, os lembretes e tarefas, as
luzes e tomadas que o dono marcou no HA e o aparelho (a ponte e o interruptor da voz), **só lendo**; uma
fonte fora do ar aparece alta, com o motivo. **Não faz:** nenhuma ação (P4), a esfera ao vivo (P3).

**Respostas do dono (2026-12-03):**

| Pergunta | Resposta | Consequência |
|---|---|---|
| O que a "Casa" mostra | só luzes e tomadas (ligado, desligado, sem resposta) | os domínios `light`, `switch` e `input_boolean`; os aparelhos se marcam no `viking painel --preparar` |
| De quem é o token do HA | o usuário de sempre dele (administrador) | a **D79**: as proteções ficam no painel (pasta 700/600, só `GET` de uma lista fechada) |
| O "Aparelho" e a esfera antes da P3 | a ponte responde + o interruptor `input_boolean.viking_voz` | "Pronto" com os dois ok, "Desligado" quando não; nunca "ouvindo" ou "falando" |

**Decisões técnicas do agente:** a pasta `~/.config/viking-painel/` com a régua do `casa/config.py`, copiada
(não importada: `casa/` muda na W2); o HA por `GET /api/states/<id>`, um aparelho por pedido; o endereço do
HA e o da ponte vêm da configuração (a ponte vai para o PC na W2, D78), e o caminho recomendado ao HA é um
encaminhamento SSH local; a ponte se confere por `GET /saude` **sem token** (qualquer resposta HTTP prova
que ela está de pé); um cache por seção (agenda 300 s, lembretes 120 s, casa e aparelho 30 s; uma falha, 15 s)
e rotas síncronas; a agenda por `por_data(..., sem_login=True)`, que nunca abre o login; o motivo de uma
falha é um texto fixo (o endereço, o token e o erro cru nunca vão à tela nem ao log).

| C | Faz | ✅ Checkpoint | Estado |
|---|---|---|---|
| C0 | o plano aqui, a D79, o aviso no `handoff.md` | os docs só nos trechos do painel | ✅ 2026-12-03 |
| C1 | `painel/config.py` (700/600, a lista fechada) e `painel/ha.py` (só `GET`, só da lista) | `tests/test_painel_config.py` e `test_painel_ha.py`: pasta aberta recusada; um HTTP falso grava cada pedido; id fora da lista recusado antes da rede; o token e o endereço fora do motivo e do log | ✅ |
| C2 | `painel/real.py` (a fonte de verdade), `painel/cache.py`, `calendar/service.por_data(sem_login=…)`, `requests` no extra `painel` | `tests/test_painel_real.py` e `test_painel_cache.py`; o `uv.lock` muda só nos marcadores | ✅ |
| C3 | `viking painel` sem `--demo`, `--preparar` e `--conferir` (`painel/terminal.py`); a régua que lê o código (nada em `painel/` escreve) | `tests/test_painel_terminal.py`; os portões verdes | ✅ o código e os testes · ✅ 22 mutações novas, 36 de 36 do grupo "painel" mortas pelo teste esperado · ✅ a página com as 4 seções fora do ar em 390, 560, 960, 1100 e 1920 px (`scripts/painel_larguras.py`: 0 problemas; as capturas olhadas) |
| C4 | `AGENTS.md` (as linhas do `painel/` e do `viking painel`), `docs/painel/dados.md`, o diário | CI `success` do SHA | ✅ 2026-12-03 (o CI está no `handoff.md`) |
| C5 | **depois da W1b, com o dono:** o encaminhamento SSH, `viking painel --preparar`, `--conferir`, e o painel de verdade na 8770 | as 4 seções com dado real, lidas pelo dono; a 1ª carga ≤ 3 s; da rede de casa, a 8770 recusada | ✅ 2026-12-04: a agenda, os lembretes e a casa com dado real ("os dados parecem certos", o dono); o **Aparelho declarado** "falta o endereço da ponte" (a ponte ainda está no laptop; volta a ser medido quando a W2 a puser no PC, decisão do dono); a 1ª carga 2,1 s, 2,5 s e 3,0 s (sempre depois de reiniciar, com o cache frio), e 6,7 s na vez em que a limpeza concluiu 3 lembretes na mesma leitura; a `/faixa` e a `/agora` abaixo de 5 ms; 5 larguras com 0 problemas |

**Fechada em 2026-12-04** (`2398251`, `8c46961`). Achados ao vivo e consertados no C5: o endereço do HA posto
no campo da ponte não se apagava (`f8d22a5`: um `-` apaga); o interruptor da voz aparecia também na Casa
(`b7be0fc`). O painel não lê mais "só": a 1ª parte da P4 (abaixo) entrou no mesmo dia, a pedido do dono.

### P3 — a esfera ligada à voz (depois do **C5 da W1**; mexe em `casa/` e no firmware)
- A ponte ganha um canal de estado só de leitura para o painel (SSE, token próprio, só a rede de casa):
  `pensando`, `falando` com o **envelope de volume** (o RMS por janela do áudio que ela toca, nunca o
  texto), `pronto`, `erro`.
- O `ouvindo` nasce na placa: um aviso curto à ponte ao acordar ou ao apertar o botão (junto da H2m3).
  Uma camada por vez, com o roteiro e o "vai" do dono.

### P4 — agir pela tela (a 1ª parte ✅ feita em 2026-12-04, a pedido do dono, D81; a 2ª aberta em 2026-12-04, D83, e fechada em 2026-12-12 **sem o teste ao vivo**, por decisão do dono, D84)
- ✅ **Concluir lembrete; os switches ON/OFF da casa** (o clique é do dono, nunca do modelo; uma lista
  fechada). Feito em `painel/acoes.py`, o único módulo de `painel/` que escreve: o interruptor liga direto
  (sem confirmar), só para os aparelhos da lista menos o da voz; cada lembrete tem um botão de concluir com
  "Desfazer" por 5 s; um lembrete atrasado há mais de 7 dias é concluído sozinho (tarefas nunca; até 20 por
  leitura). As duas rotas `POST` passam por uma guarda (a `Origin` do próprio painel, JSON, e a ficha do
  processo). Medido: 3338 testes, 49 de 49 mutações do grupo "painel", os cliques no navegador contra o demo
  (`scripts/painel_agir.py`) e ao vivo (o dono ligou e desligou a tomada; a limpeza concluiu os 3 lembretes de
  teste). Achado do dono: o app ficou com o JS velho depois de recarregar, e o clique não fazia nada
  (`8c46961`: o JS e o CSS com a impressão no endereço).
- **Aprovar pela tela (D52, D83; aberta em 2026-12-04 15:52Z).** As respostas do dono: o painel aprova os
  pedidos do **MCP** (`calendario.apagar`/`reagendar`, os do `viking aprovar`); a voz entra na P3; **só o
  clique**, com o risco aceito (uma app do PC pode aprovar o próprio pedido pela página; o `viking aprovar`
  segue no terminal). O código nunca vai à página: ela leva só o id da proposta. O plano:

  | C | Faz | ✅ Checkpoint |
  |---|---|---|
  | C0 | o aviso no `handoff.md`, este plano, a D83 | o diff só nos meus trechos ✅ `e789664` |
  | C1 | o navegador do Viking recusa endereço local (`_redacao.dominio_bloqueado`): achado da abertura, o Jev alcançava o painel, o HA e a ponte | a tabela de endereços nos testes; mutações "navegador:" mortas ✅ `2d9a80e` (6 mutações "bloqueio:") |
  | C2 | ler os pedidos: `Fonte.pedidos()`, a faixa acima dos 4 resumos (só com pedido aberto; a falha aparece alta) | um código sentinela fora de `/`, `/faixa`, `/agora` e do log; o título escapado ✅ `eb74eda` |
  | C3 | agir: `acoes.aprovar`/`recusar` (só um id aberto; a agenda conferida sem login antes; cada falha um texto fixo), `POST /acao/pedido` pela `_guarda`, as réguas de quem executa | executa uma vez; o 2º dá "já usado"; recusar fecha só aquele; sem a ficha, 403 ✅ `87f0c83` |
  | C4 | o front (Aprovar com Desfazer por 5 s, Recusar), os cliques contra o demo, as 5 larguras | 0 problemas na 8771; o JS novo num navegador que tinha o antigo ✅ `5762d1c` (a esfera encolhe com a faixa na tela larga baixa) |
  | C5 | a revisão em duas passadas e os consertos, as mutações, os portões, os docs | CI do SHA `success` |
  | C6 | ao vivo com o dono: um evento de teste, um pedido pelo MCP aprovado e outro recusado | o evento mudou uma vez; a página sem código |

### P5 — os e-mails de hoje que importam, e as finanças
- O Viking lê os e-mails de hoje e traz só os relevantes, em tópicos curtos: uma chamada separada, sem
  tools, com os e-mails no bloco de não confiável (`nao_confiavel.py`) e o resultado como texto escapado;
  quando o dono pede ou 1× por dia, dentro do teto de gasto. O dono diz o que é "relevante" na abertura.
- Saldo e fatura (`financas/tools.py`, só leitura), escondidos até o clique.

### P6 — o controle do PC (Windows-MCP, reativado pelo dono em 2026-12-03)
- Uma sessão própria e uma decisão nova: é acesso total ao Windows, sem isolamento. Entra com uma lista
  fechada de ações, aprovação para o que muda algo e o registro de ações (`registro.acao`).

## Sessão 17 — app 1 (planejada em 2026-09-28)

- **Entrega:** no iPhone (app web instalável), login com passkey/Face ID, chat e lembretes; a
  aprovação numa tela que o modelo nunca vê (D52).
- **Escolhas de arquitetura previstas** (seção 6 de `docs/fontes/pesquisa-roteiro.md`):
  - **O app é um segundo serviço, público,** que fala com o motor fechado da S10 pela conta de
    serviço dele. Toda rota do app começa pela checagem de sessão (skill `seguranca` §1).
  - **Aprovar = assinar um desafio ligado à ação.**
    - O servidor sorteia um desafio de uso único e grava junto o hash dos dados exatos da ação,
      com prazo.
    - O `get()` do WebAuthn exige verificação do usuário.
    - Quem liga a assinatura à ação é o **servidor**: o Face ID só mostra o nome do site, e a
      tela mostra os dados.
    - A extensão `txAuthSimple` foi retirada, e a SPC é só para pagamento.
  - **"Face ID" não é garantido:** com verificação obrigatória, o iPhone aceita o código do
    aparelho no lugar da biometria (https://passkeys.dev/docs/reference/ios/).
    - Aprovar prova que o dono estava com o iPhone desbloqueável, não que usou o rosto.
    - O texto da D52 diz "passkey" por isso.
  - **Não medido:** passkey numa PWA aberta da tela de início, porque não há fonte oficial.
    **Primeiro passo:** medir no iPhone dele. Se falhar, o login abre no Safari.
  - **Front sem build:**
    - htmx 2.0.11 (0BSD, ~17 KB) e JS puro na gravação e no passkey;
    - os arquivos são servidos pelo próprio backend, sem CDN, com `script-src 'self'` na tela de
      aprovação;
    - um framework com build seria manutenção sem ganho para um usuário só.
    - Gatilho: uma tela que o htmx não faça sem JS demais.
  - **A voz só alcança uma lista explícita de tools,** como o "expor à voz" do Home Assistant:
    arquivar, finanças e navegador em conta ficam fora da voz.
- **Libs/repos a reaproveitar:**
  - `webauthn` (py_webauthn, BSD-3, 3.0.1): `py3-none`, com desafio próprio e exigência de UV. Ele
    puxa pyOpenSSL, cuja 26.4 exige cryptography < 51 — anotar junto da D45;
  - `fido2`, da Yubico, como alternativa;
  - as skills `webapp-testing` e `frontend-design` do anthropics/skills, **lidas e copiadas, não
    instaladas**.

## Sessão 18 — app 2 (planejada em 2026-09-28)

- **Entrega:** notificação de lembrete no iPhone; apertar para falar e ouvir a resposta; gráfico
  de volume semanal dos treinos.
- **Escolhas de arquitetura previstas:**
  - **O push no iPhone não é o único aviso.**
    - Só funciona na tela de início, e o pedido tem de sair de um toque
      (https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/).
    - Há relatos de inscrição que some e de entrega que para.
    - Por isso o e-mail do lembrete continua, a inscrição se refaz a cada abertura do app, e uma
      falha de entrega aparece (skill `falha-ruidosa`).
  - **Voz: gravar → `generateContent` com o áudio → TTS,** reaproveitando o laço atual (execução
    automática das tools).
    - A Live API custa a mesma ordem (US$ 0,005 por minuto de entrada e US$ 0,018 de saída) e
      obrigaria a devolver as respostas das tools à mão.
    - Gatilho: a latência medida incomodar.
  - **Formato do áudio:**
    - o Safari 18.4+ grava WebM/Opus, e o Gemini aceita `audio/webm` e `audio/aac`, mas não
      `audio/mp4`;
    - mandar o tipo real (`MediaRecorder.isTypeSupported`);
    - a permissão do microfone não persiste na PWA: esperar um pedido por abertura;
    - reconhecimento de fala do navegador fica fora, porque falha na PWA.
  - **Gráfico com uPlot** (MIT, ~22 KB), servido pelo backend.
- **Libs/repos a reaproveitar:**
  - `pywebpush` 2.5.0 (MPL-2.0) puxa o **`http-ece`, que só tem sdist**, e o `tests/test_lock.py`
    recusa. Adaptar: `py-vapid` mais a cifra da RFC 8291 sobre o cryptography, ou uma exceção
    decidida pelo dono;
  - o `kevinbadi/jev-voice` como referência de voz, sem adotar.

## Sessão 19 — Claude, cérebro e revisor (planejada em 2026-09-28)

- **Entrega:** a segunda opinião do Claude num plano de treino, registrada com o custo; nenhuma
  trava muda por causa dela; um teste garante que nada de e-mail, finanças ou páginas vai para
  ele (D49).
- **Sem pedido à Garmin** (decisão do dono, 2026-09-28): o relógio entra pelo Strava na Sessão 21.
- **Escolhas de arquitetura previstas:**
  - **A entrada do Claude é montada de campos tipados,** nunca do histórico do chat, porque o
    histórico carrega o resultado das tools (e-mail, página, finanças).
    - O teste planta uma frase-sentinela num resultado de e-mail, de finanças e de página, e
      confere que ela nunca chega ao pedido do Claude.
    - Fatos de memória de origem externa ficam fora.
    - Resultado de busca na web também fica fora (termos do Google, S12).
  - **O revisor só anota:** a resposta dele vira texto para o dono, nunca uma chamada de tool nem
    uma mudança de trava.
  - **Custo:** o Sonnet 5 custa ~7× o 3.8 Flash na entrada (US$ 2/10). Sob demanda, com teto no
    `custos.py`, e o Batch (50% mais barato) para o que não tem pressa.
  - **Retenção:** a API guarda até 30 dias e não treina sem permissão
    (https://platform.claude.com/docs/en/manage-claude/api-and-data-retention). Retenção zero só
    por vendas, o que reforça a D49.
- **Libs/repos a reaproveitar:** `anthropic` 1.8.0. Só o `jiter` 0.17.0 seria novo no lock, e ele
  tem wheel cp312/cp313 para Mac Intel e Linux.

## Sessão 20 — auto-diagnóstico (planejada em 2026-09-28)

- **Entrega:** um relatório semanal dos erros do registro, e um rascunho de issue só com campos
  técnicos, criado no repo privado depois do código (D50). O conserto é feito numa sessão com o
  Claude Code, e o código passa pelo dono.
- **Travas:**
  - a issue é montada a partir de uma lista fixa de campos técnicos (classe do erro, módulo,
    trace), nunca do conteúdo;
  - o token só escreve issues daquele repo;
  - o texto da issue é conteúdo não confiável para quem for consertar.
- **Escolhas de arquitetura previstas:**
  - **O "trace" é o tipo da exceção e os quadros (arquivo relativo, linha, função) de
    `src/lifeos`, sem a mensagem da exceção.** A mensagem carrega conteúdo: o título de um evento,
    um assunto de e-mail, o erro do Google com o número do projeto. Do registro, só `operacao`,
    `estado`, `origem` e datas, nunca `parametros`, `resultado` nem `erro`.
  - **O Claude Code que for consertar lê a issue como dado;** a skill `evidencia` vale para ela.
- **Libs/repos a reaproveitar:** o `gh`, já usado, com um token fino que só escreve issues daquele
  repo.

## Sessão 21 — relógio pelo Strava (planejada em 2026-09-28; era "Garmin")

- **Entrega:** uma atividade real do relógio do dono chega ao coach, **pela API oficial do
  Strava**. O relógio (Garmin) sincroniza com o Strava, e o Viking lê de lá.
- **Por que Strava, não Garmin (D54, decisão do dono em 2026-09-28):**
  - o programa de desenvolvedor da Garmin é "only for business use"
    (https://developer.garmin.com/gc-developer-program/program-faq/), e uso pessoal muito
    provavelmente seria recusado;
  - o Strava oficial nasce em "single-player mode", só com a própria conta, com limites de 200
    pedidos por 15 min e 2.000 por dia (https://developers.strava.com/docs/getting-started/).
  - Continua recusada a biblioteca não oficial da Garmin, que usa a senha dele.
- **Primeiro passo:**
  - conferir com o dono que a sincronização Garmin → Strava está ligada na conta dele;
  - ler o acordo de API do Strava inteiro (https://www.strava.com/legal/api), sobretudo o uso com
    IA. A pesquisa só fez uma busca por palavras.
  - Hipótese, não conferida: um treino de musculação pode chegar ao Strava sem as séries e as
    cargas. Medir com uma atividade real dele antes de prometer o que o coach lê dali.
- **Escolhas de arquitetura previstas:**
  - **O webhook é uma rota pública do serviço do app, não do motor,** e confere a assinatura ou o
    token da plataforma na primeira instrução.
  - **A atividade entra pelo mesmo registro de treino da 15,** com a origem gravada.

## Só se o Bosgame voltar (trilha de hardware reativada)

- §10.1: `jev_runner._matar()` não mata a árvore de processos no Windows (só
  `terminate()`/`kill()`, sem `CTRL_BREAK_EVENT`/Job Object). Não vale investir sem o Bosgame
  ativo — ver `AGENTS.md`, "Não sugerir de novo".
- §16: trilha de hardware arquivada — caminho padrão errado em `serial_mcp_bridge.py`
  (`parents[2]` aponta para `archive/windows-mcp`, deveria ser `parents[3]` ou config explícita) e
  docs que afirmam sucesso não comprovado no Bosgame.
- **Pergunta do dono (2026-09-30, na 10b):** "o viking tem api depois que vai pra nuvem? ele pode
  ser chamado num micro controlador dai?". Resposta registrada, sem decisão:
  - sim, o motor é uma API HTTP (`POST /chat`, `GET /lembretes`), mas **fechada para sempre**
    (D47, "duas portas"): só entra quem mostra um token de identidade assinado pelo Google de uma
    conta da lista, hoje só o `viking-cli@`;
  - um ESP32 fala HTTPS, mas para entrar ali precisaria de uma chave de conta de serviço gravada
    no firmware, e isso é proibido (`AGENTS.md`: nunca chave em firmware; D47: nenhuma chave
    baixada);
  - o caminho que cabe no desenho: o dispositivo fala com uma **porta própria**, como o app da
    S17 (um segundo serviço, com uma credencial por aparelho, revogável e limitada ao que o pulso
    faz), e essa porta chama o motor pela conta de serviço dela;
  - decidir quando a trilha voltar: o que o pulso pode pedir (só lembrete? chat por voz?), e se a
    porta é a mesma do app da S17 ou uma só dele.
  - **De novo em 2026-10-06 (depois da 11), sem decisão:** a resposta acima vale (as contas da
    lista agora são três: `cli@`, `maos@`, `agendador@`). Dois fatos novos: um aparelho sem tela
    já é tratado pelo `interativo: false` do `/chat` (o que pede código recusa antes de o código
    nascer; agenda, lembretes e leitura do e-mail funcionam), e dá para testar **hoje** por uma
    **ponte pelo Mac** (ESP32 → serial/Bluetooth → um programa no Mac que usa o cliente do
    `viking chat --nuvem`), sem chave no aparelho, com o Mac ligado: o padrão do
    `archive/wristband-fail-test/`. Turno de ~5–6 s, mais a partida a frio do Cloud Run; só texto.

## Backlog sem sessão marcada

- **Checagem de tipos como portão do CI** (§15.3, adiada pelo dono em 2026-09-28, Sessão 7):
  `uvx mypy==2.3.1 --python-executable .venv/bin/python src` → `Found 67 errors in 15 files
  (checked 41 source files)`. Em 2026-09-29, na abertura da 9: `Found 68 errors in 15 files
  (checked 43 source files)` (o novo é da 8b: `list[Evento]` sem `completa` no MCP). Desde a 9 o
  `mypy` é portão do CI **só nos módulos de dados** (dono, 2026-09-29); o resto segue aqui. 34 são um padrão só em `browser/jev_runner.py` (`**dict` num
  dataclass), 9 são imports do ambiente do Jev e 3 são pacotes do Google sem tipos; nos ~12 que li,
  nenhum defeito real. Para virar portão: consertar os 67, ignorar os imports do ambiente do Jev
  (`_jev_subprocess.py` roda noutro Python) e pôr o `mypy` fixado no CI.

- **Logo do Viking no e-mail** (pedido do dono na abertura da Sessão 8, 2026-09-28: "uma logo
  que podemos fazer pra ele bem depois"). Hoje o e-mail leva só a linha "Escrito pelo Viking
  (Assistente AI)"; uma imagem exige HTML ou anexo, que a D46 deixou de fora.

Com sessão desde 2026-09-28: paginação e séries (8b), notas buscáveis (13), migrations formais
(feitas na 9), RAG (13–14), aprovação fora do terminal (17). Sem sessão: decidir se o Viking é só-checkout
ou pacote instalável de verdade (§9.3); anexos no e-mail; MCP para outros apps na nuvem (fica
local por stdio até existir autenticação); multiusuário (o dono decidiu: só ele); teste preventivo para o caso de uma função virar tool do Gemini e do MCP ao mesmo
tempo (armadilha do future-import) — sem bug real hoje (conferido na Sessão 3), só rede de
segurança para um cenário hipotético. Residuais da Sessão 4: o objetivo, os rótulos/valores
de campos e o histórico de ações ainda vão ao OpenRouter sem redação (ver
`docs/fontes/jev-typesafe.md`, "Egress e redação"); domínio em punycode/IDN: desde a Sessão 8 o host passa por NFKC (largura dupla, pontos e invisíveis viram o domínio de verdade); um domínio sósia em punycode é outro domínio e não é bloqueado;
o clique destrutivo num site não bloqueado (§5.2) foi feito na Sessão 4b; ficou de fora, por
decisão do dono, "publicar em seu nome" (postar, enviar mensagem).

Da Sessão 5 (planejamento, 2026-09-27): aprovação fora do terminal (elicitation do MCP, web) —
hoje `viking aprovar` exige terminal interativo; idempotência automática de criar (devolver o já
criado) cortada: exige reler o Google para não mostrar evento fantasma.

Da Pluggy (vistos no Mac, 2026-09-27, sem conserto agora): "cartão nubank" não achou o cartão,
que o banco chama de "gold" (a docstring já avisa; agrupar contas por conexão resolveria); a
fatura que fechou e ainda não venceu está dentro de "compras sem fatura" — dá para separar pelo
dia de fechamento do mês anterior, como estimativa rotulada; o Gemini não citou a data da
sincronização na resposta de gastos (a regra está no prompt); nomes de conta longos ("Nu
Pagamentos S.A. - Instituição de Pagamento (Conta Pré-paga)").

Da Gmail 2 (vistos no Mac, 2026-09-26, só texto): "vamos arquivar esses e-mails" depois de uma
busca faz o Gemini pedir o remetente de novo; a instrução para um código vivo digitado sem verbo
podia dizer o que aquele código foi (limpeza de quando, quantos e-mails).

## Sessão final — repo privado de novo (criada em 2026-11-21)

- **Quando:** quando o Viking for para o Home Assistant, ou antes, se o dono fizer algo comercial
  (decisão do dono em 2026-11-21, ao tornar o repo público na 14b; D58 revista, item 3).
- **Faz:** `gh repo edit Zbreno11-git/LifeOs --visibility private` (o `gh` 2.45 do VPS não tem
  a flag `--accept-visibility-change-consequences`, que as versões novas pedem; medido em
  2026-11-21 ao tornar público); o `AGENTS.md` volta a dizer que o scanner de segredos
  do GitHub não roda no privado (o gitleaks segue no CI e no hook).
- **Ressalva:** forks e caches de enquanto o repo foi público não voltam.
