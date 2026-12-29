#!/usr/bin/env bash
# ============================================================
# Manage the OpenCode web server.
# ------------------------------------------------------------
# The foreground server prints a password at startup. Capture it for
# the launcher because unauthenticated API requests return HTTP 401.
#
# The /health route returns the web UI. Wait for the password in the log
# instead of treating a successful HTML response as proof of readiness.
# ============================================================
set -uo pipefail

STATE=/tmp/opencode-serve
PORT_DEFAULT=4096

export PATH="$HOME/.opencode/bin:$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"

say()  { printf '  %s\n' "$*"; }
aviso() { printf '  ⚠ %s\n' "$*"; }
error() { printf '  ❌ %s\n' "$*" >&2; }

usage() {
  cat >&2 <<'EOF'
uso: opencode-serve.sh start <proyecto> [puerto]
     opencode-serve.sh stop  [puerto]
     opencode-serve.sh status [puerto]
EOF
  exit 2
}

# Separate state by port so multiple projects can run concurrently.
estado_de() { printf '%s/%s.pid' "$STATE" "$1"; }
log_de()    { printf '%s/%s.log' "$STATE" "$1"; }

vivo() {
  local pf; pf=$(estado_de "$1")
  [ -f "$pf" ] || return 1
  local pid; pid=$(cat "$pf" 2>/dev/null)
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null
}

cmd_start() {
  local proyecto="${1:-}" port="${2:-$PORT_DEFAULT}"
  [ -n "$proyecto" ] || usage
  [ -d "$proyecto" ] || { error "el proyecto no existe: $proyecto"; exit 1; }

  mkdir -p "$STATE"
  local log; log=$(log_de "$port")

  if vivo "$port"; then
    say "ya hay un servidor en el $port (pid $(cat "$(estado_de "$port")"))."
    say "usa  make stop  o cambia de puerto con  OPENCODE_PORT=."
    return 0
  fi

  # Leave an unrelated process on this port alone.
  if ss -ltn 2>/dev/null | grep -qE "[:.]$port[[:space:]]"; then
    error "el puerto $port ya está ocupado por otro proceso."
    error "prueba con  OPENCODE_PORT=4097 make opencode-web PROJECT=$proyecto"
    return 1
  fi

  # The serve command selects the project from its working directory.
  ( cd "$proyecto" && exec opencode serve --hostname 127.0.0.1 --port "$port" ) \
    >"$log" 2>&1 &
  local pid=$!
  echo "$pid" >"$(estado_de "$port")"

  # Wait for the startup message instead of relying on a fixed delay.
  local pass="" i
  for i in $(seq 1 25); do
    sleep 1
    pass=$(grep -oP 'server password \K\S+' "$log" 2>/dev/null)
    [ -n "$pass" ] && break
    vivo "$port" || break
  done

  echo ""
  say "⚡ opencode serve sobre $proyecto"
  echo ""

  if [ -n "$pass" ]; then
    say "   URL:         http://localhost:$port"
    say "   contraseña:  $pass"
    say ""
    say "   La web la pide al abrir. Es de un solo uso por sesión y el"
    say "   servidor la imprime porque cualquier proceso de tu usuario"
    say "   podría hablar con él; no la guardes en ningún sitio."
  elif vivo "$port"; then
    aviso "el servidor está vivo pero el log no tiene contraseña aún."
    aviso "mira el log:  tail -n 20 $log"
  else
    error "el servidor no arrancó. Log:"
    tail -n 15 "$log" | sed 's/^/      /'
    rm -f "$(estado_de "$port")"
    return 1
  fi
  echo ""
  say "   log:   tail -f $log"
  say "   parar: make stop  (o  bash $0 stop $port)"
}

cmd_stop() {
  local port="${1:-$PORT_DEFAULT}"
  local pf; pf=$(estado_de "$port")

  if ! vivo "$port"; then
    say "nada escuchando en el $port que sea nuestro."
    rm -f "$pf"
    return 0
  fi

  local pid; pid=$(cat "$pf")
  kill "$pid" 2>/dev/null
  # Wait for termination before clearing state so immediate restarts work.
  local i
  for i in $(seq 1 10); do
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.3
  done
  kill -9 "$pid" 2>/dev/null
  rm -f "$pf"
  say "servidor del $port detenido (pid $pid)."
}

cmd_status() {
  local port="${1:-$PORT_DEFAULT}"
  local log; log=$(log_de "$port")

  if vivo "$port"; then
    say "opencode serve  EN MARCA  puerto $port  pid $(cat "$(estado_de "$port")")"
    local pass; pass=$(grep -oP 'server password \K\S+' "$log" 2>/dev/null)
    [ -n "$pass" ] && say "                contraseña en $log"
  else
    say "opencode serve  parado    puerto $port"
  fi
}

case "${1:-}" in
  start)  shift; cmd_start  "$@" ;;
  stop)   shift; cmd_stop   "$@" ;;
  status) shift; cmd_status "$@" ;;
  *)      usage ;;
esac
