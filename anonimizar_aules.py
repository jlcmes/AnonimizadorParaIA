#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anonimizador de entregas de Aules (Moodle) -> Markdown
=======================================================

Seudonimiza durante la corrección y anonimiza al terminar: cuando
preparar_notas devuelve los nombres a las notas, destruye la tabla y lo que
recibió la IA queda anónimo.

Coge el ZIP de "Descargar todas las entregas" de una tarea de Aules y genera,
para cada alumno, un archivo .md con todas sus entregas convertidas a texto y
anonimizadas (nombres, apellidos, usuarios, emails, DNI/NIE y teléfonos).

Cada ejecución asigna códigos ALEATORIOS nuevos (A473, A118...), distintos en
cada tarea, para que no se puedan enlazar las entregas de un alumno a lo largo
del curso. La tabla código-alumno de esa tarea se guarda SOLO en tu ordenador,
en la carpeta PRIVADO junto a este script (solo legible por tu usuario en Linux).
preparar_notas la BORRA al devolver los nombres a las notas, y este script
borra automáticamente las tablas con más de 30 días.

Uso (Windows: py | Linux: .venv/bin/python):
    py anonimizar_aules.py "Tarea 3-12345.zip"
    py anonimizar_aules.py "Tarea 3-12345.zip" --nia      (borra también números de 8 cifras)
    py anonimizar_aules.py "Tarea 3-12345.zip" --dias 45  (borra tablas con más de 45 días)
    py anonimizar_aules.py carpeta_ya_descomprimida

