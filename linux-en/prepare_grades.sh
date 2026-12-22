#!/usr/bin/env bash
# Generated from linux/preparar_notas.sh by herramientas/crear_instaladores_en.py - do not edit
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
export ANONIMIZADOR_IDIOMA=en
SRC="$DIR"; [ -f "$SRC/preparar_notas.py" ] || SRC="$(cd "$DIR/../src" 2>/dev/null && pwd)"
pausa() { echo; read -rp "Press Enter to close..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] The program environment was not found. First run:  bash install.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Drag onto this icon, together, the grades file from the AI"
  echo " and, if you like, the grading worksheet downloaded from Moodle."
  pausa; exit 0
fi
"$PY" "$SRC/preparar_notas.py" "$@"
pausa
