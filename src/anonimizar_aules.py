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

Formatos: .docx .odt .rtf .html .pdf .pptx .xlsx .ods, código y texto plano
(.txt .py .java .sql .sh .ps1 .bat .xml .json .csv ...), imágenes y
comprimidos (.zip .rar .7z) dentro de la entrega.
Con OCR local (RapidOCR) se leen los PDF escaneados, las fotos y las
capturas de pantalla de dentro de los documentos. Las imágenes nunca se
copian a la salida: solo su texto, anonimizado. --sin-ocr lo desactiva.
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

__version__ = "0.5"  # versión en pruebas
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


RE_PALABRA = re.compile(r"[^\W\d_]{4,}")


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

        # Para el texto OCR: nombres con hasta 1-2 letras mal leídas
        self.aprox = {t: (f"[{next(iter(c))}]" if len(c) == 1 else "[ALUMNO]")
                      for t, c in duenos.items() if len(t) >= 4}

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

    @staticmethod
    def _distancia(a: str, b: str, maximo: int) -> int:
        if abs(len(a) - len(b)) > maximo:
            return maximo + 1
        prev = list(range(len(b) + 1))
        for i, ca in enumerate(a, 1):
            cur = [i]
            for j, cb in enumerate(b, 1):
                cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
            if min(cur) > maximo:
                return maximo + 1
            prev = cur
        return prev[-1]

    def _aproximado(self, texto: str):
        """Dentro de los bloques OCR, sustituye palabras en mayúscula parecidas a un nombre."""
        n = [0]

        def palabra(m):
            w = m.group(0)
            if not w[0].isupper():
                return w
            k = sin_tildes(w).lower()
            # confusiones típicas del OCR: ñ->fi, m->rn, d->cl, i->l/1
            k2 = k.replace("fi", "n").replace("rn", "m").replace("cl", "d").replace("1", "i")
            for tok, rep in self.aprox.items():
                tope = 1 if len(tok) <= 6 else 2
                if min(self._distancia(k, tok, tope), self._distancia(k2, tok, tope)) <= tope:
                    n[0] += 1
                    return rep
            return w

        def bloque(m):
            return RE_PALABRA.sub(palabra, m.group(1))
        texto = re.sub(re.escape(OCR_INI) + r"(.*?)" + re.escape(OCR_FIN), bloque, texto, flags=re.S)
        return texto, n[0]

    def __call__(self, texto: str):
        texto = unicodedata.normalize("NFC", texto)
        total = 0
        for rx, rep in self.reglas:
            texto, n = rx.subn(rep, texto)
            total += n
        texto, n = self._aproximado(texto)
        total += n
        texto = texto.replace(OCR_INI, "").replace(OCR_FIN, "")
        for _ in range(3):
            texto = self.colapsar.sub(r"[\1]", texto)
            texto = self.mixto1.sub(r"[\1]", texto)
            texto = self.mixto2.sub(r"[\1]", texto)
        return texto, total


# --------------------------------------------------------------------------
# OCR local (RapidOCR): PDF escaneados, fotos y capturas de pantalla
# --------------------------------------------------------------------------
USAR_OCR = True          # se desactiva con --sin-ocr
_MOTOR_OCR = None
OCR_INI, OCR_FIN = "\u2063OCR\u2063", "\u2063/OCR\u2063"   # marcas invisibles para el anonimizador


def motor_ocr():
    """Carga RapidOCR la primera vez que hace falta. None si no está disponible."""
    global _MOTOR_OCR
    if _MOTOR_OCR is None:
        try:
            import logging
            from rapidocr import RapidOCR
            logging.getLogger("RapidOCR").setLevel(logging.CRITICAL)
            _MOTOR_OCR = RapidOCR(params={"Global.log_level": "critical"})
        except Exception:  # noqa: BLE001
            _MOTOR_OCR = False
    return _MOTOR_OCR or None


def ocr_imagen(datos: bytes) -> str:
    """Texto de una imagen (bytes). Cadena vacía si no hay texto o no hay OCR."""
    if not USAR_OCR or len(datos) < 2000:          # iconos y adornos: se ignoran
        return ""
    motor = motor_ocr()
    if motor is None:
        return ""
    try:
        r = motor(datos)
        txts = [t for t, sc in zip(r.txts or (), r.scores or ()) if sc >= 0.5]
        return "\n".join(txts).strip()
    except Exception:  # noqa: BLE001
        return ""


