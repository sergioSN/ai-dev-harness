#!/usr/bin/env bash
#
# openchamber-desktop-wsl.sh
# ============================================================
# Generate and run the Windows launcher against an external WSL server.
#
# Usage
#   make openchamber-desktop                 # Generate, install and launch.
#   make openchamber-desktop OPENCHAMBER_DESKTOP_PORT=4000
#   OPENCHAMBER_PROJECT_DIR=/ruta/al/proyecto ./openchamber-desktop-wsl.sh
#
# The current directory is the default project. The Makefile can override
# it with OPENCHAMBER_PROJECT_DIR.
#
# Requires OpenChamber Web in WSL and OpenChamber Desktop on Windows.
# ============================================================
set -euo pipefail

PORT="${OPENCHAMBER_DESKTOP_PORT:-3001}"
DISTRO="${WSL_DISTRO_NAME:-Ubuntu}"
if [ -z "$DISTRO" ]; then
  DISTRO="$(wsl.exe -l -q 2>/dev/null | tr -d '\0' | grep -iv "Windows" | grep -v '^[[:space:]]*$' | head -n1 | tr -d '[:space:]')"
fi
[ -z "$DISTRO" ] && DISTRO="Ubuntu"
PROJECT_DIR="${OPENCHAMBER_PROJECT_DIR:-$(pwd)}"
if [ ! -d "$PROJECT_DIR" ]; then
  echo "El proyecto no existe: $PROJECT_DIR" >&2
  echo "Indica uno válido con OPENCHAMBER_PROJECT_DIR=... o PROJECT=..." >&2
  exit 1
fi

WIN_PROFILE_RAW="$(cmd.exe /d /s /c "echo %USERPROFILE%" 2>/dev/null | tr -d '\0\r' | grep -E '^[A-Za-z]:\\' | head -n1 || true)"
if [ -z "$WIN_PROFILE_RAW" ]; then
  echo "No se pudo detectar %USERPROFILE% de Windows." >&2
  exit 1
fi
WIN_PROFILE="$(echo "$WIN_PROFILE_RAW" | sed 's/\\$//')"
WIN_DRIVE="$(echo "$WIN_PROFILE" | cut -c1 | tr 'A-Z' 'a-z')"
WIN_HOME="/mnt/${WIN_DRIVE}$(echo "$WIN_PROFILE" | sed 's#^[A-Za-z]:##' | tr '\\' '/')"
BIN_DIR="${WIN_HOME}/.local/bin"
BAT_NIX="${BIN_DIR}/openchamber-desktop-wsl.bat"
BAT_WIN="${WIN_PROFILE}\\.local\\bin\\openchamber-desktop-wsl.bat"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="${SCRIPT_DIR}/openchamber-desktop-wsl.bat"

if [ ! -f "$TEMPLATE" ]; then
  echo "No se encontro la plantilla: $TEMPLATE" >&2
  exit 1
fi

# Run the update check here so project launchers also use it. Failures
# must not prevent startup. Set SKIP_UPGRADE=1 to skip the check.
if [ "${SKIP_UPGRADE:-0}" != "1" ] && [ -f "${SCRIPT_DIR}/upgrade.sh" ]; then
  bash "${SCRIPT_DIR}/upgrade.sh" || true
fi

mkdir -p "$BIN_DIR"
# Normalize before substitution and restore CRLF for the entire batch file.
tr -d '\r' < "$TEMPLATE" \
  | sed -e "s#^set DISTRO=.*#set DISTRO=${DISTRO}#" \
         -e "s#^set PROJECT_DIR=.*#set PROJECT_DIR=${PROJECT_DIR}#" \
         -e "s#^set OPENCHAMBER_PORT=.*#set OPENCHAMBER_PORT=${PORT}#" \
  | sed 's/$/\r/' > "$BAT_NIX"

echo "⚡ Lanzador instalado: ${BAT_WIN}"
echo "   Server de WSL en el puerto ${PORT} (proyecto: ${PROJECT_DIR})"
echo ""
echo "⚡ Abriendo OpenChamber Desktop (modo WSL)..."
echo "   Al cerrar la Desktop, el .bat detiene el server de WSL."
echo ""
# Switch to a Windows directory because cmd.exe cannot use a UNC working directory.
( cd "$WIN_HOME" && cmd.exe /c start "" "$BAT_WIN" )
