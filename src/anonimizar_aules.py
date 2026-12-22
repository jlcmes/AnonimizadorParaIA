#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anonimizador de entregas de Moodle -> Markdown
=======================================================

Seudonimiza durante la corrección y anonimiza al terminar: cuando
preparar_notas devuelve los nombres a las notas, destruye la tabla y lo que
recibió la IA queda anónimo.

Coge el ZIP de "Descargar todas las entregas" de una tarea de Moodle y genera,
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

from idioma import L, carpeta_privada, traducir_etiquetas
from palabras_comunes import COMUNES

__version__ = "1.3"  # versión en pruebas
SCRIPT_DIR = Path(__file__).resolve().parent
PRIVADO_DIR = carpeta_privada(SCRIPT_DIR)

# "Nombre Apellidos_123456_assignsubmission_file_" (con o sin nombre de archivo detrás)
RE_ENTREGA = re.compile(
    r"^(?P<nombre>.+?)_(?P<id>\d+)_assignsubmission_(?P<plugin>[a-z]+)_?(?P<resto>.*)$"
)
# Con "Envíos anónimos" activado, Moodle pone "Participante 123456"
# (con grupos, delante va el nombre del grupo: "SMR1A-Participante 123456")
RE_PARTICIPANTE = re.compile(r"^(?:.*-)?(participante|participant)\s*(\d+)$", re.I)

PARTICULAS = {"de", "del", "la", "las", "los", "el", "y", "i", "da", "das",
              "do", "dos", "van", "von", "der", "di", "le", "san", "santa"}

# Con estas empieza un apellido compuesto (van der Berg -> vanderberg, al-Rashid -> alrashid)
PREFIJOS = PARTICULAS | {"dela", "al", "bin", "ben", "abu", "ter", "den", "du", "des", "della", "st",
                         "o", "ó", "mac", "mc", "ni", "ní"}
SUFIJOS = {"jr", "sr", "ii", "iii", "iv"}       # John Smith Jr.
# Palabras que, sueltas, casi nunca son el nombre aunque un alumno se llame así ("The" y Thế Anh).
# Con el resto del nombre al lado sí se sustituyen.
NO_SOLAS = PARTICULAS | SUFIJOS | {
    "the", "and", "for", "this", "that", "these", "with", "from", "you", "she", "her", "his", "our", "its",
    "not", "but", "was", "are", "has", "one", "two", "all", "any", "how", "who", "why", "out", "now", "new",
    "can", "an", "al", "so", "no", "go", "to", "in", "on", "at", "as", "is", "it", "he", "we", "me",
    "my", "us", "or", "of", "by", "if", "be", "am", "oh", "hi", "ok", "un", "mi", "tu", "su", "se", "lo",
    "yo", "ya", "es", "en", "si", "ha", "que", "por", "una", "con", "sin", "els", "les", "amb", "per"}
# Letras que Unicode no separa en letra + signo
SIN_SIGNO = str.maketrans("łŁøØđĐðÐıħĦ", "lLoOdDdDihH")
# Otra forma habitual de escribirlas: Müller -> Mueller, Søren -> Soeren, Weiß -> Weiss
EN_DOS_LETRAS = {"ü": "ue", "ö": "oe", "ä": "ae", "ß": "ss", "ø": "oe", "å": "aa", "æ": "ae", "þ": "th",
                 "Ü": "Ue", "Ö": "Oe", "Ä": "Ae", "Ø": "Oe", "Å": "Aa", "Æ": "Ae", "Þ": "Th"}
APOSTROFOS = "'’‘ʻʼ`´"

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
                   if unicodedata.category(c) != "Mn").translate(SIN_SIGNO)


def clave(nombre: str) -> str:
    return " ".join(sin_tildes(nombre).lower().replace(",", " ").split())


def _variantes():
    """Para cada letra base, todas sus formas con tilde, diéresis, cedilla...
    (latín, griego y cirílico): así "Ștefan", "Țurcanu" o "Gonçal" se
    reconocen aunque en el texto se escriban con o sin el signo."""
    v = {}
    for cp in [*range(0xC0, 0x250), *range(0x370, 0x500), *range(0x1E00, 0x1F00)]:
        ch = chr(cp)
        if not ch.isalpha() or ch != ch.lower() or len(ch.upper()) != 1:
            continue
        base = sin_tildes(ch)
        if len(base) == 1 and base != ch:
            v.setdefault(base, set()).add(ch)
    v["i"].add("İ")              # turco: en minúscula son dos caracteres, y el bucle no la recoge
    return {b: b + "".join(sorted(s)) for b, s in v.items()}


VARIANTES = _variantes()
# "l·l" valenciana: Col·lado se escribe también Col.lado, Col-lado o Collado
PUNTO_VOLADO = "[·.•-]?"
# O'Brien se escribe también O’Brien u OBrien
APOSTROFO = f"[{APOSTROFOS}]?"


def clase(ch: str, solo_mayus: bool = False) -> str:
    """Clase regex que acepta la letra con o sin tilde (y en mayúscula/minúscula)."""
    base = sin_tildes(ch).lower()
    chars = set()
    for c in VARIANTES.get(base, base):
        if len(c.upper()) == 1:
            chars.add(c.upper())
        if not solo_mayus:
            chars.add(c)
    return "[" + "".join(re.escape(c) for c in sorted(chars or {ch})) + "]"


def clase_minuscula(ch: str) -> str:
    base = sin_tildes(ch).lower()
    return "[" + "".join(sorted(c for c in VARIANTES.get(base, base) if c == c.lower())) + "]"


def _caracter(ch: str, solo_mayus: bool = False) -> str:
    if ch.isalpha():
        return clase(ch, solo_mayus)
    return PUNTO_VOLADO if ch == "·" else APOSTROFO if ch == "'" else re.escape(ch)


