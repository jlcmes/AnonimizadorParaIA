#!/usr/bin/env python3
"""
Genera los PDF del tutorial a partir de TUTORIAL.md, TUTORIAL_va.md y TUTORIAL_en.md:
    Tutorial_anonimizador_moodle.pdf
    Tutorial_anonimizador_moodle_va.pdf
    Tutorial_moodle_anonymizer_en.pdf

Necesita pypandoc_binary y playwright con Chrome o Chromium.
Uso (desde la raíz del repositorio):  python3 herramientas/crear_pdf_tutorial.py
"""
import re
import shutil
from pathlib import Path

import pypandoc
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent

CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
body { font-family: 'Liberation Sans', 'DejaVu Sans', Arial, sans-serif; font-size: 10.6pt;
       line-height: 1.45; color: #1d1d1f; }
h1 { font-size: 20pt; color: #1d4f8f; margin: 0 0 6px; line-height: 1.2; }
h2 { font-size: 14.5pt; color: #1d4f8f; border-bottom: 2px solid #d6e3f3; padding-bottom: 3px;
     margin-top: 20px; break-after: avoid; }
h3 { font-size: 12pt; margin-top: 14px; break-after: avoid; }
p, li { orphans: 3; widows: 3; }
img { max-width: 100%; display: block; margin: 8px auto 10px; break-inside: avoid; }
figure { margin: 0; break-inside: avoid; } figcaption { display: none; }
pre { background: #f4f6f8; border: 1px solid #dde1e6; border-radius: 6px; padding: 8px 10px;
      font-size: 8.6pt; white-space: pre-wrap; break-inside: avoid; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; }
blockquote { margin: 10px 0; padding: 6px 12px; background: #fff8e1; border-left: 4px solid #f0b400;
             border-radius: 4px; break-inside: avoid; }
blockquote p { margin: 4px 0; }
table { border-collapse: collapse; width: 100%; font-size: 9.2pt; break-inside: auto; }
th, td { border: 1px solid #cfd5dc; padding: 5px 7px; vertical-align: top; text-align: left; }
th { background: #eef2f7; } tr { break-inside: avoid; }
hr { border: 0; border-top: 1px solid #ddd; margin: 16px 0; }
a { color: #1d4f8f; text-decoration: none; }
"""


def preparar_md(texto: str) -> str:
    # Enlaces que solo funcionan dentro de GitHub: se dejan como texto
    texto = re.sub(r"\[([^\]]+)\]\(\.\./\.\./releases/latest\)", r"**\1** (GitHub)", texto)
    texto = re.sub(r"^\*\[(Versió en valencià|Versión en castellano|English version)\].*\*\n", "", texto, flags=re.M)
    texto = re.sub(r"\[([^\]]+)\]\((docs/[^)]+)\)", r"*\1*", texto)
    return texto


def crear(md: str, pdf: str, lang: str):
    texto = preparar_md((RAIZ / md).read_text(encoding="utf-8"))
    cuerpo = pypandoc.convert_text(texto, "html5", format="gfm", extra_args=["--wrap=none"])
    html = (f"<!doctype html><html lang='{lang}'><head><meta charset='utf-8'><style>{CSS}</style></head>"
            f"<body>{cuerpo}</body></html>")
    tmp = RAIZ / f".tmp_{lang}.html"
    tmp.write_text(html, encoding="utf-8")
    navegador = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=navegador) if navegador else p.chromium.launch()
            pg = b.new_page()
            pg.goto(tmp.as_uri())
            pg.wait_for_load_state("networkidle")
            pg.pdf(path=str(RAIZ / pdf), format="A4", print_background=True,
                   display_header_footer=True, header_template="<span></span>",
                   footer_template="<div style='font-size:8px;color:#888;width:100%;text-align:center'>"
                                   "<span class='pageNumber'></span> / <span class='totalPages'></span></div>",
                   margin={"top": "16mm", "bottom": "16mm", "left": "15mm", "right": "15mm"})
            b.close()
    finally:
        tmp.unlink(missing_ok=True)
    print("Creado:", pdf)


if __name__ == "__main__":
    crear("TUTORIAL.md", "Tutorial_anonimizador_moodle.pdf", "es")
    crear("TUTORIAL_va.md", "Tutorial_anonimizador_moodle_va.pdf", "ca")
    crear("TUTORIAL_en.md", "Tutorial_moodle_anonymizer_en.pdf", "en")
