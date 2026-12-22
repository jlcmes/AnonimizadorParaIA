#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genera los instaladores y lanzadores en inglés a partir de los españoles:
    windows/  ->  windows-en/     linux/  ->  linux-en/

La lógica es la misma: solo cambian los textos y los nombres de archivo. No edites a mano
las carpetas -en: cambia el original y la tabla de abajo, y vuelve a ejecutar esto.

    python3 herramientas/crear_instaladores_en.py               genera los archivos
    python3 herramientas/crear_instaladores_en.py --comprobar   avisa si no están al día
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVOS = {
    "windows/instalar.bat": "windows-en/install.bat",
    "windows/anonimizar.bat": "windows-en/anonymize.bat",
    "windows/preparar_notas.bat": "windows-en/prepare_grades.bat",
    "linux/instalar.sh": "linux-en/install.sh",
    "linux/anonimizar.sh": "linux-en/anonymize.sh",
    "linux/preparar_notas.sh": "linux-en/prepare_grades.sh",
}
# (español, inglés). Se aplican de la más larga a la más corta.
TEXTOS = [
    # --- comunes
    ("ANONIMIZADOR_IDIOMA=es", "ANONIMIZADOR_IDIOMA=en"),
    ("instalar.sh", "install.sh"),
    ("anonimizar.bat", "anonymize.bat"), ("anonimizar.sh", "anonymize.sh"),
    ("preparar_notas.bat", "prepare_grades.bat"), ("preparar_notas.sh", "prepare_grades.sh"),
    ("Anonimizar Moodle", "Anonymize submissions"), ("Preparar notas", "Prepare grades"),
    ("LISTO", "DONE"),
    # --- Windows
    ("Remove-Item -LiteralPath (Join-Path $d 'Anonimizar Aules.lnk') -ErrorAction SilentlyContinue; ", ""),
    ("title Anonimizador para Moodle", "title Moodle Anonymizer"),
    ("title Instalador - Anonimizador para Moodle", "title Installer - Moodle Anonymizer"),
    ("title Preparar notas - Anonimizador para Moodle", "title Prepare grades - Moodle Anonymizer"),
    ("[X] Primero descomprime el ZIP del programa y ejecuta instalar.bat.", "[X] First unpack the program ZIP and run install.bat."),
    ("[X] No encuentro Python. Ejecuta primero instalar.bat.", "[X] Python was not found. Run install.bat first."),
    ("Arrastra el ZIP de entregas de Moodle encima de este icono.", "Drag the Moodle submissions ZIP onto this icon."),
    ("^(No hace falta abrirlo con doble clic.^)", "^(You do not need to open it with a double click.^)"),
    ("Procesando: ", "Processing: "),
    ("Arrastra encima, a la vez, el archivo de notas que te dio la IA", "Drag onto this icon, together, the grades file from the AI"),
    ("y, si quieres, la hoja de calificaciones descargada de Moodle.", "and, if you like, the grading worksheet downloaded from Moodle."),
    ("[X] Primero descomprime el ZIP:", "[X] First unpack the ZIP:"),
    ("boton derecho sobre el ZIP descargado ^> Extraer todo...", "right-click the downloaded ZIP ^> Extract All..."),
    ("y ejecuta instalar.bat desde la carpeta extraida.", "and run install.bat from the extracted folder."),
    ("INSTALADOR DEL ANONIMIZADOR PARA MOODLE v", "MOODLE ANONYMIZER INSTALLER v"), ("(en pruebas)", "(beta)"),
    ("No cierres esta ventana hasta que ponga LISTO", "Do not close this window until it says DONE"),
    ("Buscando Python 3...", "Looking for Python 3..."), ("Buscando Python...", "Looking for Python..."),
    ("No esta instalado. Descargando Python (unos 25 MB)...", "Not installed. Downloading Python (about 25 MB)..."),
    ("python-instalador-anonimizador.exe", "python-installer-anonymizer.exe"),
    ("Instalando Python (1-2 minutos)...", "Installing Python (1-2 minutes)..."),
    ("Probando otro metodo (winget)...", "Trying another method (winget)..."),
    ("[X] No se pudo instalar Python automaticamente.", "[X] Python could not be installed automatically."),
    ("Instalalo a mano desde https://www.python.org/downloads/", "Install it by hand from https://www.python.org/downloads/"),
    ('marcando la casilla "Add python.exe to PATH",', 'ticking the box "Add python.exe to PATH",'),
    ("y vuelve a ejecutar instalar.bat.", "and run install.bat again."),
    ("Python encontrado:", "Python found:"),
    ("Instalando componentes (Word, LibreOffice, PDF, PowerPoint, Excel y OCR)...", "Installing components (Word, LibreOffice, PDF, PowerPoint, Excel and OCR)..."),
    ("Son unos 300 MB: puede tardar varios minutos.", "About 300 MB: this can take several minutes."),
    ("[X] Fallo la instalacion de componentes.", "[X] The components could not be installed."),
    ("Comprueba la conexion a internet y vuelve a ejecutar instalar.bat.", "Check your internet connection and run install.bat again."),
    ("[!] No se pudo instalar el OCR: no se leeran imagenes ni PDF escaneados.", "[!] OCR could not be installed: images and scanned PDFs will not be read."),
    ("Componentes instalados.", "Components installed."),
    ("Creando los iconos del Escritorio...", "Creating the Desktop icons..."),
    ("Arrastra aqui el ZIP de entregas de Moodle", "Drag the Moodle submissions ZIP here"),
    ("Arrastra aqui las notas de la IA y la hoja de calificaciones de Moodle", "Drag the AI grades and the Moodle grading worksheet here"),
    ("No se pudieron crear los iconos. Usa los .bat de esta carpeta.", "The icons could not be created. Use the .bat files in this folder."),
    ('Iconos "Anonimizar Moodle" y "Preparar notas" creados.', 'Icons "Anonymize submissions" and "Prepare grades" created.'),
    ('Arrastra el ZIP de Moodle sobre "Anonimizar Moodle".', 'Drag the Moodle ZIP onto "Anonymize submissions".'),
    ('Arrastra las notas de la IA sobre "Preparar notas".', 'Drag the AI grades onto "Prepare grades".'),
    # --- Linux
    ('rm -f "$APPS/anonimizar-aules.desktop"\n', ""), ('  rm -f "$ESCRITORIO/anonimizar-aules.desktop"\n', ""),
    ("Pulsa Intro para cerrar...", "Press Enter to close..."),
    ("[X] No encuentro el entorno del programa. Ejecuta primero:  bash instalar.sh", "[X] The program environment was not found. First run:  bash install.sh"),
    ("Arrastra el ZIP de entregas de Moodle encima de este icono,", "Drag the Moodle submissions ZIP onto this icon,"),
    ("o haz clic derecho en el ZIP > Abrir con > Anonimizar Moodle.", "or right-click the ZIP > Open with > Anonymize submissions."),
    ("No está instalado. Se instalará (te pedirá tu contraseña).", "Not installed. It will be installed now (you will be asked for your password)."),
    ("No se pudo instalar Python 3. Pide ayuda al coordinador TIC.", "Python 3 could not be installed. Ask your IT support for help."),
    ("Tu Python es demasiado antiguo (hace falta 3.9 o superior).", "Your Python is too old (3.9 or later is needed)."),
    ("Encontrado: ", "Found: "),
    ("Preparando el entorno del programa (carpeta .venv)...", "Preparing the program environment (.venv folder)..."),
    ("Falta el paquete python3-venv. Se instalará (te pedirá tu contraseña).", "The python3-venv package is missing. It will be installed now (you will be asked for your password)."),
    ("No se pudo crear el entorno. Ejecuta: sudo apt install python3-venv  y repite.", "The environment could not be created. Run: sudo apt install python3-venv  and try again."),
    ("Entorno creado.", "Environment created."),
    ("Falló la instalación de componentes. Comprueba la conexión a internet y repite.", "The components could not be installed. Check your internet connection and try again."),
    ("[!] No se pudo instalar el OCR: no se leerán imágenes ni PDF escaneados (el resto funciona).", "[!] OCR could not be installed: images and scanned PDFs will not be read (everything else works)."),
    ("Instalando el descompresor para entregas en RAR y 7z (te pedirá tu contraseña)...", "Installing the unpacking tool for RAR and 7z submissions (you will be asked for your password)..."),
    ("Descompresor instalado.", "Unpacking tool installed."),
    ("[!] No se pudo instalar. Los RAR no se abrirán (el resto funciona).", "[!] It could not be installed. RAR files will not open (everything else works)."),
    ("Creando los lanzadores...", "Creating the launchers..."),
    ("Anonimiza el ZIP de entregas de Moodle", "Anonymizes the Moodle submissions ZIP"),
    ("Pone los nombres a las notas de la IA y rellena la hoja de Moodle", "Puts the names on the AI grades and fills in the Moodle worksheet"),
    ("anonimizar-moodle.desktop", "anonymize-submissions.desktop"), ("preparar-notas.desktop", "prepare-grades.desktop"),
    ("Iconos creados en el Escritorio y en el menú de aplicaciones.", "Icons created on the Desktop and in the applications menu."),
    ("Lanzadores creados en el menú de aplicaciones (no encontré el Escritorio).", "Launchers created in the applications menu (the Desktop was not found)."),
    ("Arrastra el ZIP de Moodle sobre 'Anonimizar Moodle'", "Drag the Moodle ZIP onto 'Anonymize submissions'"),
    ("(o clic derecho en el ZIP > Abrir con > Anonimizar Moodle).", "(or right-click the ZIP > Open with > Anonymize submissions)."),
    ("Arrastra las notas de la IA sobre 'Preparar notas'.", "Drag the AI grades onto 'Prepare grades'."),
]
# Si aparece algo de esto en un archivo en inglés, falta un texto en la tabla
ESPANOL = re.compile(r"[áéíóúñ¿¡]|\b(el|los|las|una|para|con|sobre|carpeta|archivo|ejecuta|arrastra|descarga|pulsa|notas|entregas|Aules)\b", re.I)
PERMITIDO = ("Escriptori", "Escritorio", "preparar_notas.py", "CARPETA")


