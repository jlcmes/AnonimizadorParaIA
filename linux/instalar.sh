#!/usr/bin/env bash
# Instalador del Anonimizador para Moodle v1.3 (en pruebas) para LliureX
# (y otras distribuciones basadas en Ubuntu/Debian).
# Uso: abre una terminal en esta carpeta y escribe:   bash instalar.sh

# Si se lanza con "sh instalar.sh", se vuelve a ejecutar con bash
if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -u
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR" || exit 1
VENV="$DIR/.venv"

pausa() { echo; read -rp "Pulsa Intro para cerrar..." _ || true; }
fallo() { echo; echo "[X] $*"; pausa; exit 1; }

# Ejecuta con privilegios de administrador solo si hace falta
como_admin() {
  if [ "$(id -u)" -eq 0 ]; then "$@"
  elif command -v sudo >/dev/null 2>&1; then sudo "$@"
  else return 1
  fi
}

echo "=================================================="
echo "   INSTALADOR DEL ANONIMIZADOR PARA MOODLE v1.3"
echo "   (en pruebas) - LliureX / Ubuntu / Debian"
echo "=================================================="
echo

# ---------- 1. Python 3.9 o superior ----------
echo "[1/4] Buscando Python 3..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "      No está instalado. Se instalará (te pedirá tu contraseña)."
  como_admin apt-get update -qq && como_admin apt-get install -y python3 \
    || fallo "No se pudo instalar Python 3. Pide ayuda al coordinador TIC."
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || fallo "Tu Python es demasiado antiguo (hace falta 3.9 o superior)."
echo "      Encontrado: $(python3 --version)"

# ---------- 2. Entorno propio del programa ----------
echo
echo "[2/4] Preparando el entorno del programa (carpeta .venv)..."
crear_venv() { rm -rf "$VENV"; python3 -m venv "$VENV" >/dev/null 2>&1 && [ -x "$VENV/bin/pip" ]; }
if ! crear_venv; then
  PYV="$(python3 -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")')"
  echo "      Falta el paquete python3-venv. Se instalará (te pedirá tu contraseña)."
  como_admin apt-get update -qq
  como_admin apt-get install -y python3-venv || true
  como_admin apt-get install -y "python${PYV}-venv" >/dev/null 2>&1 || true
  crear_venv || fallo "No se pudo crear el entorno. Ejecuta: sudo apt install python3-venv  y repite."
fi
echo "      Entorno creado."

# ---------- 3. Componentes ----------
echo
echo "[3/4] Instalando componentes (Word, LibreOffice, PDF, PowerPoint, Excel y OCR)..."
echo "      Son unos 300 MB: puede tardar varios minutos."
"$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q pip \
  && "$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q pypandoc_binary pymupdf4llm python-pptx openpyxl \
  || fallo "Falló la instalación de componentes. Comprueba la conexión a internet y repite."
# El OCR va aparte: si no hay versión para este Python, el resto funciona igual
"$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q rapidocr onnxruntime \
  || echo "      [!] No se pudo instalar el OCR: no se leerán imágenes ni PDF escaneados (el resto funciona)."
echo "      Componentes instalados."

# Descompresor para entregas en .rar / .7z (opcional)
if ! command -v bsdtar >/dev/null 2>&1 && ! command -v 7z >/dev/null 2>&1 \
   && ! command -v unrar >/dev/null 2>&1 && ! command -v unar >/dev/null 2>&1; then
  echo "      Instalando el descompresor para entregas en RAR y 7z (te pedirá tu contraseña)..."
  como_admin apt-get install -y libarchive-tools >/dev/null 2>&1 \
    && echo "      Descompresor instalado." \
    || echo "      [!] No se pudo instalar. Los RAR no se abrirán (el resto funciona)."
fi

# ---------- 4. Lanzadores ----------
echo
echo "[4/4] Creando los lanzadores..."
chmod +x "$DIR/anonimizar.sh" "$DIR/preparar_notas.sh" "$DIR/instalar.sh" 2>/dev/null

APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"

escribir_lanzador() {   # $1 archivo  $2 nombre  $3 script  $4 icono  $5 tipos MIME  $6 descripción
  cat > "$1" <<DESKTOP
[Desktop Entry]
Type=Application
Version=1.0
Name=$2
Comment=$6
Exec="$DIR/$3" %F
Icon=$4
Terminal=true
MimeType=$5
Categories=Education;Utility;
DESKTOP
  chmod +x "$1"
}

rm -f "$APPS/anonimizar-aules.desktop"                          # nombre del icono hasta la v1.2
escribir_lanzador "$APPS/anonimizar-moodle.desktop" "Anonimizar Moodle" "anonimizar.sh" \
  "document-encrypt" "application/zip;application/x-zip-compressed;" \
  "Anonimiza el ZIP de entregas de Moodle"
escribir_lanzador "$APPS/preparar-notas.desktop" "Preparar notas" "preparar_notas.sh" \
  "x-office-spreadsheet" "text/csv;text/markdown;text/plain;" \
  "Pone los nombres a las notas de la IA y rellena la hoja de Moodle"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" >/dev/null 2>&1

# Copia en el Escritorio (Plasma de LliureX, GNOME, etc.)
ESCRITORIO="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
if [ -z "$ESCRITORIO" ] || [ "$ESCRITORIO" = "$HOME" ]; then
  for d in "$HOME/Escriptori" "$HOME/Escritorio" "$HOME/Desktop"; do [ -d "$d" ] && ESCRITORIO="$d" && break; done
fi
if [ -n "$ESCRITORIO" ] && [ -d "$ESCRITORIO" ] && [ "$ESCRITORIO" != "$HOME" ]; then
  rm -f "$ESCRITORIO/anonimizar-aules.desktop"
  for f in anonimizar-moodle.desktop preparar-notas.desktop; do
    cp "$APPS/$f" "$ESCRITORIO/$f" && chmod +x "$ESCRITORIO/$f"
    command -v gio >/dev/null 2>&1 && gio set "$ESCRITORIO/$f" metadata::trusted true >/dev/null 2>&1
  done
  echo "      Iconos creados en el Escritorio y en el menú de aplicaciones."
else
  echo "      Lanzadores creados en el menú de aplicaciones (no encontré el Escritorio)."
fi

echo
echo "=================================================="
echo "   LISTO"
echo "   1. Arrastra el ZIP de Moodle sobre 'Anonimizar Moodle'"
echo "      (o clic derecho en el ZIP > Abrir con > Anonimizar Moodle)."
echo "   2. Arrastra las notas de la IA sobre 'Preparar notas'."
echo "=================================================="
pausa
