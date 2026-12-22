#!/usr/bin/env python3
"""
Genera los ZIP de la release a partir del repositorio:
    dist/anonimizador-moodle-v<versión>-windows.zip   y  -linux.zip   (castellano y valenciano)
    dist/moodle-anonymizer-v<versión>-windows.zip    y  -linux.zip   (inglés)

Cada ZIP es autónomo: lleva los scripts de su sistema, los .py de src/,
el README, la licencia y el LEEME de su carpeta, todo en una sola carpeta.

Uso (desde la raíz del repositorio):  python3 herramientas/crear_releases.py
"""
import re
import stat
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VERSION = re.search(r'__version__ = "([^"]+)"',
                    (RAIZ / "src" / "anonimizar_aules.py").read_text(encoding="utf-8")).group(1)
DIST = RAIZ / "dist"
CODIGO = sorted((RAIZ / "src").glob("*.py"))
COMUNES = [RAIZ / "README.md", RAIZ / "LICENSE", RAIZ / "docs" / "guia-profesorado.md", RAIZ / "docs" / "guia-professorat.md",
           RAIZ / "Tutorial_anonimizador_moodle.pdf", RAIZ / "Tutorial_anonimizador_moodle_va.pdf"] + CODIGO
COMUNES_EN = [RAIZ / "README.md", RAIZ / "LICENSE", RAIZ / "Tutorial_moodle_anonymizer_en.pdf"] + CODIGO


def añadir(z: zipfile.ZipFile, origen: Path, destino: str, ejecutable=False):
    info = zipfile.ZipInfo.from_file(origen, destino)
    modo = 0o755 if ejecutable else 0o644
    info.external_attr = (stat.S_IFREG | modo) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    z.writestr(info, origen.read_bytes())


def crear(sistema: str, ingles=False):
    carpeta = f"{'moodle-anonymizer' if ingles else 'anonimizador-moodle'}-v{VERSION}-{sistema}"
    salida = DIST / f"{carpeta}.zip"
    DIST.mkdir(exist_ok=True)
    with zipfile.ZipFile(salida, "w") as z:
        for f in COMUNES_EN if ingles else COMUNES:
            añadir(z, f, f"{carpeta}/{f.name}")
        for f in sorted((RAIZ / (sistema + "-en" if ingles else sistema)).iterdir()):
            # solo los scripts y el LEEME (nunca tablas PRIVADO, CSV o ZIP de pruebas)
            if f.is_file() and not f.name.startswith(".") and f.suffix in (".sh", ".bat", ".txt"):
                añadir(z, f, f"{carpeta}/{f.name}", ejecutable=f.suffix == ".sh")
    print("Creado:", salida.relative_to(RAIZ))


if __name__ == "__main__":
    for sistema in ("windows", "linux"):
        crear(sistema)
        crear(sistema, ingles=True)