def bloque_ocr(texto: str, titulo: str = "Imagen") -> str:
    if not texto:
        return f"*[{titulo.lower()} sin texto]*"
    lineas = "\n".join("> " + l for l in texto.splitlines())
    return (f"\n> **{titulo}** (texto obtenido por OCR, puede contener errores):\n>\n"
            f"{OCR_INI}{lineas}{OCR_FIN}\n")


# --------------------------------------------------------------------------
# Conversión a Markdown
# --------------------------------------------------------------------------
RE_IMG_MD = re.compile(r"!\[[^\]]*\]\(([^)\s]*)[^)]*\)(\{[^}]*\})?")
RE_IMG_HTML = re.compile(r"<img\b[^>]*?src=[\"']([^\"']*)[\"'][^>]*>|<img\b[^>]*>", re.I)


def sustituir_imagenes(md: str, base: Path = None):
    """Cambia cada imagen por su texto OCR (si el archivo está en 'base') o un aviso."""
    n = [0]

    def rep(m):
        ruta = m.group(1) or ""
        f = (base / ruta) if base and ruta else None
        if f and f.is_file():
            n[0] += 1
            return bloque_ocr(ocr_imagen(f.read_bytes()))
        return "*[imagen omitida]*"
    md = RE_IMG_MD.sub(rep, md)
    md = RE_IMG_HTML.sub(rep, md)
    return md, n[0]


def leer_texto(p: Path) -> str:
    datos = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return datos.decode(enc)
        except UnicodeDecodeError:
            pass
    return datos.decode("utf-8", errors="replace")


def convertir_pdf(p: Path):
    import pymupdf
    with pymupdf.open(str(p)) as d:
        con_texto = [i for i, pg in enumerate(d) if len(pg.get_text().strip()) >= 20]
        n_paginas = len(d)
    # 1) Páginas con texto: Markdown con pymupdf4llm SIN su OCR propio
    #    (el OCR lo hacemos nosotros para poder anonimizarlo con búsqueda aproximada)
    md = ""
    if con_texto:
        try:
            import pymupdf4llm
            try:
                md = pymupdf4llm.to_markdown(str(p), pages=con_texto, show_progress=False,
                                             use_ocr=False)
            except TypeError:                     # versiones antiguas sin use_ocr
                md = pymupdf4llm.to_markdown(str(p), pages=con_texto, show_progress=False)
        except Exception:  # noqa: BLE001  -> texto plano como respaldo
            with pymupdf.open(str(p)) as d:
                md = "\n\n".join(d[i].get_text() for i in con_texto)
        md, _ = sustituir_imagenes(md)
    # 2) Páginas sin texto (escaneadas o fotos): OCR página a página
    sin_texto = [i for i in range(n_paginas) if i not in set(con_texto)]
    if not sin_texto:
        return md, None
    if not USAR_OCR:
        return md, f"{len(sin_texto)} página(s) escaneada(s) sin leer (OCR desactivado)"
    if motor_ocr() is None:
        return md, f"{len(sin_texto)} página(s) escaneada(s): OCR no instalado, ejecuta de nuevo el instalador"
    partes = []
    with pymupdf.open(str(p)) as d:
        for i in sin_texto:
            png = d[i].get_pixmap(dpi=200).tobytes("png")
            partes.append(bloque_ocr(ocr_imagen(png), f"Página {i + 1} escaneada"))
    md = (md.strip() + "\n\n" if md.strip() else "") + "\n".join(partes)
    return md, f"{len(sin_texto)} página(s) leída(s) con OCR: revisa que el texto sea correcto"


def convertir_pptx(p: Path):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    def formas(shapes):
        for sh in shapes:
            if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from formas(sh.shapes)
            else:
                yield sh

    prs = Presentation(str(p))
    salida, n_img = [], 0
    for num, slide in enumerate(prs.slides, 1):
        salida.append(f"### Diapositiva {num}\n")
        for sh in formas(slide.shapes):
            if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
                txt = "\n".join(par.text for par in sh.text_frame.paragraphs if par.text.strip())
                if txt.strip():
                    salida.append(txt + "\n")
            if getattr(sh, "has_table", False) and sh.has_table:
                filas = [[c.text.replace("\n", " ").replace("|", "/") for c in fila.cells]
                         for fila in sh.table.rows]
                if filas:
                    salida.append("| " + " | ".join(filas[0]) + " |")
                    salida.append("|" + "---|" * len(filas[0]))
                    salida += ["| " + " | ".join(f) + " |" for f in filas[1:]]
                    salida.append("")
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                n_img += 1
                try:
                    salida.append(bloque_ocr(ocr_imagen(sh.image.blob)) if USAR_OCR
                                  else "*[imagen omitida]*")
                except Exception:  # noqa: BLE001
                    salida.append("*[imagen omitida]*")
        if slide.has_notes_slide:
            notas = slide.notes_slide.notes_text_frame.text.strip()
            if notas:
                salida.append(f"*Notas del orador:* {notas}\n")
    return "\n".join(salida), None