Formatos: .docx .odt .rtf .html .pdf (con texto), código y texto plano
(.txt .py .java .sql .sh .ps1 .bat .xml .json .csv ...) y .zip dentro de la entrega.
Las imágenes se omiten.
"""

import argparse
import csv
import os
import random
import time
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

__version__ = "0.3"  # versión en pruebas
SCRIPT_DIR = Path(__file__).resolve().parent
PRIVADO_DIR = SCRIPT_DIR / "PRIVADO"

# "Nombre Apellidos_123456_assignsubmission_file_" (con o sin nombre de archivo detrás)
RE_ENTREGA = re.compile(
    r"^(?P<nombre>.+?)_(?P<id>\d+)_assignsubmission_(?P<plugin>[a-z]+)_?(?P<resto>.*)$"
)
# Con "Envíos anónimos" activado, Aules pone "Participante 123456"
RE_PARTICIPANTE = re.compile(r"^(participante|participant)\s*(\d+)$", re.I)

PARTICULAS = {"de", "del", "la", "las", "los", "el", "y", "i", "da", "das",
              "do", "dos", "van", "von", "der", "di", "le", "san", "santa"}

PANDOC = {".docx": "docx", ".odt": "odt", ".rtf": "rtf",
          ".html": "html", ".htm": "html"}
TEXTO = {".txt": "", ".md": "markdown", ".py": "python", ".java": "java",
         ".c": "c", ".h": "c", ".cpp": "cpp", ".cs": "csharp", ".js": "javascript",
         ".ts": "typescript", ".php": "php", ".css": "css", ".sql": "sql",
         ".sh": "bash", ".bash": "bash", ".ps1": "powershell", ".bat": "bat",
         ".cmd": "bat", ".xml": "xml", ".json": "json", ".yml": "yaml",
         ".yaml": "yaml", ".csv": "", ".ini": "ini", ".conf": "", ".cfg": "",
         ".log": ""}
IMAGENES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg", ".tif", ".tiff"}


# --------------------------------------------------------------------------
# Utilidades de texto
# --------------------------------------------------------------------------
def sin_tildes(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def clave(nombre: str) -> str:
    return " ".join(sin_tildes(nombre).lower().split())


VARIANTES = {"a": "aáàâä", "e": "eéèêë", "i": "iíìîï", "o": "oóòôö",
             "u": "uúùûü", "n": "nñ", "c": "cç"}


def clase(ch: str, solo_mayus: bool = False) -> str:
    """Clase regex que acepta la letra con o sin tilde (y en mayúscula/minúscula)."""
    base = sin_tildes(ch).lower()
    vs = VARIANTES.get(base, base)
    chars = vs.upper() if solo_mayus else vs + vs.upper()
    return "[" + "".join(re.escape(c) for c in sorted(set(chars))) + "]"


def patron_flexible(palabra: str, primera_mayus: bool) -> str:
    p = clase(palabra[0], primera_mayus)
    for ch in palabra[1:]:
        p += clase(ch) if ch.isalpha() else re.escape(ch)
    return p


NO_LETRA_ANTES = r"(?<![^\W\d_])"
NO_LETRA_DESPUES = r"(?![^\W\d_])"


def tokens(texto: str):
    return [t for t in re.findall(r"[^\W\d_]+", texto)
            if t.lower() not in PARTICULAS]


# --------------------------------------------------------------------------
# Anonimizador
# --------------------------------------------------------------------------
class Anonimizador:
    def __init__(self, alumnos: dict, borrar_nia: bool):
        """alumnos: {codigo: nombre_completo}"""
        self.reglas = []  # (regex compilada, reemplazo)

        # 1) Datos con formato fijo (antes que los nombres: los emails llevan nombres)
        self.reglas += [
            (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
            (re.compile(r"(?<![\w])[XYZxyz][\s-]?\d{7}[\s-]?[A-Za-z](?![\w])"), "[DNI]"),
            (re.compile(r"(?<![\w])\d{8}[\s-]?[A-Za-z](?![\w])"), "[DNI]"),
            (re.compile(r"(?<![\d+])(?:\+34[\s-]?)?[6789]\d{2}(?:[\s-]?\d{3}[\s-]?\d{3}|(?:[\s-]?\d{2}){3})(?!\d)"), "[TELEFONO]"),
        ]
        if borrar_nia:
            self.reglas.append((re.compile(r"(?<!\d)\d{8}(?!\d)"), "[NIA]"))

        # 2) Usuarios / nombres pegados: juanperez, juan.perez, jperez, jperezgarcia...
        pegados = []
        # 3) Palabras sueltas del nombre (solo si van en mayúscula inicial o todo mayúsculas)
        duenos = {}
        for codigo, nombre in alumnos.items():
            nombres, apellidos = self._partes(nombre)
            for t in nombres + apellidos:
                if len(t) >= 3:
                    duenos.setdefault(sin_tildes(t).lower(), set()).add(codigo)
            if nombres and apellidos:
                n = sin_tildes(nombres[0]).lower()
                s1 = sin_tildes(apellidos[0]).lower()
                s2 = sin_tildes(apellidos[1]).lower() if len(apellidos) > 1 else None
                sep = r"[._-]?"
                cola = f"(?:{sep}{patron_flexible(s2, False)})?" if s2 else ""
                if len(n + s1) >= 5:
                    pegados.append((patron_flexible(n, False) + sep +
                                    patron_flexible(s1, False) + cola, codigo))
                if len(s1) >= 4:
                    pegados.append((clase(n[0]) + sep +
                                    patron_flexible(s1, False) + cola, codigo))
        pegados.sort(key=lambda x: -len(x[0]))
        for pat, codigo in pegados:
            self.reglas.append((re.compile(NO_LETRA_ANTES + pat + NO_LETRA_DESPUES),
                                f"[{codigo}]"))

        for tok, cods in sorted(duenos.items(), key=lambda x: -len(x[0])):
            reemplazo = f"[{next(iter(cods))}]" if len(cods) == 1 else "[ALUMNO]"
            normal = patron_flexible(tok, True)                      # Pérez / PÉREZ
            mayus = "".join(clase(c, True) for c in tok)             # PEREZ
            self.reglas.append((re.compile(
                NO_LETRA_ANTES + f"(?:{mayus}|{normal})" + NO_LETRA_DESPUES), reemplazo))

        part = r"(?:[ \t,]+(?:de|del|la|las|los|y|i|DE|DEL|LA|LAS|LOS|Y|I))*[ \t,]+"
        self.colapsar = re.compile(r"\[(A\d+|ALUMNO)\](?:" + part + r"\[\1\])+")
        self.mixto1 = re.compile(r"\[ALUMNO\]" + part + r"\[(A\d+)\]")
        self.mixto2 = re.compile(r"\[(A\d+)\]" + part + r"\[ALUMNO\]")

    @staticmethod
    def _partes(nombre: str):
        if "," in nombre:                      # "Apellidos, Nombre"
            ap, nom = nombre.split(",", 1)
            return tokens(nom), tokens(ap)
        t = tokens(nombre)                     # "Nombre Apellido1 Apellido2"
        if len(t) >= 3:
            return t[:-2], t[-2:]
        if len(t) == 2:
            return t[:1], t[1:]
        return t, []

    def __call__(self, texto: str):
        texto = unicodedata.normalize("NFC", texto)
        total = 0
        for rx, rep in self.reglas:
            texto, n = rx.subn(rep, texto)
            total += n
        for _ in range(3):
            texto = self.colapsar.sub(r"[\1]", texto)
            texto = self.mixto1.sub(r"[\1]", texto)
            texto = self.mixto2.sub(r"[\1]", texto)
        return texto, total


# --------------------------------------------------------------------------
# Conversión a Markdown
# --------------------------------------------------------------------------
RE_IMG_MD = re.compile(r"!\[[^\]]*\]\([^)]*\)(\{[^}]*\})?")
RE_IMG_HTML = re.compile(r"<img\b[^>]*>", re.I)


def quitar_imagenes(md: str) -> str:
    md = RE_IMG_MD.sub("*[imagen omitida]*", md)
    return RE_IMG_HTML.sub("*[imagen omitida]*", md)


def leer_texto(p: Path) -> str:
    datos = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return datos.decode(enc)
        except UnicodeDecodeError:
            pass
    return datos.decode("utf-8", errors="replace")


def convertir(p: Path, tmp: Path, profundidad: int = 0):
    """Devuelve (markdown, aviso o None)."""
    ext = p.suffix.lower()
    try:
        if ext in PANDOC:
            import pypandoc
            md = pypandoc.convert_file(str(p), "gfm", format=PANDOC[ext],
                                       extra_args=["--wrap=none"])
            md = quitar_imagenes(md)
            return md, (None if md.strip() else "documento vacío")
        if ext == ".pdf":
            try:
                import pymupdf4llm
                md = pymupdf4llm.to_markdown(str(p), show_progress=False)
            except Exception:  # noqa: BLE001  -> texto plano como respaldo
                import pymupdf
                with pymupdf.open(str(p)) as d:
                    md = "\n\n".join(pg.get_text() for pg in d)
            md = quitar_imagenes(md)
            if len(md.strip()) < 20:
                return md, "PDF sin texto (¿escaneado o foto?): revísalo a mano"
            return md, None
        if ext in TEXTO:
            contenido = leer_texto(p)
            valla = "````" if "```" in contenido else "```"
            return f"{valla}{TEXTO[ext]}\n{contenido.rstrip()}\n{valla}\n", None
        if ext in IMAGENES:
            return "*[imagen omitida]*\n", "imagen omitida (no se incluye)"
        if ext == ".zip" and profundidad == 0:
            destino = Path(tempfile.mkdtemp(dir=tmp))
            partes, avisos = [], []
            with zipfile.ZipFile(p) as z:
                for info in z.infolist():
                    if info.is_dir():
                        continue
                    nombre = Path(info.filename).name
                    if not nombre or nombre.startswith(".") or "__MACOSX" in info.filename:
                        continue
                    f = destino / f"z{len(partes)}{Path(nombre).suffix.lower()}"
                    f.write_bytes(z.read(info))
                    md, av = convertir(f, tmp, profundidad + 1)
                    partes.append(f"#### {info.filename}\n\n{md}")
                    if av:
                        avisos.append(f"{info.filename}: {av}")
            return "\n".join(partes), ("; ".join(avisos) or None)
        return "", f"formato {ext or 'sin extensión'} no convertido: revísalo a mano"
    except Exception as e:  # noqa: BLE001
        return "", f"error al convertir ({type(e).__name__}: {e})"


# --------------------------------------------------------------------------
# Tabla de códigos (privada, una por tarea)
# --------------------------------------------------------------------------
def codigos_aleatorios(n: int):
    if n > 900:
        sys.exit("Demasiados alumnos en una sola tarea (máximo 900).")
    return [f"A{x}" for x in random.SystemRandom().sample(range(100, 1000), n)]


def borrado_seguro(ruta: Path):
    """Sobrescribe el archivo con datos aleatorios antes de borrarlo.
    En discos SSD no garantiza la destrucción física, pero evita que se
    recupere con herramientas comunes de recuperación de archivos."""
    try:
        tam = ruta.stat().st_size
        with ruta.open("r+b") as f:
            for _ in range(2):
                f.seek(0)
                f.write(os.urandom(max(tam, 1)))
                f.flush()
                os.fsync(f.fileno())
            f.truncate(0)
        anonimo = ruta.with_name(f".borrado_{os.urandom(6).hex()}")
        ruta.rename(anonimo)
        anonimo.unlink()
    except FileNotFoundError:
        pass
    except OSError:
        ruta.unlink(missing_ok=True)


def guardar_tabla(ruta: Path, filas):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "posix":
        os.chmod(ruta.parent, 0o700)          # carpeta PRIVADO solo para tu usuario
    if ruta.exists():
        borrado_seguro(ruta)                   # una tabla anterior de la misma tarea
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo", "alumno"])
        w.writerows(sorted(filas, key=lambda r: clave(r[1])))


def preguntar_si(texto: str) -> bool:
    if not sys.stdin or not sys.stdin.isatty():
        return False
    try:
        return input(texto + " (s/N): ").strip().lower() in ("s", "si", "sí", "y")
    except EOFError:
        return False


def revisar_tablas_antiguas(dias: int, excepto: Path):
    if dias <= 0 or not PRIVADO_DIR.exists():
        return
    limite = time.time() - dias * 86400
    viejas = [t for t in PRIVADO_DIR.glob("*.csv")
              if t.resolve() != excepto.resolve() and t.stat().st_mtime < limite]
    if not viejas:
        return
    print(f"\nBorrando {len(viejas)} tabla(s) de correspondencia con más de {dias} días:")
    for t in viejas:
        borrado_seguro(t)
        print("   -", t.name, "(borrada)")


# --------------------------------------------------------------------------
# Programa principal
# --------------------------------------------------------------------------
def recoger_archivos(origen: Path, tmp: Path):
    """Devuelve lista de (carpeta_raiz, ruta_relativa_dentro, ruta_en_disco)."""
    if origen.is_dir():
        base = origen
    else:
        base = tmp / "zip"
        with zipfile.ZipFile(origen) as z:
            z.extractall(base)
        # Si el ZIP tiene una única carpeta contenedora, entramos en ella
        hijos = [h for h in base.iterdir() if not h.name.startswith("__MACOSX")]
        if len(hijos) == 1 and hijos[0].is_dir() and not RE_ENTREGA.match(hijos[0].name):
            base = hijos[0]
    lista = []
    for f in sorted(base.rglob("*")):
        if f.is_file() and "__MACOSX" not in f.parts:
            rel = f.relative_to(base)
            lista.append((rel.parts[0], Path(*rel.parts[1:]) if len(rel.parts) > 1 else None, f))
    return lista


def abrir_carpeta(carpeta: Path):
    """Abre la carpeta de resultados en el explorador (Windows o Linux)."""
    try:
        if sys.platform == "win32":
            os.startfile(str(carpeta))
        elif shutil.which("xdg-open") and (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
            subprocess.Popen(["xdg-open", str(carpeta)], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        pass


def main():
    ap = argparse.ArgumentParser(description="Anonimiza entregas de Aules y las pasa a Markdown.")
    ap.add_argument("origen", help="ZIP descargado de Aules (o carpeta ya descomprimida)")
    ap.add_argument("-o", "--salida", help="Carpeta de salida (por defecto, junto al ZIP)")
    ap.add_argument("--dias", type=int, default=30,
                    help="Borra las tablas privadas con más de N días (por defecto 30; 0 = no borrar)")
    ap.add_argument("--nia", action="store_true",
                    help="Borra también cualquier número de 8 cifras (NIA)")
    args = ap.parse_args()

    print(f"Anonimizador de Aules v{__version__} (en pruebas)")
    origen = Path(args.origen).expanduser().resolve()
    if not origen.exists():
        sys.exit(f"No encuentro: {origen}")
    salida = Path(args.salida) if args.salida else origen.parent / f"{origen.stem}_anonimizado"
    ruta_tabla = PRIVADO_DIR / f"{origen.stem}.csv"

    tmp = Path(tempfile.mkdtemp(prefix="aules_"))
    try:
        archivos = recoger_archivos(origen, tmp)

        # Agrupar por alumno
        entregas = {}        # clave_alumno o código -> lista de (nombre_archivo, ruta)
        alumnos_tarea = {}   # clave_alumno -> nombre tal como sale en Aules
        for raiz, dentro, ruta in archivos:
            m = RE_ENTREGA.match(raiz)
            if not m:
                k = "SIN_ALUMNO"
                nombre_arch = raiz if dentro is None else str(Path(raiz) / dentro)
            else:
                nombre = m.group("nombre").strip()
                part = RE_PARTICIPANTE.match(nombre)
                if part:
                    k = f"P{part.group(2)}"
                else:
                    k = "@" + clave(nombre)
                    alumnos_tarea[k] = nombre
                nombre_arch = m.group("resto") if dentro is None else str(dentro)
                if m.group("plugin") == "onlinetext":
                    nombre_arch = "texto_en_linea.html"
            entregas.setdefault(k, []).append((nombre_arch or ruta.name, ruta))

        # Códigos aleatorios nuevos para esta tarea
        claves = list(alumnos_tarea)
        codigo_de = dict(zip(claves, codigos_aleatorios(len(claves))))
        entregas = {codigo_de.get(k, k): v for k, v in entregas.items()}
        alumnos = {codigo_de[k]: alumnos_tarea[k] for k in claves}
        if ruta_tabla.exists():
            print(f"(Esta tarea ya se había anonimizado: se generan códigos nuevos y se sustituye su tabla)")
        if alumnos:
            guardar_tabla(ruta_tabla, list(alumnos.items()))

        anon = Anonimizador(alumnos, args.nia)

        if salida.exists():
            shutil.rmtree(salida)
        salida.mkdir(parents=True)

        todos, avisos_tot, n_arch = [], [], 0
        for codigo in sorted(entregas):
            bloques = [f"# Entrega {codigo}\n"]
            for i, (nombre_arch, ruta) in enumerate(sorted(entregas[codigo]), 1):
                md, aviso = convertir(ruta, tmp)
                titulo, _ = anon(nombre_arch)
                bloques.append(f"\n## Archivo {i}: {titulo}\n")
                if aviso:
                    bloques.append(f"\n> ⚠️ {aviso}\n")
                    avisos_tot.append(f"  {codigo} · {nombre_arch}: {aviso}")
                bloques.append("\n" + md.strip() + "\n")
                n_arch += 1
            texto, n = anon("".join(bloques))
            (salida / f"{codigo}.md").write_text(texto, encoding="utf-8")
            todos.append(texto)
            print(f"  {codigo}: {len(entregas[codigo])} archivo(s), {n} dato(s) anonimizado(s)")

        (salida / "00_todas_las_entregas.md").write_text(
            "\n\n---\n\n".join(todos), encoding="utf-8")

        print(f"\nListo: {len(entregas)} entregas, {n_arch} archivos.")
        print(f"Archivos para subir a la IA: {salida}")
        if alumnos:
            print(f"Tabla privada código-alumno (NO la subas): {ruta_tabla}")
        if avisos_tot:
            print("\nRevisa a mano:")
            print("\n".join(avisos_tot))
        if set(entregas) <= {"SIN_ALUMNO"}:
            print("\n[!] Este ZIP no parece una descarga de Aules (no hay carpetas de alumnos).")
            print("    Descárgalo otra vez con 'Descargar todas las entregas', sin descomprimirlo.")
        print("\nConsejo: abre 00_todas_las_entregas.md y échale un vistazo rápido antes de subirlo.")
        abrir_carpeta(salida)
        revisar_tablas_antiguas(args.dias, ruta_tabla)
        if origen.is_file() and origen.suffix.lower() == ".zip":
            print("\nEl ZIP original de Aules contiene los nombres y ya no hace falta")
            print("(las entregas siguen en Aules).")
            if preguntar_si(f"¿Borrar {origen.name}?"):
                origen.unlink(missing_ok=True)
                print("ZIP original borrado.")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
