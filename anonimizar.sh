#!/usr/bin/env bash
# Anonimizador de Aules v0.3 (en pruebas) - lanzador para Linux
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
pausa() { echo; read -rp "Pulsa Intro para cerrar..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] No encuentro el entorno del programa. Ejecuta primero:  bash instalar.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Arrastra el ZIP de entregas de Aules encima de este icono,"
  echo " o haz clic derecho en el ZIP > Abrir con > Anonimizar Aules."
  pausa; exit 0
fi
for f in "$@"; do
  echo
  echo "=================================================="
  echo " Procesando: $(basename "$f")"
  echo "=================================================="
  "$PY" "$DIR/anonimizar_aules.py" "$f"
done
pausa
