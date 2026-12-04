#!/usr/bin/env bash
# O Chrome do Viking no PC (W1b, D80): o Chrome do Windows com um perfil SÓ do Viking e a porta de
# depuração fixa em 127.0.0.1, que o WSL alcança pelo modo espelhado. O Jev o dirige por
# BU_CDP_URL=http://127.0.0.1:9335 (no .env do Viking).
#
#   bash scripts/chrome_viking.sh abrir    abre a janela (ou diz que já está aberta)
#   bash scripts/chrome_viking.sh estado   a versão que responde na porta e quantos processos do perfil
#   bash scripts/chrome_viking.sh fechar   fecha SÓ os chrome.exe deste perfil, nunca o Chrome do dono
#
# Por que um perfil próprio: desde o Chrome 136 a porta de depuração não vale no perfil padrão, e quem
# alcança a porta manda no perfil inteiro. Aqui só entram os logins que o dono fizer nesta janela.
# O perfil mora em %LOCALAPPDATA%\viking-chrome (a pasta do usuário do Windows; nada em C:\Windows\Temp).
# O caminho se resolve na hora, do lado do Windows, e nunca é impresso (o repo é público).
set -euo pipefail

PORTA="${VIKING_CHROME_PORTA:-9335}"
case "$PORTA" in
  '' | *[!0-9]*) echo "VIKING_CHROME_PORTA tem de ser um número" >&2; exit 2 ;;
esac

janela() { # roda um trecho de PowerShell (codificado: nenhuma aspa se perde no caminho), sem \r na saída
  local trecho="\$ProgressPreference='SilentlyContinue'; ${1//__PORTA__/$PORTA}"
  powershell.exe -NoProfile -NonInteractive -EncodedCommand \
    "$(printf '%s' "$trecho" | iconv -f UTF-8 -t UTF-16LE | base64 -w0)" < /dev/null | tr -d '\r'
}

responde() { # a versão do Chrome que atende na porta, ou nada
  curl -s --max-time 2 "http://127.0.0.1:${PORTA}/json/version" 2> /dev/null \
    | grep -o '"Browser": *"[^"]*"' | cut -d'"' -f4 || true
}

# Os chrome.exe deste perfil, e só eles: o Chrome do dono não tem este --user-data-dir.
read -r -d '' DO_PERFIL << 'FIM' || true
function DoPerfil {
  Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" |
    Where-Object { $_.CommandLine -like '*--user-data-dir=*viking-chrome*' }
}
FIM

read -r -d '' ABRIR << 'FIM' || true
$perfil = Join-Path $env:LOCALAPPDATA 'viking-chrome'
$chrome = @(
  (Join-Path $env:ProgramFiles 'Google\Chrome\Application\chrome.exe'),
  (Join-Path ${env:ProgramFiles(x86)} 'Google\Chrome\Application\chrome.exe'),
  (Join-Path $env:LOCALAPPDATA 'Google\Chrome\Application\chrome.exe')
) | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $chrome) { 'sem-chrome'; exit 3 }
Start-Process -FilePath $chrome -ArgumentList @(
  '--remote-debugging-port=__PORTA__',
  ('--user-data-dir="' + $perfil + '"'),
  '--no-first-run',
  '--no-default-browser-check',
  'about:blank'
)
'pedido'
FIM

read -r -d '' FECHAR << 'FIM' || true
$todos = @(DoPerfil)
$todos | Where-Object { $_.CommandLine -notlike '*--type=*' } | ForEach-Object {
  $p = Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue
  if ($p) { [void]$p.CloseMainWindow() }
}
Start-Sleep -Seconds 4
@(DoPerfil) | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
'fechados: ' + $todos.Count
FIM

case "${1:-}" in
  abrir)
    if [ -n "$(responde)" ]; then
      echo "já está aberto: $(responde) em 127.0.0.1:${PORTA}"
      exit 0
    fi
    if janela "$ABRIR" | grep -q 'sem-chrome'; then
      echo "não achei o chrome.exe no Windows" >&2
      exit 3
    fi
    for _ in 1 2 3 4 5 6 7 8 9 10; do
      [ -n "$(responde)" ] && break
      sleep 1
    done
    if [ -z "$(responde)" ]; then
      echo "o Chrome abriu, mas 127.0.0.1:${PORTA} não respondeu em 10 s" >&2
      exit 1
    fi
    echo "aberto: $(responde) em 127.0.0.1:${PORTA}, no perfil do Viking"
    ;;
  estado)
    versao="$(responde)"
    quantos="$(janela "$DO_PERFIL
@(DoPerfil).Count")"
    echo "porta ${PORTA}: ${versao:-não responde} · processos do perfil do Viking: ${quantos:-?}"
    [ -n "$versao" ]
    ;;
  fechar)
    janela "$DO_PERFIL
$FECHAR"
    ;;
  *)
    echo "uso: bash scripts/chrome_viking.sh abrir|estado|fechar" >&2
    exit 2
    ;;
esac
