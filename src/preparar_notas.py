#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Preparar notas: devuelve los nombres reales a las notas que ha propuesto la IA
==============================================================================

Recibe (en cualquier orden):
  1. El archivo de notas que devuelve la IA (CSV o tabla Markdown) con las
     columnas codigo, nota y comentario.
  2. OPCIONAL: la "hoja de calificaciones fuera de línea" descargada de la
     tarea de Aules (CSV).

Busca en la carpeta PRIVADO la tabla de correspondencia de esa tarea y genera:
  - <hoja de Aules>_RELLENA.csv      (lista para subir a Aules, si la diste)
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

__version__ = "0.5"  # versión en pruebas
SCRIPT_DIR = Path(__file__).resolve().parent
PRIVADO_DIR = SCRIPT_DIR / "PRIVADO"
RE_CODIGO = re.compile(r"\b(?:A\d{3}|P\d+)\b", re.I)


# --------------------------------------------------------------------------
def clave(nombre: str) -> str:
    s = "".join(c for c in unicodedata.normalize("NFD", nombre)
                if unicodedata.category(c) != "Mn")
    return " ".join(s.lower().replace(",", " ").split())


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
        return input(texto + " (s/N): ").strip().lower() in ("s", "si", "sí", "y")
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
    muestra = "\n".join(texto.splitlines()[:5])
    delim = max([";", ",", "\t"], key=muestra.count)
    return [f for f in csv.reader(io.StringIO(texto.strip()), delimiter=delim) if any(c.strip() for c in f)]


def columna(cabecera, claves, evitar=()):
    for i, c in enumerate(cabecera):
        c2 = clave(c)
        if any(k in c2 for k in claves) and not any(e in c2 for e in evitar):
            return i
    return None


def es_hoja_aules(filas) -> bool:
    return bool(filas) and clave(filas[0][0]) in ("identificador", "identifier", "identificador unic")


def leer_notas_ia(filas):
    cab = filas[0]
    ic = columna(cab, ["codigo", "codi", "code", "alumno"])
    inota = columna(cab, ["nota", "calificacion", "qualificacio", "grade", "puntuacion"])
    icom = columna(cab, ["comentario", "retroal", "feedback", "observ", "comentari"])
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


def formato(x: float, coma: bool) -> str:
    t = f"{x:.2f}".rstrip("0").rstrip(".")
    return t.replace(".", ",") if coma else t


# --------------------------------------------------------------------------
def leer_tabla(p: Path):
    with p.open(encoding="utf-8-sig", newline="") as f:
        return {r["codigo"]: r["alumno"] for r in csv.DictReader(f, delimiter=";")}


def buscar_tabla(codigos):
    tablas = sorted(PRIVADO_DIR.glob("*.csv"), key=lambda t: -t.stat().st_mtime) if PRIVADO_DIR.exists() else []
    if not tablas:
        sys.exit("[X] No hay ninguna tabla en la carpeta PRIVADO. ¿Ya la borraste?")
    puntuadas = []
    for t in tablas:
        try:
            tabla = leer_tabla(t)
        except Exception:  # noqa: BLE001
            continue
        coinciden = len(codigos & set(tabla))
        if coinciden:
            puntuadas.append((coinciden, t, tabla))
    if not puntuadas:
        sys.exit("[X] Ninguna tabla de PRIVADO contiene estos códigos. ¿Es la tarea correcta?")
    puntuadas.sort(key=lambda x: -x[0])
    mejor = puntuadas[0]
    if len(puntuadas) > 1 and puntuadas[1][0] == mejor[0]:
        print("Varias tablas encajan con estos códigos. ¿Cuál es la de esta tarea?")
        nombre = elegir([p[1].name for p in puntuadas if p[0] == mejor[0]], "Número: ")
        if not nombre:
            sys.exit("[X] No se eligió ninguna tabla.")
        mejor = next(p for p in puntuadas if p[1].name == nombre)
    return mejor[1], mejor[2]


