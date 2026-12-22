#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Batería de pruebas del Anonimizador para Moodle.

    python3 -m unittest discover -s tests -v      (o:  python3 -m pytest tests)

Comprueba:
  - que no se escapan nombres, usuarios, emails, DNI ni teléfonos en casos difíciles
    (tildes, ñ, ç, l·l, partículas, "Apellidos, Nombre", mayúsculas, minúsculas,
    nombres de archivo, texto OCR, comprimidos...);
  - que la versión web (docs/js/anonimizador.js, con node) da EXACTAMENTE lo mismo
    que la de escritorio;
  - el programa completo (ZIP de Aules -> .md, y Preparar notas -> hoja rellena),
    ejecutado sobre una copia de src/ en una carpeta temporal (la tabla PRIVADO
    nunca se crea dentro del repositorio);
  - seguridad: zip-slip, enlaces simbólicos, bombas de compresión, imágenes externas.

Las pruebas de node se saltan si node no está instalado.
"""
import csv
import io
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "src"))

import anonimizar_aules as aa  # noqa: E402
import preparar_notas as pn    # noqa: E402

NODE = shutil.which("node")

ALUMNOS = {
    "A101": "Juan Pérez García",
    "A102": "María José López de la Torre",
    "A103": "Lucía Col·lado i Martí",
    "A104": "Ștefan Popescu",
    "A105": "Wei Li",
    "A106": "Àngels Núñez Gonçalves",
    "A107": "Pau D'Alessandro Ferrer",
    "A108": "Núria Sánchez-Vidal",
    "A109": "García López, Ana",
    "A110": "JOSÉ MANUEL ORTIZ",
}

# (texto, palabras que NO pueden quedar en la salida, sin distinguir mayúsculas)
CASOS_FUGA = [
    ("Entrega de Juan Pérez García", ["juan", "pérez", "garcía"]),
    ("JUAN PÉREZ GARCÍA - 1º SMR", ["juan", "pérez", "garcía"]),
    ("hecho por juan perez garcia", ["juan", "perez", "garcia"]),
    ("Pérez García, Juan", ["juan", "pérez", "garcía"]),
    ("alumno: pérez garcía, juan", ["juan", "pérez", "garcía"]),
    ("Juan pérez", ["juan", "pérez"]),
    ("usuario jperez, juan.perez, JuanPerez, jperezgarcia, juan_perez_garcia", ["jperez", "juan", "perez"]),
    ("C:\\Users\\jperez\\Desktop> ipconfig", ["jperez"]),
    ("correo jperez@alu.edu.gva.es o juan.perez@gmail.com", ["jperez", "juan", "perez"]),
    ("Lucía Col·lado i Martí", ["lucía", "col·lado", "martí"]),
    ("Lucia Collado y LUCÍA COL·LADO, col.lado lucia, Col-lado", ["lucia", "collado", "col·lado", "col.lado", "col-lado"]),
    ("Ștefan Popescu, Ştefan, STEFAN POPESCU, Stefan", ["stefan", "ștefan", "ştefan", "popescu"]),
    ("ștefan popescu", ["ștefan", "popescu"]),
    ("Grupo: Wei Li y li wei", ["wei", " li"]),
    ("Àngels Núñez Gonçalves, ANGELS NUNEZ, Goncalves, ÀNGELS", ["àngels", "angels", "núñez", "nunez", "gonçalves", "goncalves"]),
    ("Pau D'Alessandro Ferrer", ["pau", "alessandro", "ferrer"]),
    ("Núria Sánchez-Vidal, nuria sanchez-vidal, SÁNCHEZ-VIDAL", ["núria", "nuria", "sánchez", "sanchez", "vidal"]),
    ("María José López de la Torre, mjlopez, M. José López", ["maría", "josé", "lópez", "torre", "mjlopez"]),
    ("López de la Torre, María José", ["maría", "josé", "lópez", "torre"]),
    ("Ana García López y ana garcía", ["ana", "garcía", "lópez"]),
    ("José Manuel Ortiz", ["josé", "manuel", "ortiz"]),
    ("Mi compañera Lucía me ayudó (Ferrer también)", ["lucía", "ferrer"]),
]


# Alumnado de otros países: nombre en Moodle -> formas que tienen que desaparecer del todo
MUNDO = {
    "John Q. Public": ["John Public", "john q. public", "jpublic", "publicj", "john.public"],
    "Robert James Davis Jr.": ["Robert Davis", "rdavis", "davis.r", "Davis, Robert"],
    "Erin O'Brien": ["Erin O’Brien", "OBrien", "O'BRIEN", "O`Brien", "eobrien", "erin.obrien"],
    "Kevin OMalley": ["Kevin O'Malley", "OMalley", "O’Malley", "komalley"],
    "LaToya D'Angelo": ["Latoya", "DAngelo", "D’Angelo", "D'ANGELO"],
    "Kaʻiulani Kālama": ["Kaiulani Kalama", "Ka'iulani", "Ka‘iulani"],
    "An Do": ["An Do", "AN DO", "Do, An"],
    "Period 3-Aaliyah Washington": ["Aaliyah Washington", "awashington", "washington.aaliyah"],
    "Nguyễn Thị Minh Khai": ["Nguyen Thi Minh Khai", "nguyen thi minh khai", "knguyen", "Khai"],
    "Seán Ó Súilleabháin": ["Sean O Suilleabhain", "sosuilleabhain"],
    "Kevin Le": ["Kevin Le", "kevin le", "LE, KEVIN"],
    "Jo Ng": ["Jo Ng", "jo ng", "Ng", "Jo"],
    "Trần Thế Anh": ["Tran The Anh", "tran the anh", "Thế", "TRẦN THẾ ANH"],
    "Đặng Văn Đức": ["Dang Van Duc", "Dang", "Đức"],
    "Kim Min-jun": ["Kim Min Jun", "Minjun", "Minjun Kim", "Min-Jun"],
    "Mohammed al-Rashid": ["alrashid", "malrashid", "AL-RASHID", "Al Rashid"],
    "João Pedro dos Santos": ["Joao dos Santos", "jdossantos", "DosSantos"],
    "Lars van der Berg": ["Vanderberg", "lvanderberg", "lars.vanderberg"],
    "Stanisław Wałęsa": ["Stanislaw Walesa", "WALESA", "swalesa"],
    "Işık Yılmaz": ["Isik Yilmaz", "IŞIK YILMAZ"],
    "İbrahim Çelik": ["Ibrahim Celik", "İbrahim", "ibrahim çelik", "i̇brahim çelik"],
    "Jürgen Müller": ["Juergen Mueller", "Jurgen Muller", "jmueller"],
    "Anna Weiß": ["Anna Weiss", "WEISS"],
    "Søren Kjær": ["Soren Kjaer", "Soeren Kjaer", "soren.kjaer"],
    "王伟": ["王伟", "王 伟"],
    "李小龙": ["李小龙", "小龙"],
    "अनीता शर्मा": ["अनीता शर्मा", "शर्मा"],
    "محمد حسن": ["محمد حسن", "محمد"],
    "Олександр Шевченко": ["Олександр Шевченко", "шевченко олександр"],
}
# (alumno, texto que tiene que quedar igual)
SIN_TOCAR = [
    ("Trần Thế Anh", "The results are shown below."), ("Amy Long", "We walked along the river."),
    ("Sam Hall", "We shall see."), ("Pat Rice", "The price went up."), ("Paul Lane", "The plane landed."),
    ("Charles Whitmore III", "World War III"), ("An Do", "can you do an experiment"), ("Mark Hill", "marks out of 10"),
    ("Li Wu", "the li tag and the LI pin"), ("Martin Allen", "la martina"),
    ("Juan Pérez", "It costs 10000000 a year"), ("Juan Pérez", "256 512 1024 2048"),
    ("Juan Pérez", "0101 0101 0101 1010 010 1010 1010"),
]


def anon(alumnos=None, nia=False):
    return aa.Anonimizador(alumnos or ALUMNOS, nia)


def contiene(texto, palabra):
    return palabra.lower() in texto.lower()


# --------------------------------------------------------------------------
class TestReglas(unittest.TestCase):
    def test_sin_fugas(self):
        a = anon()
        for texto, prohibidas in CASOS_FUGA:
            salida, n = a(texto)
            for p in prohibidas:
                self.assertFalse(contiene(salida, p), f"fuga de {p!r}: {texto!r} -> {salida!r}")
            self.assertGreater(n, 0)

    def test_codigo_correcto(self):
        a = anon()
        self.assertEqual(a("Entrega de Juan Pérez García")[0], "Entrega de [A101]")
        self.assertEqual(a("hecho por juan pérez")[0], "hecho por [A101]")
        self.assertEqual(a("Pérez García, Juan")[0], "[A101]")
        self.assertEqual(a("C:\\Users\\jperez")[0], "C:\\Users\\[A101]")

    def test_nombre_aules_descompuesto_nfd(self):
        # ZIP creado en macOS: los nombres llegan con las tildes separadas (NFD)
        import unicodedata
        a = aa.Anonimizador({"A1": unicodedata.normalize("NFD", "Lucía Martínez Soler")}, False)
        self.assertEqual(a("Lucía Martínez")[0], "[A1]")

    def test_palabras_corrientes_en_minuscula(self):
        a = aa.Anonimizador({"A1": "Rosa Blanco Pilar"}, False)
        # una palabra suelta en minúsculas puede ser una palabra normal: no se toca
        self.assertEqual(a("una rosa en el campo blanco")[0], "una rosa en el campo blanco")
        self.assertEqual(a("Rosa Blanco")[0], "[A1]")
        self.assertEqual(a("rosa blanco")[0], "[A1]")

    def test_homonimos(self):
        a = aa.Anonimizador({"A1": "Juan Pérez García", "A2": "Juan Pérez García"}, False)
        self.assertEqual(a("Juan Pérez García")[0], "[ALUMNO]")
        a = aa.Anonimizador({"A1": "Juan Pérez García", "A2": "Juan López Ruiz"}, False)
        self.assertEqual(a("juan pérez")[0], "[A1]")
        self.assertEqual(a("Juan")[0], "[ALUMNO]")

    def test_datos_fijos(self):
        a = aa.Anonimizador({}, False)
        for t in ["12345678Z", "12345678-z", "12.345.678-Z", "12.345.678Z", "X1234567L", "x-1234567-l"]:
            self.assertEqual(a(f"DNI: {t}.")[0], "DNI: [DNI].", t)
        for t in ["612345678", "612 345 678", "+34 612 34 56 78", "96 123 45 67", "961234567", "912-345-678"]:
            self.assertEqual(a(f"tel {t}")[0], "tel [TELEFONO]", t)
        self.assertEqual(a("a.b-c+d@iesseveroochoa.es")[0], "[EMAIL]")
        self.assertEqual(a("NIA 10293847")[0], "NIA 10293847")
        self.assertEqual(aa.Anonimizador({}, True)("NIA 10293847")[0], "NIA [NIA]")

    def test_nombres_de_otros_paises(self):
        for nombre, formas in MUNDO.items():
            a = aa.Anonimizador({"A500": nombre}, False)
            for f in formas:
                self.assertEqual(a(f"by {f}; ok")[0], "by [A500]; ok", f"{nombre}: {f}")
        self.assertEqual(aa.Anonimizador({"A1": "李小龙"}, False)("我叫李小龙学生")[0], "我叫[A1]学生")
        a = aa.Anonimizador({"A1": "John Quincy Public"}, False)
        self.assertEqual(a("John Q. Public")[0], "[A1]")

    def test_palabras_corrientes_en_ingles(self):
        for nombre, t in SIN_TOCAR:
            self.assertEqual(aa.Anonimizador({"A500": nombre}, False)(t)[0], t, nombre)

    def test_usuario_del_alumno_correcto(self):
        # jgarcia es Javier García, no Juan Pérez García; martina es Martina, no Martin A.
        a = aa.Anonimizador({"A1": "Juan Pérez García", "A2": "Javier García"}, False)
        self.assertEqual(a("jgarcia y jperez")[0], "[A2] y [A1]")
        a = aa.Anonimizador({"A1": "Juan Pérez", "A2": "Jorge Pérez", "A3": "Eva Gil"}, False)
        self.assertEqual(a("jperez | juanperez; C:\\Users\\egil; egil7 y la metodología ágil")[0],
                         "[ALUMNO] | [A1]; C:\\Users\\[A3]; [A3]7 y la metodología ágil")
        a = aa.Anonimizador({"A1": "Pere Zapata", "A2": "Ana Pérez", "A3": "Adrià Navarro", "A4": "Adrián Soler"}, False)
        self.assertEqual(a("Pérez y Adrián")[0], "[A2] y [A4]")

    def test_telefonos_de_otros_paises(self):
        a = aa.Anonimizador({}, False)
        for t in ["(555) 123-4567", "555-123-4567", "555.123.4567", "+1 555 123 4567", "1-800-555-0199",
                  "+1-712-555-0142", "07700 900123", "+44 7700 900123", "020 7946 0958", "0412 345 678",
                  "06 12 34 56 78", "+49 30 901820"]:
            self.assertEqual(a(f"tel {t}.")[0], "tel [TELEFONO].", t)
        self.assertEqual(a("SSN 078-05-1120")[0], "SSN [DNI]")

    def test_no_rompe_datos_tecnicos(self):
        a = anon()
        for t in ["IP 192.168.1.100 máscara 255.255.255.0", "ping 64.233.160.0", "fecha 2025-12-21",
                  "MAC 00:1A:2B:3C:4D:5E", "puerto 8080", "La IA dijo: 7,5 sobre 10"]:
            self.assertEqual(a(t)[0], t)

    def test_nombres_de_archivo(self):
        a = anon()
        for f, prohibidas in [("TrabajoJuanPerez.pdf", ["juan", "perez"]),
                              ("entrega_juan.odt", ["juan"]),
                              ("jperez_practica.pdf", ["jperez"]),
                              ("practicajuanperez.docx", ["juan", "perez"]),
                              ("treball_col·lado.odt", ["col·lado"]),
                              ("treball_collado.odt", ["collado"]),
                              ("LUCIA_COLLADO.pdf", ["lucia", "collado"]),
                              ("stefan-popescu.png", ["stefan", "popescu"]),
                              ("nunez_angels.docx", ["nunez", "angels"]),
                              ("PauD'AlessandroFerrer.odt", ["pau", "alessandro", "ferrer"])]:
            salida = a.nombre_archivo(f)
            for p in prohibidas:
                self.assertFalse(contiene(salida, p), f"{f} -> {salida}")
            self.assertEqual(Path(salida).suffix, Path(f).suffix)

    def test_nombres_de_archivo_en_ingles(self):
        for nombre, f, sale in [("Ian McDonald", "IanMcDonaldEssay.docx", "[A1]Essay.docx"),
                                ("Kevin Le", "KevinLeEssay.docx", "[A1]Essay.docx"),
                                ("Erin O'Brien", "Erin_O'Brien.pdf", "[A1].pdf"),
                                ("An Do", "an_do_essay.docx", "[A1]_essay.docx"),
                                ("Trần Thế Anh", "the_cell.docx", "the_cell.docx")]:
            self.assertEqual(aa.Anonimizador({"A1": nombre}, False).nombre_archivo(f), sale)

    def test_ocr_palabras_corrientes(self):
        a = aa.Anonimizador({"A1": "Rose Moore", "A2": "Paul Hart"}, False)
        t = "When it Rises, More light. Part of the plan."
        self.assertEqual(a(f"{aa.OCR_INI}{t}{aa.OCR_FIN}")[0], t)

    def test_ocr_aproximado(self):
        a = anon()
        t = f"{aa.OCR_INI}> Alumno: Juam Perex Garcla\n> lUsersjperez{aa.OCR_FIN}"
        salida = a(t)[0]
        for p in ["juam", "perex", "garcla", "jperez"]:
            self.assertFalse(contiene(salida, p), salida)
        self.assertNotIn(aa.OCR_INI, salida)


# --------------------------------------------------------------------------
def _palabra(rnd):
    sil = ["ma", "ri", "jo", "sé", "lu", "cí", "pé", "rez", "gar", "cía", "ñu", "ço", "col·la", "do",
           "an", "gels", "ștef", "àn", "ìa", "ber", "to", "ni", "na", "vi", "dal", "lo", "pez", "ü"]
    return "".join(rnd.choice(sil) for _ in range(rnd.randint(1, 3)))


def _nombre(rnd):
    if rnd.random() < 0.3:
        return rnd.choice(list(MUNDO))
    partes = [_palabra(rnd).capitalize() for _ in range(rnd.randint(1, 4))]
    if rnd.random() < 0.2:
        partes.insert(rnd.randint(1, len(partes)), rnd.choice(["de", "del", "de la", "i", "y", "San"]))
    nombre = " ".join(partes)
    if rnd.random() < 0.15:
        nombre = nombre.upper()
    if rnd.random() < 0.15 and len(partes) > 1:
        nombre = " ".join(partes[1:]) + ", " + partes[0]
    if rnd.random() < 0.1:
        nombre = nombre.replace(" ", "-", 1)
    return nombre


def _texto(rnd, nombres):
    trozos = []
    for _ in range(rnd.randint(3, 12)):
        r = rnd.random()
        if r < 0.45 and nombres:
            n = rnd.choice(nombres)
            ts = aa.tokens(n)
            sel = ts[:rnd.randint(1, len(ts))] if ts else [n]
            if rnd.random() < 0.3:
                sel = sel[::-1]
            w = rnd.choice([" ", ", ", " de ", "", ".", "_", "-"]).join(sel)
            w = rnd.choice([w, w.lower(), w.upper(), aa.sin_tildes(w), w.replace("·", ".")])
            trozos.append(w)
        elif r < 0.55:
            trozos.append(rnd.choice(["612 345 678", "12345678Z", "x@y.es", "12.345.678-Z", "10293847",
                                      "192.168.1.10", "96 123 45 67"]))
        else:
            trozos.append(rnd.choice(["la", "práctica", "red", "IP", "Usuario:", "C:\\Users\\", "Rosa",
                                      "mañana", "çà", "LLUÏSA", "\n", "|", "#"]))
    t = " ".join(trozos)
    if rnd.random() < 0.3:
        t = f"{aa.OCR_INI}{t}{aa.OCR_FIN}"
    if rnd.random() < 0.3:
        t = f"## Archivo 1: {aa.FN_INI}{t.replace(' ', '_')}.pdf{aa.FN_FIN}\n{t}"
    return t


def casos_paridad(semilla=20261221, n=150):
    rnd = random.Random(semilla)
    casos = [{"alumnos": ALUMNOS, "nia": False,
              "textos": [t for t, _ in CASOS_FUGA] + [f"{aa.OCR_INI}> Juam Perex lUsersjperez{aa.OCR_FIN}"],
              "archivos": ["TrabajoJuanPerez.pdf", "practicajuanperez.docx", "treball_col·lado.odt",
                           "LUCIA_COLLADO.pdf", "Ștefan.png", "derivando.txt"]}]
    textos = [t for fs in MUNDO.values() for t in fs] + [t for _, t in SIN_TOCAR]
    textos += ["tel (555) 123-4567, 07700 900123, +44 20 7946 0958 y 078-05-1120", "do an An Do the Thế"]
    for alumnos in [{f"A{100 + i}": n for i, n in enumerate(MUNDO)}] + [{"A500": n} for n in MUNDO]:
        casos.append({"alumnos": alumnos, "nia": False, "textos": textos + [f"{aa.OCR_INI}{t}{aa.OCR_FIN}" for t in textos],
                      "archivos": [t.replace(" ", "") + "Essay.docx" for t in textos]})
    for _ in range(n):
        alumnos = {f"A{100 + i}": _nombre(rnd) for i in rnd.sample(range(900), rnd.randint(1, 6))}
        nombres = list(alumnos.values())
        casos.append({"alumnos": alumnos, "nia": rnd.random() < 0.3,
                      "textos": [_texto(rnd, nombres) for _ in range(6)],
                      "archivos": [_texto(rnd, nombres).replace(" ", "_") + ".docx" for _ in range(3)]})
    return casos


@unittest.skipUnless(NODE, "node no está instalado")
class TestParidadJS(unittest.TestCase):
    def test_python_y_js_dan_lo_mismo(self):
        casos = casos_paridad()
        r = subprocess.run([NODE, str(RAIZ / "tests" / "comparar_js.mjs")], input=json.dumps(casos),
                           capture_output=True, text=True, encoding="utf-8", timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr)
        js = json.loads(r.stdout)
        fallos = []
        for caso, rjs in zip(casos, js):
            a = aa.Anonimizador(caso["alumnos"], caso["nia"])
            for t, (tjs, njs) in zip(caso["textos"], rjs["textos"]):
                tpy, npy = a(t)
                if (tpy, npy) != (tjs, njs):
                    fallos.append((caso["alumnos"], t, tpy, npy, tjs, njs))
            for f, fjs in zip(caso["archivos"], rjs["archivos"]):
                if a.nombre_archivo(f) != fjs:
                    fallos.append((caso["alumnos"], f, a.nombre_archivo(f), fjs))
        self.assertFalse(fallos, "Python y JS difieren:\n" + "\n".join(map(repr, fallos[:5])))


# --------------------------------------------------------------------------
class TestPrepararNotasFunciones(unittest.TestCase):
    def test_formatos_de_la_ia(self):
        for texto in ["codigo;nota;comentario\nA101;7,5;Bien; pero corto\n",
                      "Código,Nota,Comentario\n[A101],\"7,5\",\"Bien, pero corto\"\n",
                      "codigo\tnota\tcomentario\nA101\t7.5\tBien\n",
                      "```csv\ncodigo;nota;comentario\nA101;7,5/10;Bien\n```\n",
                      "| Código | Nota | Comentario |\n|---|---|---|\n| A101 | 7,5 | Bien |\n",
                      "a101;7,5;Bien\n"]:
            notas = pn.leer_notas_ia(pn.filas_de_texto(texto))
            self.assertIn("A101", notas, texto)
            self.assertEqual(pn.numero(notas["A101"][0]), 7.5, texto)

    def test_comentarios_con_comas(self):
        # Con más comas en los comentarios que puntos y coma, A114 acababa siendo un 114
        for sep in ";\t":
            t = f"code{sep}grade{sep}comment\n" + "".join(
                f"A{100 + i}{sep}8.5{sep}Good, clear, well argued, neat, done\n" for i in range(8))
            notas = pn.leer_notas_ia(pn.filas_de_texto(t))
            self.assertEqual(notas["A101"], ("8.5", "Good, clear, well argued, neat, done"))
        notas = pn.leer_notas_ia(pn.filas_de_texto("codigo,nota,comentario\nA101,7,5,Bien, pero corto\nA102,8,Bien\n"))
        self.assertEqual(notas, {"A101": ("7,5", "Bien, pero corto"), "A102": ("8", "Bien")})
        notas = pn.leer_notas_ia(pn.filas_de_texto("codigo;nota;comentario\nA101;7,5;Bien; pero corto\n"))
        self.assertEqual(notas["A101"], ("7,5", "Bien; pero corto"))

    def test_notas_no_numericas(self):
        for nota, maxima, x in [("7,5", 10, 7.5), ("8.25", 10, 8.25), ("7,5/10", 10, 7.5), ("8 puntos", 10, 8),
                                ("85%", 100, 85), ("17/20", 20, 17), ("7/10", None, 7),
                                ("17/20", 10, None), ("85%", 10, None), ("B+", 10, None), ("A1", 10, None),
                                ("", 10, None), ("NP", 10, None)]:
            self.assertEqual(pn.leer_nota(nota, maxima), x, (nota, maxima))

    def test_vacio_no_falla(self):
        self.assertEqual(pn.leer_notas_ia(pn.filas_de_texto("")), {})
        self.assertFalse(pn.es_hoja_aules(pn.filas_de_texto("\n\n")))

    def test_formato_nota(self):
        self.assertEqual(pn.formato(7.5, True), "7,5")
        self.assertEqual(pn.formato(10.0, False), "10")
        self.assertEqual(pn.formato(6.666, True), "6,67")
        self.assertIsNone(pn.numero("NP"))

    def test_clave_nombre(self):
        self.assertEqual(pn.clave_nombre("Pérez García, Juan"), pn.clave_nombre("Juan Pérez García"))


# --------------------------------------------------------------------------
def crear_docx(ruta, parrafos):
    import docx
    d = docx.Document()
    for p in parrafos:
        d.add_paragraph(p)
    d.core_properties.author = parrafos[0]
    d.save(str(ruta))


def crear_pdf(ruta, texto, clave=None):
    import pymupdf
    d = pymupdf.open()
    d.new_page().insert_text((50, 72), texto)
    if clave:
        d.save(str(ruta), encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw=clave, owner_pw=clave)
    else:
        d.save(str(ruta))


def crear_zip_aules(t: Path, nombre="SMR1-Tarea 3-4821.zip") -> Path:
    """ZIP como el de Aules con nombres difíciles y formatos variados."""
    e = t / "entregas"
    e.mkdir()
    alumnos = [("Juan Pérez García", 5101), ("Juan Pérez García", 5102), ("Lucía Col·lado i Martí", 5103),
               ("Ștefan Popescu", 5104), ("Núria Sánchez-Vidal", 5105)]
    for nombre_a, i in alumnos:
        (e / f"{nombre_a}_{i}_assignsubmission_file_").mkdir()
    d = lambda n, i: e / f"{n}_{i}_assignsubmission_file_"   # noqa: E731
    crear_docx(d(*alumnos[0]) / "PracticaJuanPerez.docx",
               ["Juan Pérez García", "hecho por juan pérez, usuario jperez", "Tel. 612 345 678, DNI 12.345.678-Z"])
    crear_pdf(d(*alumnos[1]) / "practica.pdf", "Alumno: PEREZ GARCIA, JUAN - ayuda de Lucia Collado")
    (d(*alumnos[2]) / "treball_col·lado.txt").write_text("Lucía Col·lado i Martí\nlucia.collado@alu.edu.gva.es",
                                                         encoding="utf-8")
    from pptx import Presentation
    prs = Presentation()
    dia = prs.slides.add_slide(prs.slide_layouts[1])
    dia.shapes.title.text = "Treball de LUCÍA COL·LADO"
    dia.notes_slide.notes_text_frame.text = "presentat per lucia collado"
    prs.save(str(d(*alumnos[2]) / "presentacio.pptx"))
    from openpyxl import Workbook
    wb = Workbook()
    wb.active.title = "Lucia"
    wb.active["A1"] = "Autora: Lucía Col·lado"
    wb.active["B2"] = "=SUM(1,2)"
    wb.save(str(d(*alumnos[2]) / "full.xlsx"))
    with zipfile.ZipFile(d(*alumnos[3]) / "stefan.zip", "w") as z:
        z.writestr("Ștefan/notas_stefan.doc", b"x")
        z.writestr("Ștefan/codigo.py", "# autor: stefan popescu\nprint('hola')\n")
    crear_pdf(d(*alumnos[4]) / "protegido.pdf", "Nuria Sanchez", clave="1234")
    (e / "Participante 5199_5199_assignsubmission_onlinetext_").mkdir()
    (e / "Participante 5199_5199_assignsubmission_onlinetext_" / "onlinetext.html").write_text(
        "<p>Texto anónimo</p>", encoding="utf-8")
    z = t / nombre
    with zipfile.ZipFile(z, "w") as zz:
        for f in sorted(e.rglob("*")):
            if f.is_file():
                zz.write(f, f.relative_to(e).as_posix())
    shutil.rmtree(e)
    return z


class Programa:
    """Copia de src/ en una carpeta temporal: allí se crea su propia carpeta PRIVADO."""

    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="test_anon_"))
        self.src = self.dir / "programa"
        self.src.mkdir()
        for f in (RAIZ / "src").glob("*.py"):
            shutil.copy(f, self.src)
        self.trabajo = self.dir / "Descargas"
        self.trabajo.mkdir()

    def anonimizar(self, *args):
        return subprocess.run([sys.executable, str(self.src / "anonimizar_aules.py"), *map(str, args), "--sin-ocr"],
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=600,
                              env={**os.environ, "DISPLAY": "", "WAYLAND_DISPLAY": ""})

    def preparar(self, *args):
        return subprocess.run([sys.executable, str(self.src / "preparar_notas.py"), *map(str, args)],
                              capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=120)

    def tablas(self):
        return sorted((self.src / "PRIVADO").glob("*.csv")) if (self.src / "PRIVADO").exists() else []

    def borrar(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class TestProgramaCompleto(unittest.TestCase):
    def setUp(self):
        self.p = Programa()
        self.addCleanup(self.p.borrar)

    def zip_aules(self, nombre="SMR1-Tarea 3-4821.zip"):
        return crear_zip_aules(self.p.trabajo, nombre)

    def hoja(self, ruta, cab, filas, delim=","):
        with ruta.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=delim, quoting=csv.QUOTE_ALL)
            w.writerow(cab)
            w.writerows(filas)

    def test_flujo_completo(self):
        z = self.zip_aules()
        r = self.p.anonimizar(z)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        salida = z.with_name(z.stem + "_anonimizado")
        todo = (salida / "00_todas_las_entregas.md").read_text(encoding="utf-8")
        for p in ["juan", "pérez", "perez", "garcía", "garcia", "jperez", "lucía", "lucia", "col·lado", "collado",
                  "ștefan", "stefan", "popescu", "núria", "nuria", "sánchez", "612 345", "12.345.678"]:
            self.assertFalse(contiene(todo, p), f"fuga de {p!r}")
        self.assertIn("PDF protegido con contraseña", todo)
        self.assertIn("P5199", todo)
        # dos alumnos con el mismo nombre: dos entregas distintas
        tabla = self.p.tablas()
        self.assertEqual(len(tabla), 1)
        filas = list(csv.DictReader(tabla[0].open(encoding="utf-8-sig"), delimiter=";"))
        self.assertEqual(len(filas), 5)
        self.assertEqual(sorted(f["id"] for f in filas), ["5101", "5102", "5103", "5104", "5105"])
        self.assertEqual(len(list(salida.glob("A*.md"))), 5)

        # Preparar notas con hoja de Aules en valenciano, columnas cambiadas de orden y ';'
        cod = {f["id"]: f["codigo"] for f in filas}
        notas = self.p.trabajo / "notas.csv"
        notas.write_text("Código;Nota;Comentari\n" + "\n".join(
            f"{cod[i]};{n};Bé {i}" for i, n in [("5101", "7,5"), ("5102", "9"), ("5103", "6"),
                                                ("5104", "8.25"), ("5105", "5")]) + "\nP5199;10;Perfecte\n",
            encoding="utf-8")
        hoja = self.p.trabajo / "Qualificacions-SMR1-Tarea 3-4821.csv"
        cab = ["Identificador", "Qualificació", "Nom complet", "Adreça electrònica", "Estat",
               "La qualificació es pot canviar", "Qualificació màxima", "Darrera modificació (qualificació)",
               "Comentaris de retroalimentació"]
        self.hoja(hoja, cab, [
            [f"Participant {i}", "", n, "", "", "Sí", "10,00", "", ""]
            for i, n in [(5101, "Juan Pérez García"), (5102, "Juan Pérez García"), (5103, "Col·lado i Martí, Lucía"),
                         (5104, "Ștefan Popescu"), (5105, "Núria Sánchez-Vidal"), (5199, "Participant 5199")]],
            delim=";")
        r = self.p.preparar(notas, hoja)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("BORRADA", r.stdout)
        self.assertEqual(self.p.tablas(), [])
        rellena = list(csv.reader(hoja.with_name(hoja.stem + "_RELLENA.csv").open(encoding="utf-8")))
        self.assertEqual([f[1] for f in rellena[1:]], ["7,5", "9", "6", "8,25", "5", "10"])
        self.assertEqual(rellena[1][8], "Bé 5101")
        self.assertEqual(rellena[2][8], "Bé 5102")

    def test_hoja_con_numeros_cambiados_o_nombres_estropeados(self):
        z = self.zip_aules()
        self.p.anonimizar(z)
        filas = list(csv.DictReader(self.p.tablas()[0].open(encoding="utf-8-sig"), delimiter=";"))
        cod = {f["id"]: f["codigo"] for f in filas}
        notas = self.p.trabajo / "notas.csv"
        notas.write_text("codigo;nota\n" + f"{cod['5103']};3\n{cod['5104']};4\n{cod['5105']};5\n", encoding="utf-8")
        hoja = self.p.trabajo / "hoja.csv"
        # números de Lucía y Ștefan intercambiados: manda el nombre; Núria con el nombre
        # estropeado al guardar con Excel: manda el número
        self.hoja(hoja, ["Identificador", "Nombre completo", "Calificación", "Calificación máxima"],
                  [["Participante 5104", "Lucía Col·lado i Martí", "", "10.00"],
                   ["Participante 5103", "Ștefan Popescu", "", "10.00"],
                   ["Participante 5105", "N?ria S?nchez-Vidal", "", "10.00"]])
        r = self.p.preparar(notas, hoja)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        rellena = list(csv.reader(hoja.with_name("hoja_RELLENA.csv").open(encoding="utf-8")))
        self.assertEqual([f[2] for f in rellena[1:]], ["3", "4", "5"])

    def test_tabla_de_otra_tarea_no_se_usa(self):
        z = self.zip_aules()
        self.p.anonimizar(z)
        filas = list(csv.DictReader(self.p.tablas()[0].open(encoding="utf-8-sig"), delimiter=";"))
        # la IA devuelve códigos de otra tarea; solo uno coincide por casualidad
        otros = [c for c in (f"A{x}" for x in range(100, 1000)) if c not in {f["codigo"] for f in filas}][:4]
        notas = self.p.trabajo / "notas.csv"
        notas.write_text("codigo;nota\n" + "\n".join(f"{c};5" for c in otros + [filas[0]["codigo"]]),
                         encoding="utf-8")
        r = self.p.preparar(notas)
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(len(self.p.tablas()), 1)            # no se ha borrado

    def test_codigos_desconocidos_no_borran(self):
        z = self.zip_aules()
        self.p.anonimizar(z)
        filas = list(csv.DictReader(self.p.tablas()[0].open(encoding="utf-8-sig"), delimiter=";"))
        libre = next(c for c in (f"A{x}" for x in range(100, 1000)) if c not in {f["codigo"] for f in filas})
        notas = self.p.trabajo / "notas.csv"
        notas.write_text("codigo;nota\n" + "\n".join(f"{f['codigo']};5" for f in filas) + f"\n{libre};4\n",
                         encoding="utf-8")
        r = self.p.preparar(notas)
        self.assertIn("NO se ha borrado", r.stdout)
        self.assertEqual(len(self.p.tablas()), 1)

    def test_notas_no_numericas_no_borran_la_tabla(self):
        self.p.anonimizar(self.zip_aules())
        with self.p.tablas()[0].open(encoding="utf-8-sig") as f:
            filas = list(csv.DictReader(f, delimiter=";"))
        hoja = self.p.trabajo / "hoja.csv"
        hoja.write_text("Identificador,Nombre completo,Calificación,Calificación máxima\n" + "".join(
            f"Participante {f['id']},{f['alumno']},,\"10,00\"\n" for f in filas), encoding="utf-8")
        notas = self.p.trabajo / "notas.csv"
        for mala in ("B+", "85%", "17/20", "14"):
            notas.write_text("codigo;nota;comentario\n" + "\n".join(
                f"{f['codigo']};{mala if i == 0 else 7};Bien, claro, ordenado, completo" for i, f in enumerate(filas)),
                encoding="utf-8")
            r = self.p.preparar(notas, hoja)
            self.assertIn("NO se ha borrado la tabla", r.stdout, mala)
            self.assertEqual(len(self.p.tablas()), 1, mala)
        notas.write_text(notas.read_text(encoding="utf-8").replace(";14;", ";7;"), encoding="utf-8")
        self.p.preparar(notas, hoja)
        self.assertEqual(len(self.p.tablas()), 0)
        with hoja.with_name("hoja_RELLENA.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual({x["Calificación"] for x in csv.DictReader(f)}, {"7"})

    def test_notas_vacias_no_fallan(self):
        vacio = self.p.trabajo / "vacio.csv"
        vacio.write_text("", encoding="utf-8")
        r = self.p.preparar(vacio)
        self.assertNotIn("Traceback", r.stderr)

    def test_zip_no_valido_vacio_y_no_aules(self):
        malo = self.p.trabajo / "malo.zip"
        malo.write_bytes(b"esto no es un zip")
        r = self.p.anonimizar(malo)
        self.assertNotIn("Traceback", r.stderr)
        self.assertIn("No puedo abrir", r.stderr + r.stdout)
        vacio = self.p.trabajo / "vacio.zip"
        zipfile.ZipFile(vacio, "w").close()
        r = self.p.anonimizar(vacio)
        self.assertEqual(r.returncode, 0, r.stderr)
        otro = self.p.trabajo / "fotos.zip"
        with zipfile.ZipFile(otro, "w") as zz:
            zz.writestr("leeme.txt", "hola")
        r = self.p.anonimizar(otro)
        self.assertIn("no parece una descarga de Moodle", r.stdout)
        self.assertEqual(self.p.tablas(), [])

    def test_carpeta_de_salida_ajena_no_se_borra(self):
        z = self.zip_aules()
        ajena = self.p.trabajo / "Documentos"
        ajena.mkdir()
        (ajena / "importante.txt").write_text("no me borres")
        r = self.p.anonimizar(z, "-o", ajena)
        self.assertNotEqual(r.returncode, 0)
        self.assertTrue((ajena / "importante.txt").exists())

    def test_zip_slip_y_enlaces(self):
        z = self.p.trabajo / "malicioso.zip"
        with zipfile.ZipFile(z, "w") as zz:
            zz.writestr("../../fuera.txt", "x")
            zz.writestr("/absoluto.txt", "x")
            zz.writestr("C:/windows.txt", "x")
            zz.writestr("Juan Pérez_1_assignsubmission_file_/../../../escapa.txt", "x")
            enlace = zipfile.ZipInfo("Juan Pérez_1_assignsubmission_file_/enlace.txt")
            enlace.external_attr = (0o120777 << 16)
            zz.writestr(enlace, "/etc/passwd")
        r = self.p.anonimizar(z)
        self.assertNotIn("Traceback", r.stderr)
        for f in ["fuera.txt", "absoluto.txt", "escapa.txt"]:
            self.assertFalse((self.p.dir / f).exists())
            self.assertFalse((self.p.trabajo / f).exists())
            self.assertFalse(Path("/", f).exists())
        todo = (self.p.trabajo / "malicioso_anonimizado" / "00_todas_las_entregas.md").read_text(encoding="utf-8")
        self.assertNotIn("root:", todo)

    def test_bomba_dentro_de_entrega(self):
        e = self.p.trabajo / "Juan Pérez_7_assignsubmission_file_"
        e.mkdir()
        with zipfile.ZipFile(e / "bomba.zip", "w", zipfile.ZIP_DEFLATED) as zz:
            for i in range(3):
                with zz.open(f"cero{i}.txt", "w", force_zip64=True) as f:
                    bloque = b"\0" * (1 << 20)
                    for _ in range(400):           # 400 MB cada uno, 1,2 GB en total
                        f.write(bloque)
        r = self.p.anonimizar(self.p.trabajo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("sospechoso", r.stdout)


def _hay_ocr():
    aa.USAR_OCR = True
    return aa.motor_ocr() is not None


class TestOCR(unittest.TestCase):
    @unittest.skipUnless(_hay_ocr(), "RapidOCR no está instalado")
    def test_captura_con_nombres(self):
        from PIL import Image, ImageDraw, ImageFont
        with tempfile.TemporaryDirectory() as d:
            im = Image.new("RGB", (900, 220), "white")
            dib = ImageDraw.Draw(im)
            try:
                letra = ImageFont.truetype("DejaVuSans.ttf", 34)
            except OSError:
                letra = ImageFont.load_default(size=34)
            dib.text((20, 20), "C:\\Users\\jperez> whoami", fill="black", font=letra)
            dib.text((20, 90), "Alumno: Juan Pérez García", fill="black", font=letra)
            dib.text((20, 150), "Compañera: lucia collado", fill="black", font=letra)
            im.save(Path(d) / "captura.png")
            md, _ = aa.convertir(Path(d) / "captura.png", Path(d))
        a = aa.Anonimizador({"A1": "Juan Pérez García", "A2": "Lucía Col·lado i Martí"}, False)
        salida = a(md)[0]
        self.assertIn("whoami", salida)
        for p in ["jperez", "juan", "pérez", "garcía", "lucia", "collado"]:
            self.assertFalse(contiene(salida, p), salida)


class TestSeguridadConversion(unittest.TestCase):
    def test_imagenes_fuera_del_documento(self):
        with tempfile.TemporaryDirectory() as d:
            md = "![](/etc/hostname) ![](../../etc/passwd) ![](http://example.com/x.png)"
            salida, n = aa.sustituir_imagenes(md, Path(d))
            self.assertEqual(n, 0)
            self.assertEqual(salida.count("imagen omitida"), 3)

    def test_html_no_lee_archivos_locales(self):
        with tempfile.TemporaryDirectory() as d:
            secreto = Path(d) / "secreto.txt"
            secreto.write_text("CONTENIDO SECRETO")
            h = Path(d) / "onlinetext.html"
            h.write_text(f'<p>hola</p><img src="{secreto}"><img src="file://{secreto}">', encoding="utf-8")
            tmp = Path(d) / "tmp"
            tmp.mkdir()
            md, aviso = aa.convertir(h, tmp)
            self.assertIn("hola", md)
            self.assertNotIn("SECRETO", md)
            self.assertFalse(any(f.read_bytes() == secreto.read_bytes()
                                 for f in tmp.rglob("*") if f.is_file()))

    def test_aviso_de_comprimido_sin_nombres(self):
        with tempfile.TemporaryDirectory() as d:
            z = Path(d) / "entrega.zip"
            with zipfile.ZipFile(z, "w") as zz:
                zz.writestr("notas_juan_perez.doc", b"x")
            md, aviso = aa.convertir(z, Path(d))
            a = aa.Anonimizador({"A1": "Juan Pérez García"}, False)
            salida = a(f"{md}\n> {aviso}")[0]
            self.assertNotIn("juan", salida.lower())
            self.assertNotIn("perez", salida.lower())


if __name__ == "__main__":
    unittest.main()
