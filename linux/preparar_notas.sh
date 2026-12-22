#!/usr/bin/env bash
# Preparar notas v1.3 (en pruebas) - lanzador para Linux
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
export ANONIMIZADOR_IDIOMA=es
SRC="$DIR"; [ -f "$SRC/preparar_notas.py" ] || SRC="$(cd "$DIR/../src" 2>/dev/null && pwd)"
pausa() { echo; read -rp "Pulsa Intro para cerrar..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] No encuentro el entorno del programa. Ejecuta primero:  bash instalar.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Arrastra encima, a la vez, el archivo de notas que te dio la IA"
  echo " y, si quieres, la hoja de calificaciones descargada de Moodle."
  pausa; exit 0
fi
"$PY" "$SRC/preparar_notas.py" "$@"
pausa
