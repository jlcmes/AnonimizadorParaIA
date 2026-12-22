#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Dibuja las imágenes de los tutoriales en tutorial/ (son recreaciones, no capturas):
    00_flujo_*, 01_instalador*, 02_escritorio*, 03_anonimizar*, 06_preparar_notas*   en español (y valenciano)
    todas ellas y además 04, 05, 07 y 08                                             en inglés (_en)

Los textos de las ventanas son los que muestra el programa con el ejemplo del tutorial.
Necesita playwright con Chrome o Chromium.
Uso (desde la raíz del repositorio):  python3 herramientas/crear_imagenes_tutorial.py
"""
import html
import re
import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "tutorial"
V = re.search(r'__version__ = "([^"]+)"', (RAIZ / "src" / "anonimizar_aules.py").read_text(encoding="utf-8")).group(1)

CSS = """*{box-sizing:border-box} body{margin:0;font-family:'Liberation Sans','DejaVu Sans',Arial,sans-serif}
#x{display:inline-block;padding:6px;background:#fff}
.flujo{display:flex;align-items:stretch;gap:8px;padding-top:16px}.caja{position:relative;width:172px;border:2px solid;border-radius:10px;padding:26px 10px 14px;text-align:center;font-size:14px;line-height:1.4;color:#333}
.caja b{display:block;font-size:18px;color:#000;line-height:1.2;margin-bottom:6px}.caja i{position:absolute;top:-15px;left:50%;margin-left:-14px;width:28px;height:28px;border-radius:50%;color:#fff;font:700 15px/28px 'Liberation Sans'}
.az{border-color:#3b78c3;background:#e8f0fb}.az i{background:#3b78c3}.ve{border-color:#2e9e4f;background:#e6f5ea}.ve i{background:#2e9e4f}.ro{border-color:#d9534f;background:#fde9e8}.ro i{background:#d9534f}
.fl{align-self:center;color:#888;font-size:26px}.pie{display:flex;gap:10px;margin-top:12px;font-size:14px;text-align:center}.pie div{border-top:3px solid;padding-top:6px}
.term{border-radius:8px;overflow:hidden;border:1px solid #889;background:#012456;color:#eee}.term h4{margin:0;background:#edeef2;color:#222;font:400 14px 'Liberation Sans';padding:9px 14px}
.term pre{margin:0;padding:18px 22px;font:14px/1.55 'DejaVu Sans Mono',monospace;white-space:pre}.c{color:#5fd7ff}.g{color:#8ae234}.y{color:#ffd75f}
.esc{position:relative;width:940px;height:370px;border-radius:12px;background:linear-gradient(135deg,#1d5aa6,#4aa3ea)}.ico{position:absolute;top:42px;width:188px;padding:14px 8px;text-align:center;color:#fff;font-size:20px;line-height:1.3;border-radius:8px;text-shadow:0 1px 3px #0008}
.sel{background:#ffffff40;border:1px solid #ffffff80}.ico svg{display:block;margin:0 auto 6px}.esc>svg{position:absolute;left:0;top:0}
.vent{width:900px;border:1px solid #bbb;border-radius:8px;overflow:hidden;font-size:17px}.vent h4{margin:0;background:#f1f2f4;padding:12px 16px;font-weight:400;font-size:18px}.vent div{display:flex;padding:12px 18px}.vent div span:first-child{width:480px}.vent .cab{color:#666;border-top:1px solid #ddd;font-size:15px}.vent .on{background:#e6f0fb}
.dos{display:flex;gap:16px;width:1000px}.dos>div{flex:1;border:1px solid #ccc;border-radius:8px;overflow:hidden}.dos h4{margin:0;color:#fff;padding:9px 14px;font-size:15px}.dos .t{padding:14px 18px;font-size:14.5px;line-height:1.45}.dos pre{margin:0;padding:14px 18px;font:12.5px/1.6 'DejaVu Sans Mono',monospace;white-space:pre-wrap}
mark{background:#fbc6c4}.dos pre mark{background:#bfeccb;color:#176b2f;font-weight:700}.cmd{background:#0c0c0c;color:#ddd;border-radius:4px;padding:9px 11px;font:12.5px/1.6 'DejaVu Sans Mono',monospace;white-space:pre;margin:8px 0}.cmd mark{color:#222}
table{border-collapse:collapse;width:1000px;font-size:14px;margin-top:0}td,th{border:1px solid #ccc;padding:7px 9px;text-align:left;vertical-align:top}th:first-child,td:first-child{background:#eee;color:#777;width:26px}.n{background:#e6f5ea}.n1{background:#e6f5ea;color:#176b2f;font-weight:700;text-align:center}
.hoja{border:1px solid #bbb;border-radius:8px;overflow:hidden;width:1002px}.hoja h4{margin:0;background:#edeef2;font-weight:400;font-size:14px;padding:9px 12px}"""


def color(t):
    """[c]...[/] azul, [g]...[/] verde, [y]...[/] amarillo, [b]...[/] negrita."""
    t = html.escape(t)
    t = re.sub(r"\[b\](.*?)\[/\]", r"<b>\1</b>", t, flags=re.S)
    return re.sub(r"\[([cgy])\](.*?)\[/\]", r'<span class="\1">\2</span>', t, flags=re.S)


def terminal(titulo, texto):
    return f'<div class="term"><h4>{titulo}</h4><pre>{color(texto.strip(chr(10)))}</pre></div>'


def flujo(cajas, tuyo, ia):
    c = f'<div class="fl">➜</div>'.join(
        f'<div class="caja {cl}"><i>{n}</i><b>{t}</b>{d}</div>' for n, (cl, t, d) in enumerate(cajas, 1))
    return (f'<div class="flujo">{c}</div><div class="pie"><div style="width:384px;border-color:#2e9e4f;color:#2a7d43">💻 {tuyo}</div>'
            f'<div style="width:186px;border-color:#d9534f;color:#b33a36">☁️ {ia}</div>'
            f'<div style="width:384px;border-color:#2e9e4f;color:#2a7d43">💻 {tuyo}</div></div>')


def archivo(tipo, col):
    return (f'<svg width="66" height="86" viewBox="0 0 66 86"><path d="M4 2h40l18 18v62H4z" fill="#fff" stroke="#444" stroke-width="3"/>'
            f'<path d="M44 2v18h18" fill="none" stroke="#444" stroke-width="3"/><rect x="8" y="46" width="50" height="20" rx="2" fill="{col}"/>'
            f'<text x="33" y="61" font-size="14" font-weight="700" fill="#fff" text-anchor="middle">{tipo}</text></svg>')


ANON = ('<svg width="76" height="86" viewBox="0 0 76 86"><rect x="4" y="3" width="58" height="74" rx="4" fill="#fff" stroke="#333" stroke-width="3"/>'
        '<path d="M14 20h38M14 50h26" stroke="#999" stroke-width="6"/><path d="M14 35h26" stroke="#222" stroke-width="7"/>'
        '<circle cx="56" cy="64" r="18" fill="#2e9e4f"/><circle cx="51" cy="63" r="7" fill="#fff"/><circle cx="62" cy="63" r="7" fill="#fff"/></svg>')
NOTAS = ('<svg width="80" height="86" viewBox="0 0 80 86"><rect x="4" y="5" width="66" height="70" rx="4" fill="#fff" stroke="#333" stroke-width="3"/>'
         '<path d="M4 22h66M4 39h66M4 56h66M26 5v70" stroke="#999" stroke-width="3"/><text x="50" y="35" font-size="13" font-weight="700" fill="#2e7d43" text-anchor="middle">9</text>'
         '<circle cx="60" cy="68" r="15" fill="#3b78c3"/><path d="M53 68l5 5 9-10" fill="none" stroke="#fff" stroke-width="4"/></svg>')


def escritorio(iconos, desde, hasta):
    """iconos: (columna, dibujo, nombre, seleccionado). Flecha de una columna a otra."""
    x = {0: 40, 1: 280, 2: 520}
    o = "".join(f'<div class="ico {"sel" if s else ""}" style="left:{x[c]}px">{d}{n}</div>' for c, d, n, s in iconos)
    a, b = x[desde] + 110, x[hasta] + 90
    return (f'<div class="esc">{o}<svg width="940" height="370"><path d="M{a} 262 Q{(a + b) // 2} 400 {b} 240" fill="none" stroke="#ffd84a" stroke-width="7" stroke-dasharray="17 9"/>'
            f'<path d="M{b - 26} 250 L{b + 4} 234 L{b + 10} 268" fill="none" stroke="#ffd84a" stroke-width="7" stroke-linecap="round"/></svg></div>')


R = "=" * 50
ZIP, CSV = archivo("ZIP", "#dfa800"), archivo("CSV", "#2e9e4f")
IM = {}

# ------------------------------------------------------------------ español y valenciano
IM["00_flujo_es"] = flujo([
    ("az", "Moodle", "Descargas las entregas (ZIP)"), ("ve", "Anonimizar Moodle", "Quita nombres y datos. Pone un código a cada alumno"),
    ("ro", "IA", "Corrige las entregas anónimas y propone notas"), ("ve", "Preparar notas", "Vuelve a poner los nombres y destruye la tabla"),
    ("az", "Moodle", "Revisas y subes las notas")], "Tu ordenador: los nombres nunca salen de aquí", "Solo texto anónimo")
IM["00_flujo_va"] = flujo([
    ("az", "Moodle", "Descarregues els lliuraments (ZIP)"), ("ve", "Anonimizar Moodle", "Lleva noms i dades. Posa un codi a cada alumne"),
    ("ro", "IA", "Corregix els lliuraments anònims i proposa notes"), ("ve", "Preparar notas", "Torna a posar els noms i destruïx la taula"),
    ("az", "Moodle", "Revises i puges les notes")], "El teu ordinador: els noms no ixen mai d'ací", "Només text anònim")
IM["01_instalador"] = terminal("Instalador - Anonimizador para Moodle", f"""
[b]{R}
   INSTALADOR DEL ANONIMIZADOR PARA MOODLE v{V} (en pruebas)
   No cierres esta ventana hasta que ponga LISTO
{R}[/]

[c][1/3] Buscando Python...[/]
      No esta instalado. Descargando Python (unos 25 MB)...
      Instalando Python (1-2 minutos)...
      Python encontrado:
[g]Python 3.12.10[/]

[c][2/3] Instalando componentes (Word, LibreOffice, PDF, PowerPoint, Excel y OCR)...[/]
      Son unos 300 MB: puede tardar varios minutos.
[g]      Componentes instalados.[/]

[c][3/3] Creando los iconos del Escritorio...[/]
[g]      Iconos "Anonimizar Moodle" y "Preparar notas" creados.

{R}
   LISTO[/]
   1. Arrastra el ZIP de Moodle sobre "Anonimizar Moodle".
   2. Arrastra las notas de la IA sobre "Preparar notas".
[g]{R}[/]

Presione una tecla para continuar . . . _""")
IM["02_escritorio"] = escritorio([(0, ZIP, "SMR1-Práctica 3 Redes-48213.zip", 1), (1, ANON, "Anonimizar Moodle", 0), (2, NOTAS, "Preparar notas", 0)], 0, 1)
IM["03_anonimizar"] = terminal("Anonimizador para Moodle", f"""
{R}
[b] Procesando: SMR1-Práctica 3 Redes-48213.zip[/]
{R}
Anonimizador para Moodle v{V} (en pruebas)

¿Anonimizar también las IMÁGENES y los PDF escaneados? Es más lento (OCR).
Si respondes que no, las imágenes no se envían a la IA: se omiten.
¿Leer las imágenes? (S/n):
-> Imágenes: se leen con OCR.
[g]
  A338: 1 archivo(s), 4 dato(s) anonimizado(s)
  A614: 1 archivo(s), 3 dato(s) anonimizado(s)
  A642: 1 archivo(s), 5 dato(s) anonimizado(s)
  A823: 1 archivo(s), 4 dato(s) anonimizado(s)
[/]
[c]Listo: 4 entregas, 4 archivos.[/]
Archivos para subir a la IA: C:\\Users\\profe\\Downloads\\SMR1-Práctica 3 Redes-48213_anonimizado
[y]Tabla privada código-alumno (NO la subas): C:\\Users\\profe\\Documents\\anonimizador-moodle-v{V}-windows\\PRIVADO\\SMR1-Práctica 3 Redes-48213.csv[/]

Consejo: abre 00_todas_las_entregas.md y échale un vistazo rápido antes de subirlo.

El ZIP original de Moodle contiene los nombres y ya no hace falta
(las entregas siguen en Moodle).
¿Borrar SMR1-Práctica 3 Redes-48213.zip? (s/N): [b]s[/]
ZIP original borrado.

Presione una tecla para continuar . . . _""")
IM["06_preparar_notas"] = terminal("Preparar notas - Anonimizador para Moodle", f"""
Preparar notas v{V} (en pruebas)
Tabla usada: SMR1-Práctica 3 Redes-48213.csv
[c]Hoja de Moodle rellena (4 notas): C:\\Users\\profe\\Downloads\\Calificaciones-SMR1-Práctica 3 Redes-48213_RELLENA.csv[/]

[y]Revisa las notas antes de subirlas: la calificación la decides tú.[/]
[g]
Tabla de correspondencia SMR1-Práctica 3 Redes-48213.csv BORRADA (sobrescrita y eliminada).
Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS:
ya no se pueden relacionar con ningún alumno, ni siquiera por ti.[/]
Cuando subas las notas, borra también el archivo _RELLENA.csv, el listado con nombres
(si lo hay) y el ZIP de Moodle de tu carpeta de descargas.

Presione una tecla para continuar . . . _""")

# ------------------------------------------------------------------ inglés
T = "IT101-Lab 3 Networks-48213"
IM["00_flow_en"] = flujo([
    ("az", "Moodle", "You download the submissions (ZIP)"), ("ve", "Anonymize submissions", "Removes names and data. Gives each student a code"),
    ("ro", "AI", "Grades the anonymous submissions and suggests grades"), ("ve", "Prepare grades", "Puts the names back and destroys the table"),
    ("az", "Moodle", "You check the grades and upload them")], "Your computer: names never leave it", "Anonymous text only")
IM["01_installer_en"] = terminal("Installer - Moodle Anonymizer", f"""
[b]{R}
   MOODLE ANONYMIZER INSTALLER v{V} (beta)
   Do not close this window until it says DONE
{R}[/]

[c][1/3] Looking for Python...[/]
      Not installed. Downloading Python (about 25 MB)...
      Installing Python (1-2 minutes)...
      Python found:
[g]Python 3.12.10[/]

[c][2/3] Installing components (Word, LibreOffice, PDF, PowerPoint, Excel and OCR)...[/]
      About 300 MB: this can take several minutes.
[g]      Components installed.[/]

[c][3/3] Creating the Desktop icons...[/]
[g]      Icons "Anonymize submissions" and "Prepare grades" created.

{R}
   DONE[/]
   1. Drag the Moodle ZIP onto "Anonymize submissions".
   2. Drag the AI grades onto "Prepare grades".
[g]{R}[/]

Press any key to continue . . . _""")
IM["02_desktop_en"] = escritorio([(0, ZIP, "IT101-Lab 3 Networks-48213.zip", 1), (1, ANON, "Anonymize submissions", 0), (2, NOTAS, "Prepare grades", 0)], 0, 1)
IM["03_anonymize_en"] = terminal("Moodle Anonymizer", f"""
{R}
[b] Processing: {T}.zip[/]
{R}
Moodle Anonymizer v{V} (beta)

Anonymize IMAGES and scanned PDFs too? It is slower (OCR).
If you answer no, images are not sent to the AI: they are omitted.
Read the images? (Y/n):
-> Images: read with OCR.
[g]
  A285: 1 file(s), 1 item(s) anonymized
  A514: 1 file(s), 1 item(s) anonymized
  A544: 1 file(s), 1 item(s) anonymized
  A752: 1 file(s), 4 item(s) anonymized
[/]
[c]Done: 4 submissions, 4 files.[/]
Files to upload to the AI: C:\\Users\\teacher\\Downloads\\{T}_anonymized
[y]Private code-student table (do NOT upload it): C:\\Users\\teacher\\Documents\\moodle-anonymizer-v{V}-windows\\PRIVATE\\{T}.csv[/]

Tip: open 00_all_submissions.md and take a quick look before uploading it.

The original Moodle ZIP contains the names and is no longer needed
(the submissions are still in Moodle).
Delete {T}.zip? (y/N): [b]y[/]
Original ZIP deleted.

Press any key to continue . . . _""")
MD = '<svg width="20" height="24" viewBox="0 0 20 24" style="vertical-align:-5px;margin-right:12px"><rect x="1" y="1" width="18" height="22" rx="2" fill="#fff" stroke="#777"/><text x="10" y="17" font-size="8" font-weight="700" fill="#3b78c3" text-anchor="middle">MD</text></svg>'
IM["04_folder_en"] = (f'<div class="vent"><h4>📁 Downloads › {T}_anonymized</h4><div class="cab"><span>Name</span></div>'
                      f'<div class="on"><span>{MD}00_all_submissions.md</span><span>All the submissions together</span></div>'
                      + "".join(f"<div><span>{MD}{c}.md</span><span>One student's submission</span></div>" for c in ("A285", "A514", "A544", "A752")) + "</div>")
IM["05_before_after_en"] = """<div class="dos"><div><h4 style="background:#d9534f">Before: the original submission (Word)</h4><div class="t"><b style="font-size:17px">Lab 3: network setup</b>
<p>Student: <mark>Emily Carter</mark> · Grade 11 · <mark>emily.carter@school.example</mark></p><p>1. I set up the network card with a static IP. This is the output of ipconfig:</p>
<div class="cmd">C:\\Users\\<mark>ecarter</mark>&gt; ipconfig
Ethernet adapter Ethernet:
  IPv4 Address . . : 192.168.1.20
  Subnet Mask  . . : 255.255.255.0
  Default Gateway  : 192.168.1.1</div><p>2. A /24 mask allows 254 devices on the network. I worked with <mark>Marcus</mark>.</p></div></div>
<div><h4 style="background:#2e9e4f">After: what the AI will see (A752.md)</h4><pre># Submission A752

## File 1: Lab3_<mark>[A752]</mark>.docx

# Lab 3: network setup

Student: <mark>[A752]</mark> · Grade 11 · <mark>[EMAIL]</mark>

1\\. I set up the network card with a static IP. This is the output of ipconfig:

> **Image** (text obtained by OCR, may contain errors):
>
> C:\\Users\\<mark>[A752]</mark>> ipconfig
> Ethernet adapter Ethernet:
> IPv4 Address . . : 192.168.1.20
> Subnet Mask
> ：255.255.255.0
> Default Gateway
> : 192.168.1.1

2\\. A /24 mask allows 254 devices on the network. I worked with <mark>[A514]</mark>.</pre></div></div>"""
IM["06_prepare_grades_en"] = terminal("Prepare grades - Moodle Anonymizer", f"""
Prepare grades v{V} (beta)
Table used: {T}.csv
[c]Moodle grading worksheet filled in (4 grades): C:\\Users\\teacher\\Downloads\\Grades-{T}_FILLED.csv[/]

[y]Check the grades before uploading them: the final grade is your decision.[/]
[g]
Matching table {T}.csv DELETED (overwritten and removed).
From now on, the submissions and grades the AI received are ANONYMOUS:
they can no longer be linked to any student, not even by you.[/]
Once you have uploaded the grades, also delete the _FILLED.csv file, the list with names
(if there is one) and the Moodle ZIP from your downloads folder.

Press any key to continue . . . _""")
FILAS = [("5101", "Marcus Johnson", "65", "Good work with the IP, but a /24 network has 254 usable addresses, not 256."),
         ("5102", "Priya Patel", "70", "You tested the connection with ping, well done! The subnet mask is missing."),
         ("5103", "Emily Carter", "90", "Very good: the static IP and the mask are correct, and the screenshot proves it."),
         ("5104", "Daniel Kim", "80", "Correct answers. Next time, include a screenshot of the settings.")]
IM["07_worksheet_en"] = (f'<div class="hoja"><h4>Grades-{T}_FILLED.csv</h4><table><tr><th>1</th><th>Identifier</th><th>Full name</th><th>Grade</th><th>Maximum Grade</th><th>Feedback comments</th></tr>'
                         + "".join(f'<tr><td>{n}</td><td>Participant {i}</td><td>{a}</td><td class="n1">{g}</td><td>100.00</td><td class="n">{c}</td></tr>'
                                   for n, (i, a, g, c) in enumerate(FILAS, 2)) + "</table></div>")
IM["08_prepare_drag_en"] = escritorio([(0, CSV, "grades.csv", 1), (1, CSV, "Grades-IT101-Lab 3...csv", 1), (2, NOTAS, "Prepare grades", 0)], 1, 2)


def main():
    navegador = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=navegador, args=["--no-sandbox"]) if navegador else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1700, "height": 1200}, device_scale_factor=1.4)
        for nombre, cuerpo in IM.items():
            pg.set_content(f"<meta charset='utf-8'><style>{CSS}</style><div id='x'>{cuerpo}</div>")
            pg.locator("#x").screenshot(path=str(DESTINO / f"{nombre}.png"))
        b.close()
    print(f"Creadas {len(IM)} imágenes en tutorial/")


if __name__ == "__main__":
    main()
