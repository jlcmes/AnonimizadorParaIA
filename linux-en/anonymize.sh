#!/usr/bin/env bash
# Generated from linux/anonimizar.sh by herramientas/crear_instaladores_en.py - do not edit
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
export ANONIMIZADOR_IDIOMA=en
SRC="$DIR"; [ -f "$SRC/anonimizar_aules.py" ] || SRC="$(cd "$DIR/../src" 2>/dev/null && pwd)"
pausa() { echo; read -rp "Press Enter to close..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] The program environment was not found. First run:  bash install.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Drag the Moodle submissions ZIP onto this icon,"
  echo " or right-click the ZIP > Open with > Anonymize submissions."
  pausa; exit 0
fi
for f in "$@"; do
  echo
  echo "=================================================="
  echo " Processing: $(basename "$f")"
  echo "=================================================="
  "$PY" "$SRC/anonimizar_aules.py" "$f"
done
pausa