def convertir_xlsx(p: Path, max_filas: int = 200, max_cols: int = 30):
    """Hoja de cálculo Excel: cada hoja como tabla con los valores, y aparte
    la lista de fórmulas (útil para corregir ejercicios de ofimática)."""
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter
    wb_val = load_workbook(str(p), data_only=True, read_only=False)
    wb_for = load_workbook(str(p), data_only=False, read_only=False)
    salida, recortado = [], False

    def celda(v):
        if v is None:
            return ""
        if isinstance(v, float):
            v = round(v, 6)
        return str(v).replace("|", "/").replace("\n", " ").strip()

    for ws in wb_val.worksheets:
        wf = wb_for[ws.title]
        salida.append(f"### Hoja: {ws.title}\n")
        filas = min(ws.max_row or 0, max_filas)
        cols = min(ws.max_column or 0, max_cols)
        recortado |= (ws.max_row or 0) > max_filas or (ws.max_column or 0) > max_cols
        def valor(r, c):
            v = ws.cell(r, c).value
            if v is None:                      # sin valor guardado: mostramos la fórmula
                f = wf.cell(r, c).value
                return celda(f) if isinstance(f, str) and f.startswith("=") else ""
            return celda(v)
        datos = [[valor(r, c) for c in range(1, cols + 1)] for r in range(1, filas + 1)]
        while datos and not any(datos[-1]):
            datos.pop()
        if not datos:
            salida.append("*(hoja vacía)*\n")
            continue
        cab = [get_column_letter(c) for c in range(1, cols + 1)]
        salida.append("| fila | " + " | ".join(cab) + " |")
        salida.append("|---|" + "---|" * cols)
        for r, fila in enumerate(datos, 1):
            salida.append(f"| {r} | " + " | ".join(fila) + " |")
        formulas = [f"- {c.coordinate}: `{c.value}`" for fila in wf.iter_rows(
                        min_row=1, max_row=filas, max_col=cols)
                    for c in fila if isinstance(c.value, str) and c.value.startswith("=")]
        if formulas:
            salida.append("\n**Fórmulas** (Excel las guarda con nombres en inglés: SUM = SUMA):\n")
            salida += formulas
        salida.append("")
    aviso = (f"hoja muy grande: solo se incluyen {max_filas} filas y {max_cols} columnas"
             if recortado else None)
    return "\n".join(salida), aviso