# --------------------------------------------------------------------------
def main():
    print(f"Preparar notas v{__version__} (en pruebas)")
    rutas = [Path(a).expanduser().resolve() for a in sys.argv[1:]]
    if not rutas:
        sys.exit("Arrastra encima el archivo de notas de la IA (y, si quieres, la hoja de calificaciones de Aules).")

    notas, hoja, ruta_hoja, ruta_notas = {}, None, None, None
    for r in rutas:
        if not r.exists():
            print(f"[!] No encuentro {r}")
            continue
        texto = leer(r)
        filas = filas_de_texto(texto)
        if es_hoja_aules(filas):
            hoja, ruta_hoja = texto, r
        else:
            n = leer_notas_ia(filas)
            if n:
                notas.update(n)
                ruta_notas = r
            else:
                print(f"[!] {r.name}: no encuentro códigos tipo A123. Lo ignoro.")
    if not notas:
        sys.exit("[X] No he encontrado notas con códigos (A123) en los archivos.")

    cods_a = {c for c in notas if c.startswith("A")}
    if cods_a:
        ruta_tabla, tabla = buscar_tabla(cods_a)
        print(f"Tabla usada: {ruta_tabla.name}")
    else:   # "Envíos anónimos" de Aules: códigos P123456, no hay tabla propia
        ruta_tabla, tabla = None, {}
    tabla.update({c: f"Participante {c[1:]}" for c in notas if c.startswith("P")})
    desconocidos = sorted(set(notas) - set(tabla))
    sin_nota = sorted(set(tabla) - set(notas))
    if ruta_notas is None:
        ruta_notas = rutas[0]

    if desconocidos:
        print("[!] Códigos de la IA que no están en la tabla:", ", ".join(desconocidos))

    # 1) Hoja de calificaciones de Aules rellena
    no_encontrados = []
    if hoja:
        filas = list(csv.reader(io.StringIO(hoja.lstrip("\ufeff"))))
        cab = filas[0]
        inom = 1
        inota = columna(cab, ["calificacion", "qualificacio", "grade"],
                        evitar=["maxima", "maxim", "maximum", "cambiada", "canviada", "changed", "modific"])
        imax = columna(cab, ["maxima", "maxim", "maximum"])
        icom = columna(cab, ["comentario", "comentaris", "retroal", "retroac", "feedback"])
        if inota is None:
            sys.exit("[X] La hoja de Aules no tiene columna de calificación. No se ha borrado nada.")
        coma = any("," in f[imax] for f in filas[1:] if imax is not None and imax < len(f))
        codigo_de = {clave(a): c for c, a in tabla.items()}
        rellenas = 0
        for f in filas[1:]:
            if inom >= len(f):
                continue
            cod = codigo_de.get(clave(f[inom]))
            mp = re.search(r"(\d+)", f[0]) if not cod else None
            if mp and f"P{mp.group(1)}" in notas:
                cod = f"P{mp.group(1)}"
            if not cod or cod not in notas:
                continue
            nota, com = notas[cod]
            x = numero(nota)
            if x is not None:
                f[inota] = formato(x, coma)
                rellenas += 1
            if icom is not None and com:
                f[icom] = com.replace("\n", "<br>")
        nombres_hoja = {clave(f[inom]) for f in filas[1:] if inom < len(f)}
        nombres_hoja |= {clave(f[0]) for f in filas[1:] if f}
        no_encontrados = [a for c, a in tabla.items() if c in notas and clave(a) not in nombres_hoja]
        salida = ruta_hoja.with_name(ruta_hoja.stem + "_RELLENA.csv")
        with salida.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f, quoting=csv.QUOTE_ALL).writerows(filas)
        print(f"Hoja de Aules rellena ({rellenas} notas): {salida}")
        if icom is None:
            print("   (La hoja no tiene columna de comentarios: activa 'Comentarios de retroalimentación' en la tarea si los quieres.)")
        if no_encontrados:
            print("   [!] No encontrados en la hoja de Aules:", ", ".join(no_encontrados))

    # 2) Listado con nombres: solo si no hay hoja de Aules o si algo no ha
    #    podido ir a la hoja (para que no se pierda nada al borrar la tabla)
    legible = None
    if not hoja or sin_nota or no_encontrados:
        legible = ruta_notas.parent / f"notas_con_nombres_{ruta_tabla.stem if ruta_tabla else 'envios_anonimos'}.csv"
        with legible.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["alumno", "codigo", "nota", "comentario"])
            for cod, alumno in sorted(tabla.items(), key=lambda x: clave(x[1])):
                nota, com = notas.get(cod, ("", "SIN NOTA DE LA IA: corrígelo a mano"))
                w.writerow([alumno, cod, nota, com])
        print(f"Listado con nombres: {legible}")
    if sin_nota:
        print(f"[!] {len(sin_nota)} alumno(s) sin nota de la IA: corrígelos a mano (están en {legible.name}).")

    print("\nRevisa las notas antes de subirlas: la calificación la decides tú.")

    # 3) Borrado de la tabla de correspondencia
    if ruta_tabla is not None:
        if desconocidos:
            print("\n[!] NO se ha borrado la tabla porque la IA devolvió códigos que no están en ella.")
            print("    Comprueba que es la tarea correcta y vuelve a ejecutar Preparar notas.")
        else:
            borrado_seguro(ruta_tabla)
            print(f"\nTabla de correspondencia {ruta_tabla.name} BORRADA (sobrescrita y eliminada).")
            print("Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS:")
            print("ya no se pueden relacionar con ningún alumno, ni siquiera por ti.")
    print("Cuando subas las notas, borra también el archivo _RELLENA.csv, el listado con nombres")
    print("(si lo hay) y el ZIP de Aules de tu carpeta de descargas.")


if __name__ == "__main__":
    main()