def patron_flexible(palabra: str, primera_mayus: bool) -> str:
    return clase(palabra[0], primera_mayus) + "".join(_caracter(ch) for ch in palabra[1:])


NO_LETRA_ANTES = r"(?<![^\W\d_])"
NO_LETRA_DESPUES = r"(?![^\W\d_])"


RE_PALABRA = re.compile(r"[^\W\d_]{4,}")
# Palabra de un nombre de archivo (con la l·l valenciana o un apóstrofo dentro)
RE_PALABRA_FN = re.compile(rf"[^\W\d_](?:[^\W\d_]|[·{APOSTROFOS}](?=[^\W\d_]))*")
RE_TOKEN = re.compile(r"[^\W\d_]+(?:[·'][^\W\d_]+)*")


def tokens(texto: str):
    return [t for t in RE_TOKEN.findall(texto)
            if t.lower() not in PARTICULAS]


def norma(palabra: str) -> str:
    """Forma de comparar palabras: sin tildes, en minúsculas y sin punto volado ni apóstrofo."""
    return re.sub(rf"[·.•{APOSTROFOS}-]", "", sin_tildes(palabra).lower())


def sin_caja(ch: str) -> bool:
    """¿Es de un alfabeto sin mayúsculas? (chino, japonés, coreano, árabe, hebreo, hindi...)"""
    return ch >= "\u0590" and ch.isalpha() and ch.lower() == ch.upper()


def normalizar_nombre(nombre: str) -> str:
    """Un solo tipo de apóstrofo; y si Moodle lo ha quitado (OMalley), se vuelve a poner.
    Si delante va el grupo ("SMR 1A-Juan Pérez"), se quita."""
    nombre = unicodedata.normalize("NFC", nombre)
    nombre = re.sub(r"^[^-]*\d[^-]*-\s*(?=[^\W\d_])", "", nombre)
    nombre = re.sub(rf"(?<=[^\W\d_])[{APOSTROFOS}](?=[^\W\d_])", "'", nombre)
    return re.sub(r"(?<![^\W\d_])([OD])(?=[A-Z][a-z])", r"\1'", nombre)


def otras_formas(nombre: str):
    """El mismo nombre como se escribe a veces: Mueller por Müller, Minjun por Min-jun."""
    formas = ["".join(EN_DOS_LETRAS.get(c, c) for c in nombre),
              "".join(EN_DOS_LETRAS[c] if c in "ßæÆþÞ" else c for c in nombre),
              re.sub(r"(?<=[^\W\d_])-(?=[^\W\d_])", "", nombre)]
    return [f for f in formas if f != nombre]


def palabras_nombre(nombre: str):
    """Palabras del nombre sin partículas ni "Jr."... salvo que la partícula sea el
    propio nombre o apellido: An Do, Kevin Le, Van Nguyen."""
    todas = [t for t in RE_TOKEN.findall(nombre)
             if not sin_caja(t[0]) and sin_tildes(t).lower() not in SUFIJOS]
    if len(todas) == 1:
        return todas
    return [t for i, t in enumerate(todas) if t.lower() not in PARTICULAS
            or (t[0].isupper() and (i == len(todas) - 1
                                    or (i == 0 and t.lower() in ("van", "do", "le", "di"))))]


def apellido_junto(nombre: str):
    """Apellido compuesto, todo junto: Lars van der Berg -> vanderBerg"""
    w = [t for t in RE_TOKEN.findall(nombre.split(",", 1)[0]) if sin_tildes(t).lower() not in SUFIJOS]
    for i, t in enumerate(w[:-1]):
        if t.lower() in PREFIJOS and (i > 0 or "," in nombre):
            return "".join(w[i:])
    return None


def literales(nombre: str):
    """Nombres en alfabetos sin mayúsculas: se buscan tal cual, también pegados a otras
    letras, porque el chino o el japonés no separan las palabras."""
    partes = [p for p in re.split(r"[\s,]+", nombre) if p]
    if not any(sin_caja(p[0]) for p in partes):
        return []
    formas = [r"[ \t,]*".join(re.escape(p) for p in partes)] if len(nombre) > 1 else []
    for p in partes:
        asiatico = all("\u2e80" <= c <= "\ud7af" for c in p)
        if sin_caja(p[0]) and len(p) >= (2 if asiatico else 3):
            formas.append(re.escape(p[0]) + r"[ \t]*" + re.escape(p[1:]) if asiatico else re.escape(p))
            if asiatico and len(p) == 3:       # 李小龙 -> 小龙 (sin el apellido)
                formas.append(re.escape(p[1:]))
    return formas


def trozos_camel(w: str):
    """'TrabajoJuanPerez' -> ['Trabajo', 'Juan', 'Perez']"""
    partes, ini = [], 0
    for i in range(1, len(w)):
        if w[i - 1].islower() and w[i].isupper():
            partes.append(w[ini:i])
            ini = i
    partes.append(w[ini:])
    return partes


