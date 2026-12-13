#!/usr/bin/env bash
# O painel do Viking (D77, D81), o caminho até o HA e a ponte da voz voltam sozinhos quando o WSL do
# PC liga de novo. Três unidades `systemd --user` (o WSL do PC tem `[boot] systemd=true`):
#
#   viking-ha-tunel   o SSH `-L 127.0.0.1:8124:127.0.0.1:8123 home-server`: o HA do laptop de casa,
#                     só em 127.0.0.1, sem o token viajar em claro na Wi-Fi. É UM túnel para os dois
#                     usos: o painel e a ponte da voz no PC (W2, D82) leem o HA por ele.
#   viking-painel     o `viking painel` em 127.0.0.1:8770 (o log em ~/viking-painel/painel.log)
#   viking-casa       a ponte da voz, o `viking casa` na 8765 (o log em
#                     ~/.local/state/viking-casa/ponte.log; desde 2026-12-13, antes um `nohup`).
#                     O `powershell.exe` (o som e a vigia do Windows) no PATH, e o Tasker pelo interop.
#
#   bash scripts/painel_servicos.sh instalar   escreve as unidades, liga e sobe
#   bash scripts/painel_servicos.sh escrever   só escreve as unidades (sem systemctl; o teste usa)
#   bash scripts/painel_servicos.sh estado     se cada uma está ativa e se a porta responde
#   bash scripts/painel_servicos.sh tirar      para, desliga e apaga as unidades
#
# Antes do 1º `instalar` com a ponte: pare o `nohup` dela pelo PID (a 8765 ocupada faria o serviço
# tentar de 5 em 5 s até ela sair).
#
# Nenhum segredo aqui: o endereço do laptop é o apelido `home-server` do ~/.ssh/config, o token
# do HA mora no `painel.json` (700/600), que só o painel lê, e o da ponte na pasta dela. O WSL desliga quando o Windows desliga
# ou fica sem terminal: as unidades sobem de novo na próxima vez que ele ligar (o "linger" faz isso
# sem precisar abrir um terminal antes, quando o `loginctl enable-linger` foi aceito).
set -euo pipefail

PASTA="$HOME/.config/systemd/user"
UNIDADES=(viking-ha-tunel viking-painel viking-casa)

escrever() {
  mkdir -p "$PASTA" "$HOME/viking-painel" "$HOME/.local/state/viking-casa"
  cat > "$PASTA/viking-ha-tunel.service" << 'FIM'
[Unit]
Description=Viking: o HA do laptop de casa em 127.0.0.1:8124 (SSH)
After=network-online.target
StartLimitIntervalSec=0

[Service]
ExecStart=/usr/bin/ssh -N -o BatchMode=yes -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 -L 127.0.0.1:8124:127.0.0.1:8123 home-server
Restart=always
RestartSec=10

[Install]
WantedBy=default.target
FIM
  cat > "$PASTA/viking-painel.service" << 'FIM'
[Unit]
Description=Viking: o painel em 127.0.0.1:8770
After=network-online.target viking-ha-tunel.service

[Service]
WorkingDirectory=%h/LifeOs
Environment=PATH=%h/google-cloud-sdk/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=%h/LifeOs/.venv/bin/viking painel
StandardOutput=append:%h/viking-painel/painel.log
StandardError=append:%h/viking-painel/painel.log
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
FIM
  cat > "$PASTA/viking-casa.service" << 'FIM'
[Unit]
Description=Viking: a ponte da voz na 8765
After=network-online.target viking-ha-tunel.service

[Service]
WorkingDirectory=%h/LifeOs
Environment=PATH=%h/google-cloud-sdk/bin:/usr/local/bin:/usr/bin:/bin:/mnt/c/WINDOWS/System32/WindowsPowerShell/v1.0
Environment=PULSE_SERVER=unix:/mnt/wslg/PulseServer
ExecStart=%h/LifeOs/.venv/bin/viking casa
StandardOutput=append:%h/.local/state/viking-casa/ponte.log
StandardError=append:%h/.local/state/viking-casa/ponte.log
Restart=on-failure
RestartSec=5

[Install]
WantedBy=default.target
FIM
}

case "${1:-}" in
  instalar)
    escrever
    systemctl --user daemon-reload
    systemctl --user enable --now "${UNIDADES[@]}"
    loginctl enable-linger "$USER" 2> /dev/null \
      || echo "o linger não foi aceito: as unidades sobem quando um terminal do WSL abrir"
    ;;
  escrever)
    escrever
    ;;
  estado)
    for u in "${UNIDADES[@]}"; do
      printf '%-16s %s\n' "$u" "$(systemctl --user is-active "$u" 2> /dev/null || true)"
    done
    printf '%-16s %s\n' "linger" "$(loginctl show-user "$USER" -p Linger --value 2> /dev/null || echo '?')"
    printf '%-16s %s\n' "8124" "$(ss -ltnH 'sport = :8124' | grep -q . && echo escuta || echo fechada)"
    printf '%-16s %s\n' "8765" "$(ss -ltnH 'sport = :8765' | grep -q . && echo escuta || echo fechada)"
    printf '%-16s %s\n' "8770" \
      "$(curl -m 3 -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8770/agora || echo fora)"
    ;;
  tirar)
    systemctl --user disable --now "${UNIDADES[@]}" || true
    for u in "${UNIDADES[@]}"; do rm -f "$PASTA/$u.service"; done
    systemctl --user daemon-reload
    ;;
  *)
    echo "uso: bash scripts/painel_servicos.sh instalar|escrever|estado|tirar" >&2
    exit 2
    ;;
esac
