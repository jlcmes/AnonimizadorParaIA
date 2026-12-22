#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Preparar notas: devuelve los nombres reales a las notas que ha propuesto la IA
==============================================================================

Recibe (en cualquier orden):
  1. El archivo de notas que devuelve la IA (CSV o tabla Markdown) con las
     columnas codigo, nota y comentario.
  2. OPCIONAL: la "hoja de calificaciones fuera de línea" descargada de la
     tarea de Moodle (CSV).

Busca en la carpeta PRIVADO la tabla de correspondencia de esa tarea y genera:
  - <hoja de Moodle>_RELLENA.csv      (lista para subir a Moodle, si la diste)
  - notas_con_nombres_<tarea>.csv  (solo si no diste la hoja o si algún alumno
                                     no se ha podido rellenar en ella)

Al terminar BORRA la tabla de correspondencia (la sobrescribe y la elimina),
salvo que la IA haya devuelto códigos que no están en ella.

Uso:
    py preparar_notas.py notas_IA.csv "Calificaciones-SMR-Tarea 3-12345.csv"
"""

import csv
import os
import io
import re
import sys
import unicodedata
from pathlib import Path

from idioma import L, argumentos, carpeta_privada

__version__ = "1.3"  # versión en pruebas
SCRIPT_DIR = Path(__file__).resolve().parent
PRIVADO_DIR = carpeta_privada(SCRIPT_DIR)
RE_CODIGO = re.compile(r"\b(?:A\d{3}|P\d+)\b", re.I)


# --------------------------------------------------------------------------
def clave(nombre: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFD", nombre)
                if unicodedata.category(c) != "Mn")
    return " ".join(s.lower().replace(",", " ").split())


def clave_nombre(nombre: str) -> str:
    """Igual para "Juan Pérez García" y "Pérez García, Juan"."""
    return " ".join(sorted(clave(nombre).split()))


def leer(p: Path) -> str:
    datos = p.read_bytes()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return datos.decode(enc)
        except UnicodeDecodeError:
            pass
    return datos.decode("utf-8", errors="replace")


def preguntar_si(texto: str) -> bool:
    if not sys.stdin or not sys.stdin.isatty():
        return False
    try:
        return input(texto + L(" (s/N): ")).strip().lower() in ("s", "si", "sí", "y", "yes")
    except EOFError:
        return False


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


def elegir(opciones, texto):
    if not sys.stdin or not sys.stdin.isatty():
        return None
    for i, o in enumerate(opciones, 1):
        print(f"   {i}. {o}")
    try:
        r = input(texto).strip()
        return opciones[int(r) - 1] if r.isdigit() and 0 < int(r) <= len(opciones) else None
    except (EOFError, ValueError):
        return None


# --------------------------------------------------------------------------
# Lectura de tablas (CSV con ; , o tabulador, o tabla Markdown)
# --------------------------------------------------------------------------
def delimitador(texto: str) -> str:
    """El separador se mira junto al primer código (A101;7,5;...) o en la cabecera: los
    comentarios pueden llevar más comas que separadores tiene el archivo."""
    m = re.search(r"^[^\w\n]*(?:A\d{3}|P\d+)[^\w\n;,\t]*([;,\t])", texto, flags=re.M | re.I)
    if m:
        return m.group(1)
    cabecera = next((l for l in texto.splitlines() if l.strip()), "")
    return max([";", ",", "\t"], key=cabecera.count)


def filas_de_texto(texto: str):
    texto = re.sub(r"^\s*```[a-zA-Z]*\s*$", "", texto, flags=re.M)
    lineas_md = [l for l in texto.splitlines() if l.strip().startswith("|")]
    if len(lineas_md) >= 2:
        filas = []
        for l in lineas_md:
            celdas = [c.strip() for c in l.strip().strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) or not c for c in celdas):
                continue
            filas.append(celdas)
        return filas
    delim = delimitador(texto)
    filas = [f for f in csv.reader(io.StringIO(texto.strip()), delimiter=delim) if any(c.strip() for c in f)]
    return filas if es_hoja_aules(filas) else [recomponer(f, len(filas[0]), delim) for f in filas]


def recomponer(f, n: int, delim: str):
    """Fila con más celdas que la cabecera: la IA no ha puesto comillas a una nota con
    coma decimal (A101,7,5,Bien) o a un comentario que lleva el separador."""
    if n < 2 or len(f) <= n:
        return f
    if delim == "," and all(re.fullmatch(r"\s*\d+\s*", c) for c in f[1:3]):
        f = [f[0], f"{f[1].strip()},{f[2].strip()}", *f[3:]]
    return [*f[:n - 1], delim.join(f[n - 1:])]


def columna(cabecera, claves, evitar=()):
    for i, c in enumerate(cabecera):
        c2 = clave(c)
        if any(k in c2 for k in claves) and not any(e in c2 for e in evitar):
            return i
    return None


def es_hoja_aules(filas) -> bool:
    return bool(filas) and bool(filas[0]) and \
        clave(filas[0][0]) in ("identificador", "identifier", "identificador unic")


def leer_notas_ia(filas):
    if not filas:
        return {}
    cab = filas[0]
    ic = columna(cab, ["codigo", "codi", "code", "alumno", "student"])
    inota = columna(cab, ["nota", "calificacion", "qualificacio", "grade", "puntuacion", "score"])
    icom = columna(cab, ["comentario", "retroal", "feedback", "observ", "comentari", "comment"])
    if ic is None or inota is None:          # sin cabecera reconocible
        ic, inota, icom = 0, 1, (2 if len(cab) > 2 else None)
        datos = filas
    else:
        datos = filas[1:]
    notas = {}
    for f in datos:
        if ic >= len(f):
            continue
        m = RE_CODIGO.search(f[ic])
        if not m:
            continue
        cod = m.group(0).upper()
        nota = f[inota].strip() if inota < len(f) else ""
        com = f[icom].strip() if icom is not None and icom < len(f) else ""
        notas[cod] = (nota, com)
    return notas


def numero(nota: str):
    m = re.search(r"-?\d+(?:[.,]\d+)?", nota or "")
    return float(m.group(0).replace(",", ".")) if m else None


def leer_nota(nota: str, maxima=None):
    """El número de una nota (7,5 | 7.5 | 7,5/10 | 8 puntos), o None si no se puede pasar a
    Moodle tal cual: letras (B+), porcentajes o notas sobre otra escala (17/20)."""
    m = re.fullmatch(r"\s*(-?\d+(?:[.,]\d+)?)\s*(?:/\s*(\d+(?:[.,]\d+)?)|(%)|(?:p|pt|pts|punt|punts|puntos?|points?)\.?)?\s*",
                     nota or "", flags=re.I)
    if not m:
        return None
    sobre = 100.0 if m.group(3) else numero(m.group(2))
    if sobre is not None and maxima is not None and sobre != maxima:
        return None
    return numero(m.group(1))


def formato(x: float, coma: bool) -> str:
    t = f"{x:.2f}".rstrip("0").rstrip(".")
    return t.replace(".", ",") if coma else t


# --------------------------------------------------------------------------
def leer_tabla(p: Path):
    """Devuelve ({codigo: alumno}, {codigo: número de participante})."""
    with p.open(encoding="utf-8-sig", newline="") as f:
        filas = list(csv.DictReader(f, delimiter=";"))
    return ({r["codigo"]: r["alumno"] for r in filas},
            {r["codigo"]: (r.get("id") or "").strip() for r in filas})


def buscar_tabla(codigos):
    tablas = sorted(PRIVADO_DIR.glob("*.csv"), key=lambda t: -t.stat().st_mtime) if PRIVADO_DIR.exists() else []
    if not tablas:
        sys.exit(L("[X] No hay ninguna tabla en la carpeta PRIVADO. ¿Ya la borraste?"))
    puntuadas = []
    for t in tablas:
        try:
            tabla = leer_tabla(t)
        except Exception:  # noqa: BLE001
            continue
        coinciden = len(codigos & set(tabla[0]))
        if coinciden:
            puntuadas.append((coinciden, t, tabla))
    if not puntuadas:
        sys.exit(L("[X] Ninguna tabla de PRIVADO contiene estos códigos. ¿Es la tarea correcta?"))
    puntuadas.sort(key=lambda x: -x[0])
    mejor = puntuadas[0]
    # Los códigos son aleatorios: una tabla de OTRA tarea puede compartir uno o
    # dos por casualidad. Si la mayoría no encaja, no es la tabla de esta tarea.
    if mejor[0] * 2 < len(codigos):
        sys.exit(L("[X] Solo {} de {} códigos están en alguna tabla de PRIVADO: no parece la tarea "
                   "correcta (¿ya pasaste estas notas?). No se ha borrado nada.", mejor[0], len(codigos)))
    if len(puntuadas) > 1 and puntuadas[1][0] == mejor[0]:
        print(L("Varias tablas encajan con estos códigos. ¿Cuál es la de esta tarea?"))
        nombre = elegir([p[1].name for p in puntuadas if p[0] == mejor[0]], "Número: ")
        if not nombre:
            sys.exit(L("[X] No se eligió ninguna tabla."))
        mejor = next(p for p in puntuadas if p[1].name == nombre)
    return mejor[1], mejor[2][0], mejor[2][1]


def escribir(ruta: Path, contenido, encoding: str):
    """Escribe un CSV de salida. Si no se puede (p. ej. está abierto en Excel),
    se para SIN borrar la tabla, para poder repetir."""
    try:
        with ruta.open("w", encoding=encoding, newline="") as f:
            contenido(f)
    except OSError as e:
        sys.exit(L("[X] No puedo escribir {} ({}). Si está abierto en Excel o LibreOffice, ciérralo "
                   "y repite. No se ha borrado nada.", ruta.name, type(e).__name__))


# --------------------------------------------------------------------------
def main():
    print(L("Preparar notas v{} (en pruebas)", __version__))
    rutas = [Path(a).expanduser().resolve() for a in argumentos()]
    if not rutas:
        sys.exit(L("Arrastra encima el archivo de notas de la IA (y, si quieres, la hoja de "
                   "calificaciones de Moodle)."))

    notas, hoja, ruta_hoja, ruta_notas = {}, None, None, None
    for r in rutas:
        if not r.is_file():
            print(L("[!] No encuentro {}", r))
            continue
        texto = leer(r)
        filas = filas_de_texto(texto)
        if es_hoja_aules(filas):
            hoja, ruta_hoja = filas, r
        else:
            n = leer_notas_ia(filas)
            if n:
                notas.update(n)
                ruta_notas = r
            else:
                print(L("[!] {}: no encuentro códigos tipo A123. Lo ignoro.", r.name))
    if not notas:
        sys.exit(L("[X] No he encontrado notas con códigos (A123) en los archivos."))

    cods_a = {c for c in notas if c.startswith("A")}
    if cods_a:
        ruta_tabla, tabla, ids = buscar_tabla(cods_a)
        print(L("Tabla usada: {}", ruta_tabla.name))
    else:   # "Envíos anónimos" de Moodle: códigos P123456, no hay tabla propia
        ruta_tabla, tabla, ids = None, {}, {}
    tabla.update({c: L("Participante {}", c[1:]) for c in notas if c.startswith("P")})
    desconocidos = sorted(set(notas) - set(tabla))
    sin_nota = sorted(set(tabla) - set(notas))
    if ruta_notas is None:
        ruta_notas = rutas[0]

    if desconocidos:
        print(L("[!] Códigos de la IA que no están en la tabla:"), ", ".join(desconocidos))

    # 1) Hoja de calificaciones de Moodle rellena
    por_encima, no_validas = [], []
    no_encontrados = []
    if hoja:
        filas = hoja
        cab = filas[0]
        inom = columna(cab, ["nombre", "nom complet", "full name"])
        inom = 1 if inom is None else inom
        inota = columna(cab, ["calificacion", "qualificacio", "grade"],
                        evitar=["maxima", "maxim", "maximum", "cambiada", "canviada", "canviar",
                                "changed", "modific", "modified"])
        imax = columna(cab, ["maxima", "maxim", "maximum"])
        icom = columna(cab, ["comentario", "comentaris", "retroal", "retroac", "feedback"])
        if inota is None:
            sys.exit(L("[X] La hoja de Moodle no tiene columna de calificación. No se ha borrado nada."))
        coma = any("," in f[imax] for f in filas[1:] if imax is not None and imax < len(f))
        # Cada fila se busca por su número de participante ("Participante 123456",
        # el mismo de la carpeta del ZIP) y, si no, por el nombre (si no está repetido)
        codigo_de_id = {i: c for c, i in ids.items() if i}
        por_nombre = {}
        for c, a in tabla.items():
            por_nombre.setdefault(clave_nombre(a), []).append(c)
        encontrados = set()
        rellenas = 0
        for f in filas[1:]:
            mp = re.search(r"(\d+)", f[0]) if f else None
            nombre_fila = clave_nombre(f[inom]) if inom < len(f) else ""
            cod = codigo_de_id.get(mp.group(1)) if mp else None
            if cod and clave_nombre(tabla[cod]) != nombre_fila and nombre_fila in por_nombre:
                cod = None                     # el número es de otro alumno de la tabla: no se fía
            if not cod and mp and f"P{mp.group(1)}" in notas:
                cod = f"P{mp.group(1)}"
            if not cod and len(por_nombre.get(nombre_fila, [])) == 1:
                cod = por_nombre[nombre_fila][0]
            if not cod:
                continue
            encontrados.add(cod)
            if cod not in notas:
                continue
            nota, com = notas[cod]
            maxima = numero(f[imax]) if imax is not None and imax < len(f) else None
            x = leer_nota(nota, maxima)
            if x is None and nota:
                no_validas.append(f"{tabla[cod]} ({nota})")
            if x is not None and inota < len(f):
                f[inota] = formato(x, coma)
                rellenas += 1
                if maxima is not None and x > maxima:
                    por_encima.append(f"{tabla[cod]} ({nota} > {f[imax]})")
            if icom is not None and com and icom < len(f):
                f[icom] = com.replace("\n", "<br>")
        no_encontrados = [a for c, a in tabla.items() if c in notas and c not in encontrados]
        salida = ruta_hoja.with_name(ruta_hoja.stem + L("_RELLENA.csv"))
        # Con BOM, como la descarga Moodle: así Excel muestra bien las tildes
        escribir(salida, lambda f: csv.writer(f, quoting=csv.QUOTE_ALL).writerows(filas), "utf-8-sig")
        print(L("Hoja de Moodle rellena ({} notas): {}", rellenas, salida))
        if icom is None:
            print(L("   (La hoja no tiene columna de comentarios: activa 'Comentarios de "
                    "retroalimentación' en la tarea si los quieres.)"))
        if no_encontrados:
            print(L("   [!] No encontrados en la hoja de Moodle:"), ", ".join(no_encontrados))
        if por_encima:
            print(L("   [!] Notas mayores que la calificación máxima de la tarea (¿la IA ha puntuado"))
            print(L("       sobre otra escala?): ") + "; ".join(por_encima))
        if no_validas:
            print(L("   [!] Notas que no son un número sobre la calificación máxima (letras, 85%, 17/20...)."))
            print(L("       NO se han puesto en la hoja: ") + "; ".join(no_validas))

    # 2) Listado con nombres: solo si no hay hoja de Moodle o si algo no ha
    #    podido ir a la hoja (para que no se pierda nada al borrar la tabla)
    legible = None
    if not hoja or sin_nota or no_encontrados:
        legible = ruta_notas.parent / L(
            "notas_con_nombres_{}.csv", ruta_tabla.stem if ruta_tabla else L("envios_anonimos"))
        def listado(f):
            w = csv.writer(f, delimiter=";")
            w.writerow(L("alumno;codigo;nota;comentario").split(";"))
            for cod, alumno in sorted(tabla.items(), key=lambda x: clave(x[1])):
                nota, com = notas.get(cod, ("", L("SIN NOTA DE LA IA: corrígelo a mano")))
                w.writerow([alumno, cod, nota, com])
        escribir(legible, listado, "utf-8-sig")
        print(L("Listado con nombres: {}", legible))
    if sin_nota:
        print(L("[!] {} alumno(s) sin nota de la IA: corrígelos a mano (están en {}).", len(sin_nota), legible.name))

    print(L("\nRevisa las notas antes de subirlas: la calificación la decides tú."))

    # 3) Borrado de la tabla de correspondencia
    if ruta_tabla is not None:
        if desconocidos:
            print(L("\n[!] NO se ha borrado la tabla porque la IA devolvió códigos que no están en ella."))
            print(L("    Comprueba que es la tarea correcta y vuelve a ejecutar Preparar notas."))
        elif no_validas or por_encima:
            print(L("\n[!] NO se ha borrado la tabla porque hay notas por corregir (mira los avisos de arriba)."))
            print(L("    Pide a la IA las notas solo con números, sobre la calificación máxima de la"))
            print(L("    tarea, y vuelve a ejecutar Preparar notas."))
        else:
            borrado_seguro(ruta_tabla)
            print(L("\nTabla de correspondencia {} BORRADA (sobrescrita y eliminada).", ruta_tabla.name))
            print(L("Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS:"))
            print(L("ya no se pueden relacionar con ningún alumno, ni siquiera por ti."))
    print(L("Cuando subas las notas, borra también el archivo _RELLENA.csv, el listado con nombres"))
    print(L("(si lo hay) y el ZIP de Moodle de tu carpeta de descargas."))


if __name__ == "__main__":
    main()