# --------------------------------------------------------------------------
# Anonimizador
# --------------------------------------------------------------------------
class Anonimizador:
    def __init__(self, alumnos: dict, borrar_nia: bool):
        """alumnos: {codigo: nombre_completo}"""
        alumnos = {c: normalizar_nombre(n) for c, n in alumnos.items()}
        self.reglas = []  # (regex compilada, reemplazo, palabras que no se tocan)

        # 1) Datos con formato fijo (antes que los nombres: los emails llevan nombres)
        self.reglas += [
            (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "[EMAIL]"),
            (re.compile(r"(?<![\w])[XYZxyz][\s-]?\d{7}(?:[\s-]?[A-Z]|-?[a-z])(?![\w])"), "[DNI]"),
            (re.compile(r"(?<![\w])\d{8}(?:[\s-]?[A-Z]|-?[a-z])(?![\w])"), "[DNI]"),        # pero no "10000000 a year"
            (re.compile(r"(?<![\w.])\d{2}\.\d{3}\.\d{3}[\s-]?[A-Za-z](?![\w])"), "[DNI]"),   # 12.345.678-Z
            (re.compile(r"(?<![\w-])\d{3}-\d{2}-\d{4}(?![\w-])"), "[DNI]"),                    # EE. UU.: 078-05-1120
            (re.compile(r"(?<![\d+])(?:\+34[\s-]?)?[6789]\d{2}(?:[\s-]?\d{3}[\s-]?\d{3}|(?:[\s-]?\d{2}){3})(?!\d)"), "[TELEFONO]"),
            (re.compile(r"(?<![\d+])(?:\+34[\s-]?)?[6789]\d[\s-]\d{3}(?:[\s-]?\d{2}){2}(?!\d)"), "[TELEFONO]"),  # 96 123 45 67
            # EE. UU.: (555) 123-4567, 555.123.4567. Con solo espacios no: "256 512 1024" es una lista
            (re.compile(r"(?<![\w.+-])(?:1[ .-])?(?:\(\d{3}\)[ .-]?\d{3}[ .-]|\d{3}[ .-]\d{3}[.-])\d{4}(?![\w-])"), "[TELEFONO]"),
            (re.compile(r"(?<![\w.+])\+\d(?:[ ().-]{0,2}\d){7,14}(?!\d)"), "[TELEFONO]"),  # +44 20 7946 0958
            # 07700 900123, 020 7946 0958, 0412 345 678, 06 12 34 56 78 (y no binario: 0101 010 1010)
            (re.compile(r"(?<![\w.])(?=[01 .-]{0,12}[2-9])0(?:\d{4}[ -]\d{6}|\d{2}[ -]\d{4}[ -]\d{4}|"
                        r"\d{3}[ -]\d{3}[ -]\d{3,4}|\d(?:[ .-]\d{2}){4})(?![\w-])"), "[TELEFONO]"),
        ]
        if borrar_nia:
            self.reglas.append((re.compile(r"(?<!\d)\d{8}(?!\d)"), "[NIA]"))
        self.reglas = [(rx, rep, ()) for rx, rep in self.reglas]
        formas = {}                            # 王伟, अनीता शर्मा...
        for codigo, nombre in alumnos.items():
            for f in literales(nombre):
                formas.setdefault(f, set()).add(codigo)
        for f, cods in sorted(formas.items(), key=lambda x: (-len(x[0]), x[0])):
            self.reglas.append((re.compile(f), f"[{next(iter(cods))}]" if len(cods) == 1 else "[ALUMNO]", ()))

        # 2) Usuarios / nombres pegados: juanperez, juan.perez, jperez, jperezgarcia...
        pegados = {}
        # 3) Palabras sueltas del nombre (solo si van en mayúscula inicial o todo mayúsculas)
        duenos = {}
        self.pares = {}   # nombre+apellido juntos, para nombres de archivo (AnDoEssay)
        propias = {}      # codigo -> palabras de su nombre (2 letras o más)
        duenos_n = {}     # palabra normalizada -> códigos
        for codigo, nombre in [(c, f) for c, n in alumnos.items() for f in [n, *otras_formas(n)]]:
            nombres, apellidos = self._partes(nombre)
            suyas = nombres + apellidos
            suyas += [x for t in suyas if "'" in t for x in t.split("'") if len(x) >= 4]   # D'Angelo -> Angelo
            junto = apellido_junto(nombre)
            for t in suyas + ([junto] if junto else []):
                k = sin_tildes(t).lower()
                if len(t) >= 2 and k not in PARTICULAS:
                    duenos.setdefault(k, set()).add(codigo)
                if len(t) >= 2:
                    if k not in propias.setdefault(codigo, []):
                        propias[codigo].append(k)
                    duenos_n.setdefault(norma(t), set()).add(codigo)
            for i, (noms, aps) in enumerate(self._ordenes(nombre, nombres, apellidos)):
                for pat, raro, con_inicial in self._pegados(noms, aps):
                    # Los menos habituales van detrás: jgarcia es antes Javier García que Juan Pérez García
                    nivel = 1 if i or raro else 0
                    antes = pegados.get(pat)
                    if not antes or antes[0] > nivel:
                        pegados[pat] = (nivel, codigo, raro, con_inicial)
                    elif antes[0] == nivel and antes[1] != codigo:   # jperez: ¿Juan o Jorge Pérez?
                        pegados[pat] = (nivel, "ALUMNO", raro, con_inicial)
                if noms and aps:
                    for par in (noms[0] + aps[0], aps[0] + noms[0]):
                        self.pares.setdefault(norma(par), set()).add(codigo)
            if junto and len(junto) >= 6:      # alrashid, vanderberg: tampoco en minúsculas es otra palabra
                pegados.setdefault(patron_flexible(sin_tildes(junto).lower(), False), (1, codigo, True, False))
        # Un usuario con inicial no puede ser una palabra corriente ("along" y Amy Long)
        # ni el nombre de otro alumno ("martina" y Martin A.)
        no_usuario = COMUNES | set(duenos)
        pegados = sorted(pegados.items(), key=lambda x: (x[1][0], -len(x[0])))
        for pat, (_, codigo, _, con_inicial) in pegados:
            self.reglas.append((re.compile(NO_LETRA_ANTES + pat + NO_LETRA_DESPUES),
                                f"[{codigo}]", no_usuario if con_inicial else ()))
        # En el texto OCR los separadores se pierden ("C:\\Users\\jperez" -> "lUsersjperez"):
        # allí los usuarios se buscan también pegados a otras letras.
        self.pegados_ocr = [(re.compile(pat), f"[{codigo}]", no_usuario if con_inicial else ())
                            for pat, (_, codigo, raro, con_inicial) in pegados if not raro]

        # Nombre y apellidos seguidos, escritos como sea (también en minúsculas:
        # "juan pérez", "pérez garcía, juan"). Cada palabra sola en minúsculas
        # no se toca (podría ser una palabra corriente: rosa, blanco, pilar...).
        parts = "|".join(patron_flexible(x, False)
                         for x in sorted(PARTICULAS, key=lambda x: (-len(x), x)))
        sep = r"(?:[ \t,-]+(?:" + parts + r"|[A-Za-z]\.)" + NO_LETRA_DESPUES + r")*[ \t,-]+"
        self.duenos_n = duenos_n
        self.secuencias = []
        for codigo, ks in propias.items():
            alt = "|".join(patron_flexible(k, False) for k in sorted(ks, key=lambda x: (-len(x), x)))
            self.secuencias.append((re.compile(
                NO_LETRA_ANTES + f"(?:{alt})(?:{sep}(?:{alt}))+" + NO_LETRA_DESPUES), codigo))

        self.pares = {k: f"[{next(iter(c))}]" if len(c) == 1 else "[ALUMNO]" for k, c in self.pares.items()}
        self.reglas_palabras = []
        for tok, cods in sorted(duenos.items(), key=lambda x: -len(x[0])):
            reemplazo = f"[{next(iter(cods))}]" if len(cods) == 1 else "[ALUMNO]"
            normal = patron_flexible(tok, True)                       # Pérez / PÉREZ
            mayus = "".join(_caracter(c, True) for c in tok)          # PEREZ
            if len(tok) == 2:                                         # Li, Ng; pero no LI ni li
                mayus = normal = clase(tok[0], True) + clase_minuscula(tok[1])
            self.reglas_palabras.append((re.compile(
                NO_LETRA_ANTES + f"(?:{mayus}|{normal})" + NO_LETRA_DESPUES), reemplazo, NO_SOLAS))

        # Para nombres de archivo: cualquier palabra del nombre, sin importar mayúsculas
        self.tokens_ci = {}
        for t, c in duenos.items():
            if len(t) < 3 or t in NO_SOLAS:
                continue
            rep = f"[{next(iter(c))}]" if len(c) == 1 else "[ALUMNO]"
            self.tokens_ci[t] = rep
            self.tokens_ci.setdefault(norma(t), rep)
        # ...y, si tienen 4 letras o más, también dentro de otra palabra (practicajuanperez.pdf)
        self.largos = sorted((t for t in self.tokens_ci if len(t) >= 4), key=lambda x: (-len(x), x))

        # Para el texto OCR: nombres con hasta 1-2 letras mal leídas
        self.aprox = {t: (f"[{next(iter(c))}]" if len(c) == 1 else "[ALUMNO]")
                      for t, c in duenos.items() if len(t) >= 4}

        part = r"(?:[ \t,]+(?:de|del|la|las|los|y|i|DE|DEL|LA|LAS|LOS|[A-Z]\.?))*[ \t,]+"   # y "[A101] Q. [A101]"
        self.colapsar = re.compile(r"\[(A\d+|ALUMNO)\](?:" + part + r"\[\1\])+")
        self.mixto1 = re.compile(r"\[ALUMNO\]" + part + r"\[(A\d+)\]")
        self.mixto2 = re.compile(r"\[(A\d+)\]" + part + r"\[ALUMNO\]")

    @staticmethod
    def _partes(nombre: str):
        if "," in nombre:                      # "Apellidos, Nombre"
            ap, nom = nombre.split(",", 1)
            return palabras_nombre(nom), palabras_nombre(ap)
        t = palabras_nombre(nombre)                     # "Nombre Apellido1 Apellido2"
        if len(t) >= 3:
            return t[:-2], t[-2:]
        if len(t) == 2:
            return t[:1], t[1:]
        return t, []

    @staticmethod
    def _ordenes(nombre, nombres, apellidos):
        """Órdenes posibles del nombre: el normal y, por si Moodle lo da como
        "Apellido1 Apellido2 Nombre", el inverso."""
        ordenes = [(nombres, apellidos)]
        t = palabras_nombre(nombre)
        if "," not in nombre and len(t) in (2, 3):
            ordenes.append((t[-1:], t[:-1]))
        if "," not in nombre and len(t) >= 3:  # John Quincy Public -> jpublic
            ordenes.append((t[:1], t[-1:]))
        if "," not in nombre and len(t) >= 4:  # Nguyễn Thị Minh Khai -> knguyen
            ordenes.append((t[-1:], t[:1]))
        junto = apellido_junto(nombre)
        if junto and nombres:
            ordenes.append((nombres[:1], [junto]))
        return ordenes

    @staticmethod
    def _pegados(nombres, apellidos):
        if not (nombres and apellidos):
            return []
        n = sin_tildes(nombres[0]).lower()
        s1 = sin_tildes(apellidos[0]).lower()
        s2 = sin_tildes(apellidos[1]).lower() if len(apellidos) > 1 else None
        sep = r"[._-]?"
        cola = f"(?:{sep}{patron_flexible(s2, False)})?" if s2 else ""
        nf, sf = patron_flexible(n, False), patron_flexible(s1, False)
        pats = []                              # (patrón, ¿poco habitual?, ¿con inicial?)
        if len(n + s1) >= 5:
            pats.append((nf + sep + sf + cola, False, False))
            pats.append((sf + sep + nf, True, False))                   # perezjuan
        else:
            pats.append((nf + "[._-]" + sf, True, False))               # an.do
        if len(s1) >= 4:
            pats.append((clase(n[0]) + sep + sf + cola, False, True))
            if len(nombres) >= 2:              # María José García -> mjgarcia
                pats.append((clase(n[0]) + sep + clase(sin_tildes(nombres[1])[0]) + sep + sf + cola, False, True))
        else:                                  # kle, mkim: muy cortos; solo si se ve que es un usuario
            u = clase(n[0]) + sf
            pats.append((rf"(?:(?<=[\\/@]){u}|{u}(?=\d)" + (f"|{clase(n[0])}[._]{sf})" if len(s1) == 3 else ")"),
                         True, True))
        # smithj, emilyj. Con estas iniciales hace falta el punto: si no, puede ser un
        # plural u otro nombre (marks, martina, mario, perez)
        for largo, pat, ini in ((s1, sf, n[0]), (n, nf, s1[0])):
            if len(largo) >= 4:
                pats.append((pat + ("[._-]" if ini in "aeosz" else sep) + clase(ini), True, True))
        return pats

    def _secuencia(self, m, codigo, n):
        """Reemplazo de "juan pérez": el código si solo hay un alumno con todas
        esas palabras; [ALUMNO] si hay varios."""
        cods = None                            # alumnos que tienen TODAS esas palabras
        ws = re.split(r"[ \t,-]+", m.group(0))
        # "do an" no es An Do: con palabras tan corrientes, solo si van en mayúscula
        if all(w.lower() in NO_SOLAS for w in ws) and any(w[:1].islower() for w in ws):
            return m.group(0)
        for w in ws:
            k = norma(w)
            if k and k not in PARTICULAS and k in self.duenos_n:
                cods = self.duenos_n[k] if cods is None else cods & self.duenos_n[k]
        n[0] += 1
        return f"[{codigo}]" if not cods or len(cods) == 1 else "[ALUMNO]"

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
            if k in COMUNES:                   # "More" no es "Moore" mal leído
                return w
            # confusiones típicas del OCR: ñ->fi, m->rn, d->cl, i->l/1
            k2 = k.replace("fi", "n").replace("rn", "m").replace("cl", "d").replace("1", "i")
            for tok, rep in self.aprox.items():
                tope = 1 if len(tok) <= 6 else 2
                if min(self._distancia(k, tok, tope), self._distancia(k2, tok, tope)) <= tope:
                    n[0] += 1
                    return rep
            return w

        def bloque(m):
            b = m.group(1)
            for rx, rep, no in self.pegados_ocr:
                b, k = self._sustituir(rx, rep, no, b)
                n[0] += k
            return RE_PALABRA.sub(palabra, b)
        texto = re.sub(re.escape(OCR_INI) + r"(.*?)" + re.escape(OCR_FIN), bloque, texto, flags=re.S)
        return texto, n[0]

    def nombre_archivo(self, nombre: str) -> str:
        """Los nombres de archivo suelen ir en minúsculas (entrega_marta.odt):
        además de las reglas normales, se sustituye cualquier palabra del nombre
        del alumno sin importar mayúsculas."""
        return self(FN_INI + nombre + FN_FIN)[0]

    def _palabra_fn(self, w: str, n) -> str:
        k = sin_tildes(w).lower()
        rep = self.tokens_ci.get(k) or self.tokens_ci.get(norma(w))
        if rep:
            n[0] += 1
            return rep
        if len(k) != len(w) or k in COMUNES:
            return w
        salida, i = [], 0
        while i < len(k):
            for tok in self.largos:
                if k.startswith(tok, i):
                    salida.append(self.tokens_ci[tok])
                    n[0] += 1
                    i += len(tok)
                    break
            else:
                salida.append(w[i])
                i += 1
        return "".join(salida)

    def _nombres_archivo(self, texto: str):
        n = [0]

        def palabra(m):
            w = m.group(0)
            if len(w) < 3:
                return w
            rep = self.tokens_ci.get(norma(w))
            if rep:
                n[0] += 1
                return rep
            ts = [t for x in re.split(f"([{APOSTROFOS}])", w) for t in trozos_camel(x)]
            # IanMcDonaldEssay: primero se prueban los trozos juntos (McDonald) y luego sueltos
            salida, i = [], 0
            while i < len(ts):
                j, rep = next(((j, r) for j in range(len(ts), i + 1, -1) for k in [norma("".join(ts[i:j]))]
                               for r in [self.pares.get(k) or self.tokens_ci.get(k)] if r), (0, ""))
                if j:
                    salida.append(rep)
                    n[0] += 1
                    i = j
                else:
                    salida.append(self._palabra_fn(ts[i], n))
                    i += 1
            return "".join(salida)

        def bloque(m):
            return RE_PALABRA_FN.sub(palabra, m.group(1))
        texto = re.sub(re.escape(FN_INI) + r"(.*?)" + re.escape(FN_FIN), bloque, texto, flags=re.S)
        return texto, n[0]

    @staticmethod
    def _sustituir(rx, rep, no, texto: str):
        """Como rx.subn, pero deja como están las palabras de «no»."""
        n = [0]

        def f(m):
            w = m.group(0).lower()
            if (w if no is NO_SOLAS else sin_tildes(w)) in no:
                return m.group(0)
            n[0] += 1
            return rep
        return rx.sub(f, texto), n[0]

    def __call__(self, texto: str):
        # (la minúscula de "İ" en otros programas son dos caracteres: i + punto)
        texto = unicodedata.normalize("NFC", texto).replace("i\u0307", "i")
        total = 0
        for rx, rep, no in self.reglas:
            texto, n = self._sustituir(rx, rep, no, texto)
            total += n
        cuenta = [0]
        for rx, codigo in self.secuencias:
            texto = rx.sub(lambda m, c=codigo: self._secuencia(m, c, cuenta), texto)
        total += cuenta[0]
        for rx, rep, no in self.reglas_palabras:
            texto, n = self._sustituir(rx, rep, no, texto)
            total += n
        texto, n = self._aproximado(texto)
        total += n
        texto, n = self._nombres_archivo(texto)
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
FN_INI, FN_FIN = "\u2063FN\u2063", "\u2063/FN\u2063"        # nombres de archivo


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