def convertir_ods(p: Path, max_filas: int = 200, max_cols: int = 30):
    """Hoja de cálculo de LibreOffice Calc (.ods), sin componentes extra:
    se lee el content.xml del propio archivo."""
    import xml.etree.ElementTree as ET
    ns = {"table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
          "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
          "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
    T = "{%s}" % ns["table"]
    O = "{%s}" % ns["office"]

    def letra(c):                       # 1 -> A, 27 -> AA
        r = ""
        while c:
            c, m = divmod(c - 1, 26)
            r = chr(65 + m) + r
        return r

    def texto_celda(cel):
        partes = ["".join(t.itertext()) for t in cel.findall("text:p", ns)]
        txt = " ".join(x for x in partes if x).strip()
        if not txt:
            for att in ("value", "date-value", "time-value", "boolean-value"):
                v = cel.get(O + att)
                if v is not None:
                    txt = v
                    break
        return txt.replace("|", "/").replace("\n", " ")

    def formula_legible(f):
        f = re.sub(r"^(of|ooow|msoxl):", "", f)
        # [.B3:.B4] -> B3:B4 ; [.$C$3] -> $C$3 ; [$Hoja2.A1] -> $Hoja2.A1
        return f.replace("[.", "[").replace(":.", ":").replace("[", "").replace("]", "")

    with zipfile.ZipFile(p) as z:
        raiz = ET.fromstring(z.read("content.xml"))
    salida, recortado = [], False
    for hoja in raiz.iter(T + "table"):
        salida.append(f"### Hoja: {hoja.get(T + 'name', 'sin nombre')}\n")
        datos, formulas, r = [], [], 0
        for fila in hoja.iter(T + "table-row"):
            rep_f = int(fila.get(T + "number-rows-repeated", "1"))
            celdas, c = [], 0
            for cel in fila:
                if cel.tag not in (T + "table-cell", T + "covered-table-cell"):
                    continue
                rep_c = int(cel.get(T + "number-columns-repeated", "1"))
                txt = texto_celda(cel)
                f = cel.get(T + "formula")
                for _ in range(min(rep_c, max_cols - c)):
                    c += 1
                    celdas.append(txt)
                    if f and r < max_filas:
                        for k in range(min(rep_f, max_filas - r)):
                            formulas.append(f"- {letra(c)}{r + 1 + k}: `{formula_legible(f)}`")
                if rep_c > max_cols - c and (txt or f):
                    recortado = True
                if c >= max_cols:
                    break
            for _ in range(min(rep_f, max_filas - r)):
                datos.append(list(celdas))
                r += 1
            if r >= max_filas:
                recortado |= any(any(x) for x in celdas)
                break
        while datos and not any(datos[-1]):
            datos.pop()
        if not datos:
            salida.append("*(hoja vacía)*\n")
            continue
        cols = max(len(f) for f in datos)
        while cols and not any(len(f) >= cols and f[cols - 1] for f in datos):
            cols -= 1
        salida.append("| fila | " + " | ".join(letra(c) for c in range(1, cols + 1)) + " |")
        salida.append("|---|" + "---|" * cols)
        for i, f in enumerate(datos, 1):
            f = (f + [""] * cols)[:cols]
            salida.append(f"| {i} | " + " | ".join(f) + " |")
        if formulas:
            salida.append("\n**Fórmulas:**\n")
            salida += formulas
        salida.append("")
    aviso = (f"hoja muy grande: solo se incluyen {max_filas} filas y {max_cols} columnas"
             if recortado else None)
    return "\n".join(salida), aviso


# Archivos comprimidos: ZIP con Python; RAR y 7z con herramientas del sistema
def extraer_comprimido(p: Path, destino: Path) -> str:
    """Devuelve "ok", "sin_herramienta" o "fallo"."""
    ext = p.suffix.lower()
    if ext == ".zip":
        with zipfile.ZipFile(p) as z:
            for k, info in enumerate(z.infolist()):
                if info.is_dir() or "__MACOSX" in info.filename:
                    continue
                rel = Path(*[x for x in Path(nombre_zip(info)).parts if x not in ("..", "/", "\\")])
                f = destino / f"{k:03d}" / rel.name
                f.parent.mkdir(parents=True, exist_ok=True)
                f.write_bytes(z.read(info))
        return "ok"
    candidatos = []
    if sys.platform == "win32":
        candidatos.append(["tar", "-xf", str(p), "-C", str(destino)])   # bsdtar de Windows 10/11
        for exe in (r"C:\Program Files\7-Zip\7z.exe", r"C:\Program Files (x86)\7-Zip\7z.exe"):
            candidatos.append([exe, "x", "-y", f"-o{destino}", str(p)])
    candidatos += [["bsdtar", "-xf", str(p), "-C", str(destino)],
                   ["7z", "x", "-y", f"-o{destino}", str(p)],
                   ["7zz", "x", "-y", f"-o{destino}", str(p)],
                   ["unrar", "x", "-o+", "-y", str(p), str(destino) + os.sep],
                   ["unar", "-q", "-f", "-o", str(destino), str(p)]]
    alguna = False
    for cmd in candidatos:
        if not (shutil.which(cmd[0]) or Path(cmd[0]).is_file()):
            continue
        alguna = True
        try:
            r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               timeout=300)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode == 0 and any(x.is_file() for x in destino.rglob("*")):
            return "ok"
    return "fallo" if alguna else "sin_herramienta"


COMPRIMIDOS = {".zip", ".rar", ".7z"}


