#!/usr/bin/env bash
# Generated from linux/instalar.sh by herramientas/crear_instaladores_en.py - do not edit

if [ -z "${BASH_VERSION:-}" ]; then exec bash "$0" "$@"; fi
set -u
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$DIR" || exit 1
VENV="$DIR/.venv"

pausa() { echo; read -rp "Press Enter to close..." _ || true; }
fallo() { echo; echo "[X] $*"; pausa; exit 1; }

como_admin() {
  if [ "$(id -u)" -eq 0 ]; then "$@"
  elif command -v sudo >/dev/null 2>&1; then sudo "$@"
  else return 1
  fi
}

echo "=================================================="
echo "   MOODLE ANONYMIZER INSTALLER v1.3"
echo "   (beta) - LliureX / Ubuntu / Debian"
echo "=================================================="
echo

echo "[1/4] Looking for Python 3..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "      Not installed. It will be installed now (you will be asked for your password)."
  como_admin apt-get update -qq && como_admin apt-get install -y python3 \
    || fallo "Python 3 could not be installed. Ask your IT support for help."
fi
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
  || fallo "Your Python is too old (3.9 or later is needed)."
echo "      Found: $(python3 --version)"

echo
echo "[2/4] Preparing the program environment (.venv folder)..."
crear_venv() { rm -rf "$VENV"; python3 -m venv "$VENV" >/dev/null 2>&1 && [ -x "$VENV/bin/pip" ]; }
if ! crear_venv; then
  PYV="$(python3 -c 'import sys; print(f"{sys.version_info[0]}.{sys.version_info[1]}")')"
  echo "      The python3-venv package is missing. It will be installed now (you will be asked for your password)."
  como_admin apt-get update -qq
  como_admin apt-get install -y python3-venv || true
  como_admin apt-get install -y "python${PYV}-venv" >/dev/null 2>&1 || true
  crear_venv || fallo "The environment could not be created. Run: sudo apt install python3-venv  and try again."
fi
echo "      Environment created."

echo
echo "[3/4] Installing components (Word, LibreOffice, PDF, PowerPoint, Excel and OCR)..."
echo "      About 300 MB: this can take several minutes."
"$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q pip \
  && "$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q pypandoc_binary pymupdf4llm python-pptx openpyxl \
  || fallo "The components could not be installed. Check your internet connection and try again."
"$VENV/bin/python" -m pip install --upgrade --disable-pip-version-check -q rapidocr onnxruntime \
  || echo "      [!] OCR could not be installed: images and scanned PDFs will not be read (everything else works)."
echo "      Components installed."

if ! command -v bsdtar >/dev/null 2>&1 && ! command -v 7z >/dev/null 2>&1 \
   && ! command -v unrar >/dev/null 2>&1 && ! command -v unar >/dev/null 2>&1; then
  echo "      Installing the unpacking tool for RAR and 7z submissions (you will be asked for your password)..."
  como_admin apt-get install -y libarchive-tools >/dev/null 2>&1 \
    && echo "      Unpacking tool installed." \
    || echo "      [!] It could not be installed. RAR files will not open (everything else works)."
fi

echo
echo "[4/4] Creating the launchers..."
chmod +x "$DIR/anonymize.sh" "$DIR/prepare_grades.sh" "$DIR/install.sh" 2>/dev/null

APPS="$HOME/.local/share/applications"
mkdir -p "$APPS"

escribir_lanzador() {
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

escribir_lanzador "$APPS/anonymize-submissions.desktop" "Anonymize submissions" "anonymize.sh" \
  "document-encrypt" "application/zip;application/x-zip-compressed;" \
  "Anonymizes the Moodle submissions ZIP"
escribir_lanzador "$APPS/prepare-grades.desktop" "Prepare grades" "prepare_grades.sh" \
  "x-office-spreadsheet" "text/csv;text/markdown;text/plain;" \
  "Puts the names on the AI grades and fills in the Moodle worksheet"
command -v update-desktop-database >/dev/null 2>&1 && update-desktop-database "$APPS" >/dev/null 2>&1

ESCRITORIO="$(xdg-user-dir DESKTOP 2>/dev/null || true)"
if [ -z "$ESCRITORIO" ] || [ "$ESCRITORIO" = "$HOME" ]; then
  for d in "$HOME/Escriptori" "$HOME/Escritorio" "$HOME/Desktop"; do [ -d "$d" ] && ESCRITORIO="$d" && break; done
fi
if [ -n "$ESCRITORIO" ] && [ -d "$ESCRITORIO" ] && [ "$ESCRITORIO" != "$HOME" ]; then
  for f in anonymize-submissions.desktop prepare-grades.desktop; do
    cp "$APPS/$f" "$ESCRITORIO/$f" && chmod +x "$ESCRITORIO/$f"
    command -v gio >/dev/null 2>&1 && gio set "$ESCRITORIO/$f" metadata::trusted true >/dev/null 2>&1
  done
  echo "      Icons created on the Desktop and in the applications menu."
else
  echo "      Launchers created in the applications menu (the Desktop was not found)."
fi

echo
echo "=================================================="
echo "   DONE"
echo "   1. Drag the Moodle ZIP onto 'Anonymize submissions'"
echo "      (or right-click the ZIP > Open with > Anonymize submissions)."
echo "   2. Drag the AI grades onto 'Prepare grades'."
echo "=================================================="
pausa
