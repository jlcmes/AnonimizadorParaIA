#!/usr/bin/env bash
# Preparar notas v0.2 (en pruebas) - lanzador para Linux
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
pausa() { echo; read -rp "Pulsa Intro para cerrar..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] No encuentro el entorno del programa. Ejecuta primero:  bash instalar.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Arrastra encima, a la vez, el archivo de notas que te dio la IA"
  echo " y, si quieres, la hoja de calificaciones descargada de Aules."
  pausa; exit 0
fi
"$PY" "$DIR/preparar_notas.py" "$@"
pausa