def convertir(p: Path, tmp: Path, profundidad: int = 0):
    """Devuelve (markdown, aviso o None)."""
    ext = p.suffix.lower()
    try:
        if ext in PANDOC:
            import pypandoc
            media = Path(tempfile.mkdtemp(dir=tmp))
            anterior = os.getcwd()
            os.chdir(media)          # rutas de imagen relativas y sin espacios
            try:
                md = pypandoc.convert_file(str(p.resolve()), "gfm", format=PANDOC[ext],
                                           extra_args=["--wrap=none", "--extract-media=."])
            finally:
                os.chdir(anterior)
            md, _ = sustituir_imagenes(md, media)
            return md, (None if md.strip() else "documento vacío")
        if ext == ".pdf":
            return convertir_pdf(p)
        if ext == ".pptx":
            return convertir_pptx(p)
        if ext in (".xlsx", ".xlsm"):
            return convertir_xlsx(p)
        if ext == ".ods":
            return convertir_ods(p)
        if ext in (".doc", ".ppt", ".xls", ".pps", ".mdb"):
            return "", (f"formato antiguo de Office ({ext}) no admitido: pide al alumno "
                        "que lo guarde como .docx/.pptx/.xlsx, o revísalo a mano")
        if ext in TEXTO:
            contenido = leer_texto(p)
            valla = "````" if "```" in contenido else "```"
            return f"{valla}{TEXTO[ext]}\n{contenido.rstrip()}\n{valla}\n", None
        if ext in IMAGENES:
            if not USAR_OCR:
                return "*[imagen omitida]*\n", "imagen omitida (OCR desactivado)"
            if motor_ocr() is None:
                return "*[imagen omitida]*\n", "imagen no leída: OCR no instalado"
            if ext == ".svg":
                return "*[imagen SVG omitida]*\n", "imagen SVG no leída"
            return bloque_ocr(ocr_imagen(p.read_bytes())), "imagen leída con OCR: revisa el texto"
        if ext in COMPRIMIDOS and profundidad == 0:
            destino = Path(tempfile.mkdtemp(dir=tmp))
            estado = extraer_comprimido(p, destino)
            if estado == "sin_herramienta":
                return "", (f"{ext} no abierto: falta un descompresor (en LliureX ejecuta de "
                            "nuevo instalar.sh; en Windows instala 7-Zip)")
            if estado == "fallo":
                return "", f"{ext} dañado, con contraseña o sospechoso: revísalo a mano"
            partes, avisos = [], []
            # Nunca se siguen enlaces simbólicos (un comprimido podría apuntar a
            # archivos del sistema)
            for f in sorted(x for x in destino.rglob("*")
                            if x.is_file() and not x.is_symlink()
                            and not any(par.is_symlink() for par in x.relative_to(destino).parents
                                        if str(par) != "." and (destino / par).is_symlink())):
                if f.name.startswith(".") or f.name.lower() in ("thumbs.db", "desktop.ini"):
                    continue
                md, av = convertir(f, tmp, profundidad + 1)
                partes.append(f"#### {f.name}\n\n{md}")
                if av:
                    avisos.append(f"{f.name}: {av}")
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
def nombre_zip(info: zipfile.ZipInfo) -> str:
    """Nombre real de una entrada de ZIP. Los ZIP creados sin la marca UTF-8
    (algunos compresores de Windows o Linux) se leen como cp437 y los acentos
    saldrían mal ("PÃ©rez"), con lo que el anonimizador no reconocería el nombre."""
    nombre = info.filename
    if not info.flag_bits & 0x800:
        crudo = nombre.encode("cp437", errors="replace")
        for enc in ("utf-8", "cp1252"):
            try:
                return crudo.decode(enc)
            except UnicodeDecodeError:
                pass
    return nombre


def extraer_zip_seguro(origen: Path, base: Path):
    """Extrae el ZIP de Aules corrigiendo nombres y sin salir de 'base'."""
    base.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(origen) as z:
        for info in z.infolist():
            partes = [x for x in Path(nombre_zip(info).replace("\\", "/")).parts
                      if x not in ("..", "/", "") and not x.endswith(":")]
            if not partes or info.is_dir():
                continue
            destino = base.joinpath(*partes)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(z.read(info))


def recoger_archivos(origen: Path, tmp: Path):
    """Devuelve lista de (carpeta_raiz, ruta_relativa_dentro, ruta_en_disco)."""
    if origen.is_dir():
        base = origen
    else:
        base = tmp / "zip"
        extraer_zip_seguro(origen, base)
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
    ap.add_argument("--sin-ocr", action="store_true",
                    help="No leer imágenes ni PDF escaneados (más rápido)")
    ap.add_argument("--nia", action="store_true",
                    help="Borra también cualquier número de 8 cifras (NIA)")
    args = ap.parse_args()

    print(f"Anonimizador de Aules v{__version__} (en pruebas)")
    global USAR_OCR
    USAR_OCR = not args.sin_ocr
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