def bloque_ocr(texto: str, titulo: str = L("Imagen")) -> str:
    if not texto:
        return L("*[{} sin texto]*", titulo.lower())
    lineas = "\n".join("> " + l for l in texto.splitlines())
    return (L("\n> **{}** (texto obtenido por OCR, puede contener errores):\n>\n{}{}{}\n", titulo, OCR_INI, lineas, OCR_FIN))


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
        f = (base / ruta).resolve() if base and ruta and "://" not in ruta else None
        # solo imágenes extraídas del propio documento (nunca rutas como /home/...)
        if f and f.is_file() and base.resolve() in f.parents:
            n[0] += 1
            return bloque_ocr(ocr_imagen(f.read_bytes()))
        return L("*[imagen omitida]*")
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
        if d.needs_pass:
            return "", L("PDF protegido con contraseña: revísalo a mano")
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
        return md, L("{} página(s) escaneada(s) sin leer (OCR desactivado)", len(sin_texto))
    if motor_ocr() is None:
        return md, L("{} página(s) escaneada(s): OCR no instalado, ejecuta de nuevo el instalador", len(sin_texto))
    partes = []
    with pymupdf.open(str(p)) as d:
        for i in sin_texto:
            png = d[i].get_pixmap(dpi=200).tobytes("png")
            partes.append(bloque_ocr(ocr_imagen(png), L("Página {} escaneada", i + 1)))
    md = (md.strip() + "\n\n" if md.strip() else "") + "\n".join(partes)
    return md, L("{} página(s) leída(s) con OCR: revisa que el texto sea correcto", len(sin_texto))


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
        salida.append(L("### Diapositiva {}\n", num))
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
                                  else L("*[imagen omitida]*"))
                except Exception:  # noqa: BLE001
                    salida.append(L("*[imagen omitida]*"))
        if slide.has_notes_slide:
            notas = slide.notes_slide.notes_text_frame.text.strip()
            if notas:
                salida.append(L("*Notas del orador:* {}\n", notas))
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
        salida.append(L("### Hoja: {}\n", ws.title))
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
            salida.append(L("*(hoja vacía)*\n"))
            continue
        cab = [get_column_letter(c) for c in range(1, cols + 1)]
        salida.append(L("| fila | ") + " | ".join(cab) + " |")
        salida.append("|---|" + "---|" * cols)
        for r, fila in enumerate(datos, 1):
            salida.append(f"| {r} | " + " | ".join(fila) + " |")
        formulas = [f"- {c.coordinate}: `{c.value}`" for fila in wf.iter_rows(
                        min_row=1, max_row=filas, max_col=cols)
                    for c in fila if isinstance(c.value, str) and c.value.startswith("=")]
        if formulas:
            salida.append(L("\n**Fórmulas** (Excel las guarda con nombres en inglés: SUM = SUMA):\n"))
            salida += formulas
        salida.append("")
    aviso = (L("hoja muy grande: solo se incluyen {} filas y {} columnas", max_filas, max_cols)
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
        salida.append(L("### Hoja: {}\n", hoja.get(T + 'name', L("sin nombre"))))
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
            salida.append(L("*(hoja vacía)*\n"))
            continue
        cols = max(len(f) for f in datos)
        while cols and not any(len(f) >= cols and f[cols - 1] for f in datos):
            cols -= 1
        salida.append(L("| fila | ") + " | ".join(letra(c) for c in range(1, cols + 1)) + " |")
        salida.append("|---|" + "---|" * cols)
        for i, f in enumerate(datos, 1):
            f = (f + [""] * cols)[:cols]
            salida.append(f"| {i} | " + " | ".join(f) + " |")
        if formulas:
            salida.append("\n**Fórmulas:**\n")
            salida += formulas
        salida.append("")
    aviso = (L("hoja muy grande: solo se incluyen {} filas y {} columnas", max_filas, max_cols)
             if recortado else None)
    return "\n".join(salida), aviso


# Límites contra "bombas" de compresión (ZIP pequeños que ocupan gigas al abrirlos)
MAX_ZIP_AULES = 8 * 1024 ** 3        # todo el ZIP de Moodle descomprimido
MAX_COMPRIMIDO = 1024 ** 3           # un comprimido dentro de una entrega
MAX_ENTRADAS = 20000


def zip_razonable(z: zipfile.ZipFile, maximo: int) -> bool:
    infos = z.infolist()
    return len(infos) <= MAX_ENTRADAS and sum(i.file_size for i in infos) <= maximo


def copiar_entrada(z: zipfile.ZipFile, info: zipfile.ZipInfo, destino: Path):
    """Extrae una entrada sin cargarla entera en memoria."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    with z.open(info) as origen, destino.open("wb") as f:
        shutil.copyfileobj(origen, f, 1024 * 1024)


# Archivos comprimidos: ZIP con Python; RAR y 7z con herramientas del sistema
def extraer_comprimido(p: Path, destino: Path) -> str:
    """Devuelve "ok", "sin_herramienta" o "fallo"."""
    ext = p.suffix.lower()
    if ext == ".zip":
        try:
            with zipfile.ZipFile(p) as z:
                if not zip_razonable(z, MAX_COMPRIMIDO):
                    return "fallo"
                for k, info in enumerate(z.infolist()):
                    if info.is_dir() or "__MACOSX" in info.filename:
                        continue
                    nombre = Path(nombre_zip(info).replace("\\", "/")).name
                    if nombre in ("", ".", ".."):
                        continue
                    copiar_entrada(z, info, destino / f"{k:03d}" / nombre)
        except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError, ValueError):
            return "fallo"                    # dañado, con contraseña o método no admitido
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
                                           # --sandbox: pandoc no descarga imágenes de
                                           # internet ni lee otros archivos del ordenador
                                           extra_args=["--wrap=none", "--extract-media=.",
                                                       "--sandbox"])
            finally:
                os.chdir(anterior)
            md, _ = sustituir_imagenes(md, media)
            return md, (None if md.strip() else L("documento vacío"))
        if ext == ".pdf":
            return convertir_pdf(p)
        if ext == ".pptx":
            return convertir_pptx(p)
        if ext in (".xlsx", ".xlsm"):
            return convertir_xlsx(p)
        if ext == ".ods":
            return convertir_ods(p)
        if ext in (".doc", ".ppt", ".xls", ".pps", ".mdb"):
            return "", (L("formato antiguo de Office ({}) no admitido: pide al alumno que lo guarde como "
                          ".docx/.pptx/.xlsx, o revísalo a mano", ext))
        if ext in TEXTO:
            contenido = leer_texto(p)
            valla = "````" if "```" in contenido else "```"
            return f"{valla}{TEXTO[ext]}\n{contenido.rstrip()}\n{valla}\n", None
        if ext in IMAGENES:
            if not USAR_OCR:
                return L("*[imagen omitida]*\n"), L("imagen omitida (OCR desactivado)")
            if motor_ocr() is None:
                return L("*[imagen omitida]*\n"), L("imagen no leída: OCR no instalado")
            if ext == ".svg":
                return L("*[imagen SVG omitida]*\n"), L("imagen SVG no leída")
            return bloque_ocr(ocr_imagen(p.read_bytes())), L("imagen leída con OCR: revisa el texto")
        if ext in COMPRIMIDOS and profundidad == 0:
            destino = Path(tempfile.mkdtemp(dir=tmp))
            estado = extraer_comprimido(p, destino)
            if estado == "sin_herramienta":
                return "", (L("{} no abierto: falta un descompresor (en LliureX ejecuta de nuevo instalar.sh; "
                              "en Windows instala 7-Zip)", ext))
            if estado == "fallo":
                return "", L("{} dañado, con contraseña o sospechoso: revísalo a mano", ext)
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
                partes.append(f"#### {FN_INI}{f.name}{FN_FIN}\n\n{md}")
                if av:
                    avisos.append(f"{FN_INI}{f.name}{FN_FIN}: {av}")
            return "\n".join(partes), ("; ".join(avisos) or None)
        return "", L("formato {} no convertido: revísalo a mano", ext or L("sin extensión"))
    except Exception as e:  # noqa: BLE001
        # el mensaje puede llevar rutas con nombres: se anonimiza como un nombre de archivo
        return "", L("error al convertir ({}{}: {}{})", FN_INI, type(e).__name__, e, FN_FIN)


# --------------------------------------------------------------------------
# Tabla de códigos (privada, una por tarea)
# --------------------------------------------------------------------------
def codigos_aleatorios(n: int):
    if n > 900:
        sys.exit(L("Demasiados alumnos en una sola tarea (máximo 900)."))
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
        w.writerow(["codigo", "alumno", "id"])
        w.writerows(sorted(filas, key=lambda r: clave(r[1])))


def preguntar_si_por_defecto(texto: str) -> bool:
    """Como preguntar_si, pero Intro (o sin consola) cuenta como SÍ."""
    if not sys.stdin or not sys.stdin.isatty():
        return True
    try:
        return input(texto + L(" (S/n): ")).strip().lower() not in ("n", "no")
    except EOFError:
        return True


def preguntar_si(texto: str) -> bool:
    if not sys.stdin or not sys.stdin.isatty():
        return False
    try:
        return input(texto + L(" (s/N): ")).strip().lower() in ("s", "si", "sí", "y", "yes")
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
    print(L("\nBorrando {} tabla(s) de correspondencia con más de {} días:", len(viejas), dias))
    for t in viejas:
        borrado_seguro(t)
        print("   -", t.name, L("(borrada)"))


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
    """Extrae el ZIP de Moodle corrigiendo nombres y sin salir de 'base'."""
    base.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(origen) as z:
        if not zip_razonable(z, MAX_ZIP_AULES):
            sys.exit(L("[X] El ZIP es demasiado grande al descomprimirlo (o está manipulado)."))
        for info in z.infolist():
            partes = [x for x in Path(nombre_zip(info).replace("\\", "/")).parts
                      if x not in ("..", ".", "/", "") and not x.endswith(":")]
            if not partes or info.is_dir():
                continue
            destino = base.joinpath(*partes)
            if destino.is_dir():
                continue
            copiar_entrada(z, info, destino)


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
        if f.is_file() and not f.is_symlink() and "__MACOSX" not in f.parts:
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
    ap = argparse.ArgumentParser(description=L("Anonimiza entregas de Moodle y las pasa a Markdown."))
    ap.add_argument("origen", help=L("ZIP descargado de Moodle (o carpeta ya descomprimida)"))
    ap.add_argument("-o", "--salida", help=L("Carpeta de salida (por defecto, junto al ZIP)"))
    ap.add_argument("--dias", type=int, default=30,
                    help=L("Borra las tablas privadas con más de N días (por defecto 30; 0 = no borrar)"))
    ap.add_argument("--sin-ocr", action="store_true",
                    help=L("No leer imágenes ni PDF escaneados (más rápido; las imágenes se omiten)"))
    ap.add_argument("--con-ocr", action="store_true",
                    help=L("Leer imágenes y PDF escaneados sin preguntar"))
    ap.add_argument("--nia", action="store_true",
                    help=L("Borra también cualquier número de 8 cifras (NIA)"))
    ap.add_argument("--lang", "--idioma", choices=["es", "en"],   # lo lee idioma.py al arrancar
                    help=L("Idioma del programa: es o en (por defecto, el del ordenador)"))
    args = ap.parse_args()

    print(L("Anonimizador para Moodle v{} (en pruebas)", __version__))
    global USAR_OCR
    if args.sin_ocr or args.con_ocr:
        USAR_OCR = not args.sin_ocr
    else:
        # Lo elige el profesor: el OCR es lo más lento del proceso
        print(L("\n¿Anonimizar también las IMÁGENES y los PDF escaneados? Es más lento (OCR)."))
        print(L("Si respondes que no, las imágenes no se envían a la IA: se omiten."))
        USAR_OCR = preguntar_si_por_defecto(L("¿Leer las imágenes?"))
        print(L("-> Imágenes: se leen con OCR.") if USAR_OCR else L("-> Imágenes: se omiten (más rápido)."))
    origen = Path(args.origen).expanduser().resolve()
    if not origen.exists():
        sys.exit(L("No encuentro: {}", origen))
    salida = Path(args.salida) if args.salida else origen.parent / (origen.stem + L("_anonimizado"))
    ruta_tabla = PRIVADO_DIR / f"{origen.stem}.csv"

    if salida.exists() and (not salida.is_dir() or (any(salida.iterdir()) and not
                                                     (salida / L("00_todas_las_entregas.md")).exists())):
        sys.exit(L("[X] La carpeta de salida {} ya existe y no es de una anonimización anterior: elige otra.", salida))

    tmp = Path(tempfile.mkdtemp(prefix="aules_"))
    try:
        try:
            archivos = recoger_archivos(origen, tmp)
        except Exception as e:  # noqa: BLE001  (dañado, con contraseña, método no admitido...)
            sys.exit(L("[X] No puedo abrir {} como ZIP ({}). Descarga otra vez las entregas desde Moodle.", origen.name, type(e).__name__))

        # Agrupar por alumno
        entregas = {}        # clave_alumno o código -> lista de (nombre_archivo, ruta)
        alumnos_tarea = {}   # clave_alumno -> nombre tal como sale en Moodle
        # La clave es el número de participante de la carpeta (el mismo que la
        # columna "Identificador" de la hoja de Moodle): así dos alumnos que se
        # llamen igual no se mezclan.
        for raiz, dentro, ruta in archivos:
            m = RE_ENTREGA.match(raiz)
            if not m:
                k = L("SIN_ALUMNO")
                nombre_arch = raiz if dentro is None else str(Path(raiz) / dentro)
            else:
                nombre = m.group("nombre").strip()
                part = RE_PARTICIPANTE.match(nombre)
                if part:
                    k = f"P{part.group(2)}"
                else:
                    k = "@" + m.group("id")
                    alumnos_tarea[k] = nombre
                nombre_arch = m.group("resto") if dentro is None else str(dentro)
                if m.group("plugin") == "onlinetext" and nombre_arch.lower().endswith("onlinetext.html"):
                    nombre_arch = L("texto_en_linea.html")
            entregas.setdefault(k, []).append((nombre_arch or ruta.name, ruta))

        # Códigos aleatorios nuevos para esta tarea
        claves = list(alumnos_tarea)
        codigo_de = dict(zip(claves, codigos_aleatorios(len(claves))))
        entregas = {codigo_de.get(k, k): v for k, v in entregas.items()}
        alumnos = {codigo_de[k]: alumnos_tarea[k] for k in claves}
        if ruta_tabla.exists():
            print(L("\n[!] Esta tarea ya se había anonimizado. Si continúas, los alumnos reciben códigos"))
            print(L("    NUEVOS y las notas que te dé la IA con los códigos anteriores ya no servirán."))
            if sys.stdin and sys.stdin.isatty() and not preguntar_si(L("¿Anonimizarla de nuevo?")):
                sys.exit(L("No se ha cambiado nada."))
        if alumnos:
            guardar_tabla(ruta_tabla, [(codigo_de[k], alumnos_tarea[k], k[1:]) for k in claves])

        anon = Anonimizador(alumnos, args.nia)

        if salida.exists():
            shutil.rmtree(salida)
        salida.mkdir(parents=True)

        todos, avisos_tot, n_arch = [], [], 0
        for codigo in sorted(entregas):
            bloques = [L("# Entrega {}\n", codigo)]
            for i, (nombre_arch, ruta) in enumerate(sorted(entregas[codigo]), 1):
                md, aviso = convertir(ruta, tmp)
                titulo = anon.nombre_archivo(nombre_arch)
                bloques.append(L("\n## Archivo {}: {}\n", i, titulo))
                if aviso:
                    bloques.append(f"\n> ⚠️ {aviso}\n")
                    avisos_tot.append(f"  {codigo} · {nombre_arch}: "
                                      + aviso.replace(FN_INI, "").replace(FN_FIN, ""))
                bloques.append("\n" + md.strip() + "\n")
                n_arch += 1
            texto, n = anon("".join(bloques))
            texto = traducir_etiquetas(texto)
            (salida / f"{codigo}.md").write_text(texto, encoding="utf-8")
            todos.append(texto)
            print(L("  {}: {} archivo(s), {} dato(s) anonimizado(s)", codigo, len(entregas[codigo]), n))

        (salida / L("00_todas_las_entregas.md")).write_text(
            "\n\n---\n\n".join(todos), encoding="utf-8")

        print(L("\nListo: {} entregas, {} archivos.", len(entregas), n_arch))
        print(L("Archivos para subir a la IA: {}", salida))
        if alumnos:
            print(L("Tabla privada código-alumno (NO la subas): {}", ruta_tabla))
        if avisos_tot:
            print(L("\nRevisa a mano:"))
            print("\n".join(avisos_tot))
        if set(entregas) <= {L("SIN_ALUMNO")}:
            print(L("\n[!] Este ZIP no parece una descarga de Moodle (no hay carpetas de alumnos)."))
            print(L("    Descárgalo otra vez con 'Descargar todas las entregas', sin descomprimirlo."))
        print(L("\nConsejo: abre 00_todas_las_entregas.md y échale un vistazo rápido antes de subirlo."))
        abrir_carpeta(salida)
        revisar_tablas_antiguas(args.dias, ruta_tabla)
        if origen.is_file() and origen.suffix.lower() == ".zip":
            print(L("\nEl ZIP original de Moodle contiene los nombres y ya no hace falta"))
            print(L("(las entregas siguen en Moodle)."))
            if preguntar_si(L("¿Borrar {}?", origen.name)):
                origen.unlink(missing_ok=True)
                print(L("ZIP original borrado."))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
