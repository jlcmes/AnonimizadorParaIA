#!/usr/bin/env bash
# Anonimizador para Moodle v1.3 (en pruebas) - lanzador para Linux
DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
PY="$DIR/.venv/bin/python"
export ANONIMIZADOR_IDIOMA=es
SRC="$DIR"; [ -f "$SRC/anonimizar_aules.py" ] || SRC="$(cd "$DIR/../src" 2>/dev/null && pwd)"
pausa() { echo; read -rp "Pulsa Intro para cerrar..." _ || true; }

if [ ! -x "$PY" ]; then
  echo "[X] No encuentro el entorno del programa. Ejecuta primero:  bash instalar.sh"
  pausa; exit 1
fi
if [ $# -eq 0 ]; then
  echo
  echo " Arrastra el ZIP de entregas de Moodle encima de este icono,"
  echo " o haz clic derecho en el ZIP > Abrir con > Anonimizar Moodle."
  pausa; exit 0
fi
for f in "$@"; do
  echo
  echo "=================================================="
  echo " Procesando: $(basename "$f")"
  echo "=================================================="
  "$PY" "$SRC/anonimizar_aules.py" "$f"
done
pausa
