# CLAUDE.md

Guia técnico deste repositório: @AGENTS.md

O conteúdo canônico (arquitetura, comandos, armadilhas, segredos) fica em `AGENTS.md`, compartilhado
com o Codex e qualquer outro agente — não duplique nada aqui. Abaixo só o que é específico de
trabalhar neste repo a partir de uma sessão do Claude Code.

## Como o trabalho acontece aqui

**Onde uma sessão roda.** Desde 2026-12-03, a máquina principal é o **PC do dono**, um Windows 11 com o
WSL2 (D74). A placa está nele, e os segredos chegam com a W1b. O Mac deixou de ser usado, e o VPS segue
existindo. O texto logo abaixo descreve o VPS. As seções "Quando a sessão roda no PC" e "Quando a sessão
roda no Mac" dizem o que muda em cada máquina. Antes de seguir uma regra daqui, confira onde você está:
um `uname -r` com `microsoft` é o WSL do PC.

No **VPS**, um Linux sem tela, há uma classe inteira de coisas que **não dá para validar**, só
escrever:

- qualquer chamada ao OpenRouter (a chave do Jev vive no Mac do dono);
- qualquer coisa que toque um Chrome de verdade (o Browser Harness exige um clique humano em "Allow
  remote debugging" na primeira vez, e aqui não há display);
- o fluxo OAuth do Google (Calendar e Gmail).

**Mas o VPS tem o cliente OAuth do Google** (`secrets/google_credentials.json`, e o token da agenda
desde 2026-09-20). Um comando que toca o Google aqui abre o login, e o VS Code do dono abre a aba
no navegador dele: aprovado, age na conta real. Em 2026-09-29 isso mandou um e-mail de verdade e
deixou um token `gmail.modify` no VPS; o dono mandou apagá-lo (o VPS não guarda token do Gmail).
Antes de rodar um `viking …` que fala com o Google, `ls secrets/`, e nada que envie, apague ou
arquive por aqui (`docs/erros.md`, classe 2).

**O `.env` do VPS tem as chaves do Gemini e da Pluggy** (desde 2026-09-26; medido na abertura da
Sessão 10, e o `CLAUDE.md` dizia o contrário). O dono decidiu mantê-las: são a fonte do que a nuvem
vai usar. Nada daqui as usa sem pedido: um `viking chat` ou `viking financas` no VPS gastaria
tokens de verdade e leria o banco de verdade. A da Pluggy alcança PIX: na nuvem ela mora só no
serviço de finanças (D64, Sessão 11d), e o segredo `viking-pluggy` sobe do Mac (os IDs das
conexões só existem lá).

**E o VPS tem o `gcloud` logado com a conta do dono** (desde 2026-09-07, de propósito, para os
projetos dele; o ADC junto). O projeto padrão da configuração é **outro** projeto dele: todo
comando de nuvem do Viking leva `--project` explícito (D47 revista, D58), e nenhum teste constrói
cliente de nuvem sem o emulador.

O ciclo real é: escrever e testar aqui o que é testável (lógica pura, parsing, timeout, mensagens) →
commitar e dar push → o dono faz `git pull` no Mac e roda. **Por isso "terminei" só é verdade depois
do push**: até lá o trabalho não chegou na máquina onde ele roda.

Quando algo precisar de validação ao vivo, monte o comando completo para o dono colar no terminal do
Mac e peça a saída — não presuma o resultado. Vários bugs desta base só apareceram assim.

## Quando a sessão roda no PC (desde 2026-12-03, D74)

O PC é um Windows 11 com o WSL2: Ubuntu 24.04, `networkingMode=mirrored`, com teto de 4 GB. O repo mora
em `~/LifeOs`, no disco Linux, nunca em `/mnt/c`. O Claude Code roda dentro do WSL (o VS Code com a
extensão WSL). A placa e o som ficam do lado do Windows.

- **Os segredos estão no PC desde 2026-12-03** (a W1b, 1ª metade): o `.env`, o `secrets/` e o
  `data/viking.db` vieram do Mac. O banco que o PC tinha antes ficou em `data/viking.db.pc-antes-w1b`.
  - O `gcloud` mora em `~/google-cloud-sdk` (o `~/.bashrc` o põe no PATH), com o login e o ADC do dono e
    **sem projeto padrão**. Não rode `gcloud init` nem `config set project`: todo comando do Viking leva o
    `--project`.
  - **O navegador está no PC desde 2026-12-03 (a W1b, 2ª metade; D80):** o Jev em `~/LifeOs/jev-ultrafast`
    (com o `.env` dele, 600) e um Chrome do Windows com **perfil só do Viking** em `127.0.0.1:9335`.
    `bash scripts/chrome_viking.sh abrir|estado|fechar`; o `fechar` para só os `chrome.exe` desse perfil.
    Com a janela fechada, a tarefa falha em 30 s com "BU_CDP_URL … unreachable": abra-a antes.
  - No PC o `viking browser --doctor` sai com 1 e mostra dois `[FAIL]` esperados (`chrome running`, que
    procura um Chrome no Linux, e a nuvem do harness). O que vale: `daemon alive` e a conexão ativa.
  - Valem as regras da seção do Mac, abaixo: nada de `viking chat`, `gmail`, `financas`, `maos`,
    `backup`, `prova-*` ou outro comando que gaste, envie, apague ou arquive sem o dono pedir, e arquivo
    de segredo nunca se lê.
- **O terminal:** o bash do Ubuntu, sem conda. A venv do `uv` fica em `.venv` (Python 3.12), e é sempre
  `python -m`. O `pyserial` **não** está na `.venv`: o `serial_log.py` e o que fala com a placa rodam pelo
  `~/.platformio/penv/bin/python`.
- **A placa:**
  - Fica na USB do Windows (uma COM, VID `303A`) e é servida em `127.0.0.1:4000` pelo `rfc2217_local.py`
    da pasta `esp32-win` do usuário do Windows. Os comandos estão em `firmware/viking-voz/BRINGUP.md`,
    "No PC".
  - Um cliente por vez. Abrir uma conexão reinicia a placa (o servidor liga RTS/DTR), também sem
    `--reset`.
  - **A tarefa do Agendador que serve a placa no logon (`serve.ps1`) morre quando a placa reinicia:**
    código `0xC000013A`, sem linha no log, 3 vezes em 2026-12-03. Até a W2 consertar, o servidor roda
    direto, de um `powershell.exe` chamado do WSL.
  - O servidor se confere pelos processos do Windows (`Get-CimInstance Win32_Process`, com `rfc2217` na
    linha de comando). Nunca com `nc` na 4000 enquanto uma leitura está aberta.
- **Compilar:**
  - `pio run -e xiao_s3 -j 4`. Sem o `-j`, o PlatformIO abre 16 compilações e o teto de 4 GB mata o
    `cc1plus` (6 `Out of memory` no kernel, 2026-11-30).
  - `env -u ESPTOOL_CFGFILE` em todo `pio` e em todo Python da placa: o `.cfg` é só do servidor.
- **O Mac:**
  - Do WSL, `ssh mac` é recusado (publickey). O `ssh.exe mac`, o OpenSSH do Windows com o agente dele,
    entra.
  - O `ssh.exe` come a entrada padrão do script que o chama: `< /dev/null` em cada chamada.
  - O SSH do macOS não lê o `~/Desktop` ("Operation not permitted", a privacidade do macOS). O que mora lá
    (o repo, os segredos) o dono empacota antes, no terminal do Mac.
  - O `tar` do macOS precisa de `COPYFILE_DISABLE=1`: sem ele, sai um `._*` ao lado de cada arquivo.
- **Do Windows para o WSL:** `wsl -e bash script.sh`. O `wsl -- comando` passa pelo shell e expande o `$`
  duas vezes.
- **O laptop de casa:**
  - `ssh home-server` responde de dentro do WSL, com uma chave do WSL autorizada lá. As regras do laptop,
    na seção do Mac, valem igual.
  - **A Scarlett 2i2 está no PC desde 2026-12-03.** O laptop ficou sem saída de som, e o `aplay` de lá
    sai com 0 numa saída vazia do PulseAudio: a ponte diz `fala: ok` e ninguém ouve.
  - **Desde 2026-12-04 (a W2, D78) a ponte da voz roda no WSL do PC**, na 8765 (desde 2026-12-13 o serviço `viking-casa`
    do `systemd --user`, do `scripts/painel_servicos.sh`: volta sozinha com o WSL, reinicia com `systemctl --user
    restart viking-casa`, nunca mais `kill` + `nohup`; o log em `~/.local/state/viking-casa/ponte.log`), e a placa fala com ela pelo nome curto do PC. A Wi-Fi do Windows
    é privada, com duas regras de entrada só da 8765 e só da rede local (`Viking-ponte-8765` e
    `Viking-ponte-8765-wsl`). A ponte do laptop segue ligada até o C6; ninguém fala com ela.
  - A pasta `~/.config/viking-casa/` do PC é da ponte: só `stat`, como a do laptop.
- **O som no WSL:** sai pelo PulseAudio do WSLg (`/mnt/wslg/PulseServer`). O `pulseaudio-utils` (`paplay`,
  `pactl`) foi instalado pelo dono em 2026-12-03; o `aplay` não está instalado.
- **Um agente só no clone desde 2026-12-12** (D84; o `handoff.md` diz). Antes, e se um segundo voltar,
  dois agentes no mesmo clone, o do painel e o da placa e da voz (desde 2026-12-03):
  - o `handoff.md` da raiz diz quem toca o quê;
  - commit só dos próprios arquivos, nomeados um a um;
  - nunca `git add -A`, `stash`, `checkout --` nem `reset --hard`.
- O nome do usuário do Windows e os caminhos `C:\Users\…` não vão para o repo: escreva `<dono>`.

## Quando a sessão roda no Mac (desde 2026-11-22; parado desde 2026-12-03)

Para o hardware da H1 o dono passou a abrir o Claude Code também no Mac (o repo em
`~/Desktop/LifeOs`): lá a XIAO está na USB e o laptop de casa se alcança pelo túnel do Mac. O
quadro muda, e o que está acima sobre o VPS vale para o VPS:

- **No Mac moram os segredos de verdade:** o `.env` (Gemini; Pluggy, que alcança PIX), o
  `secrets/` (os tokens do Gmail, da agenda e do Drive), o `.env` do clone do Jev (OpenRouter) e o
  `gcloud` com a conta do dono. Nada de `viking chat`, `gmail`, `financas`, `maos`, `backup`,
  `prova-*` ou outro comando que gaste, envie, apague ou arquive sem o dono pedir; arquivo de
  segredo nunca se lê (`grep -o '^[A-Z_]*=' .env` confere os nomes).
- **O que fica no VPS:** o `deploy` e os passos de infraestrutura de `scripts/nuvem.py` (precisam
  do faturamento, do orçamento e do fuso, que só o `.env` do VPS tem). No Mac rodam os
  subcomandos que pedem só o projeto: `segredo`, `casa-chave`, `casa-cortar` e `casa-religar`.
  Todo `gcloud` com o `--project` do Viking (o `_gcloud` põe; o projeto padrão é outro do dono).
- **A rede do Mac depende de onde ele está.** Em 2026-11-22 é a Wi-Fi de casa do dono, sem
  inspeção TLS (o `uv sync` passou sem certificado extra), a mesma do laptop de casa. Numa rede
  corporativa (inspeção TLS, Tailscale bloqueado, como antes), se o `uv` ou o `pio` recusarem
  certificado, use o pacote do Keychain que o `~/esp32-mac/setup.sh` monta (`macos-ca.pem`, por
  `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE`). Não proponha contornar mais nada.
- **A placa:** `firmware/viking-voz/BRINGUP.md` ("No Mac") e a skill `esp32-development`: o boot log
  antes de gravar, uma camada por vez, nunca apagar a flash de primeira, "funcionou" só visto no
  serial, um cliente por vez na porta.
- **O laptop de casa** (Debian 13, 4 GB de RAM, o HA e o ESPHome em Docker com `network_mode:
  host`): **não há túnel**, é SSH direto pela rede de casa (o alias `home-server` do
  `~/.ssh/config` do Mac, por chave, `BatchMode` funciona), então só com o Mac na mesma Wi-Fi. O
  `sudo` lá pede senha: o dono roda, com o ok dele. Nenhum túnel ou encaminhamento aponta para a
  porta 8765 da ponte (ela é só da rede de casa). Os IPs da rede de casa nunca vão para o repo. O
  alto-falante do laptop está danificado: o som sai pela Scarlett 2i2 do dono no USB (o
  `~/.asoundrc` de lá faz dela o padrão do ALSA; sem ela, a voz erra com 3 piscadas). O laptop não
  tem Bluetooth.
- **A memória do Claude no VPS não viaja:** o que importa dela está neste arquivo, no `AGENTS.md`
  e no bloco do `PROGRESSO.md`.

## Ao propor comandos para o dono rodar

No PC, o terminal é o bash do Ubuntu no WSL, sem conda; o que roda do lado do Windows vai num
PowerShell, e o comando diz qual (de administrador ou não). No Mac, ele usa zsh, com conda base ativo
junto do venv. Consequências práticas estão em
`AGENTS.md` ("Armadilhas já pagas"): sem comentário `#` na mesma linha do comando, instalar com
`uv sync --locked --extra dev`, testar com `python -m pytest` (e `uv pip`, não `python -m pip`, para
mexer na venv), e nunca mandar imprimir arquivo de segredo.

## Skills do projeto (`.claude/skills/`)

O `README.md` de lá diz quando usar cada uma. As que valem sempre aqui:

- **`software-build`** ao abrir, planejar e fechar uma sessão de `sessoes.md`. O formato do plano
  está em `referencia/plano-de-sessao.md`, e a revisão em duas passadas em `referencia/revisao.md`.
- **`pre-compact`** assim que o dono avisar de um `/compact`, de uma conversa nova ou de parar por
  hoje: fechar a etapa num ponto seguro, atualizar o bloco de `PROGRESSO.md`, commit e push, e
  entregar o prompt pós-compact. Logo **depois** de um compact vale a seção "Depois do compact":
  ler e conferir antes de executar qualquer coisa. O dono usa isso muito.
- **`evidencia`** e **`testes-que-provam`** antes de escrever um número ou dizer "testado".

## Memória entre sessões

Há memória na pasta do projeto do Claude de cada máquina: no VPS,
`/root/.claude/projects/-root-LifeOs/memory/`; no PC, a do WSL, copiada do Mac na W1. Ela guarda preferências de trabalho do dono
(fluxo de entrega, estilo de resumo, decisões de produto do Viking). Vale reler antes de assumir
como ele prefere trabalhar — ela existe justamente porque este repo atravessa várias sessões.