def sin_comentarios(s: str) -> str:
    return "\n".join(re.sub(r"\s{2,}# .*$", "", l) for l in s.split("\n") if not re.match(r"\s*(rem |#(?!!))", l))


def traducir(origen: str):
    s = sin_comentarios((RAIZ / origen).read_text(encoding="utf-8"))
    usados = set()
    for es, en in sorted(TEXTOS, key=lambda x: -len(x[0])):
        if es in s:
            usados.add(es)
            s = s.replace(es, en)
    marca = f"Generated from {origen} by herramientas/crear_instaladores_en.py - do not edit"
    primera, resto = s.split("\n", 1)
    s = f"{primera}\n{'rem' if origen.endswith('.bat') else '#'} {marca}\n{resto}"
    for n, l in enumerate(s.split("\n"), 1):
        t = l
        for p in PERMITIDO + (marca,):
            t = t.replace(p, "")
        if ESPANOL.search(t):
            sys.exit(f"[X] {origen}: queda español sin traducir (línea {n}): {l.strip()}")
    return s, usados


def main():
    comprobar, mal, usados = "--comprobar" in sys.argv, [], set()
    for origen, destino in ARCHIVOS.items():
        s, u = traducir(origen)
        usados |= u
        d = RAIZ / destino
        if comprobar:
            if not d.exists() or d.read_text(encoding="utf-8") != s:
                mal.append(destino)
            continue
        d.parent.mkdir(exist_ok=True)
        with d.open("w", encoding="utf-8", newline="\r\n" if d.suffix == ".bat" else "\n") as f:
            f.write(s)
        d.chmod(0o755 if d.suffix == ".sh" else 0o644)
        print("Creado:", destino)
    sobran = [es for es, _ in TEXTOS if es not in usados]
    if sobran:
        sys.exit("[X] Textos de la tabla que ya no están en los originales:\n   " + "\n   ".join(sobran))
    if mal:
        sys.exit("[X] No están al día (ejecuta herramientas/crear_instaladores_en.py): " + ", ".join(mal))


if __name__ == "__main__":
    main()
