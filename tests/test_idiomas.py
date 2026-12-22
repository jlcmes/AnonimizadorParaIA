#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mantiene sincronizados el español y el inglés.

  - Cada texto L(...) del código (Python y web) y cada elemento data-t de index.html
    tiene su traducción, y no sobran traducciones de textos que ya no existen.
  - El programa completo funciona en inglés con un ZIP y una hoja de un Moodle en inglés,
    en el escritorio y en el navegador.
"""
import ast
import csv
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_anonimizador import NODE, Programa, contiene, crear_zip_aules  # noqa: E402
from textos_en import EN  # noqa: E402

FUGAS = ["juan", "pérez", "perez", "garcía", "jperez", "lucía", "lucia", "collado", "popescu", "núria", "612 345"]
CABECERA = ["Identifier", "Full name", "Email address", "Status", "Grade", "Maximum Grade", "Grade can be changed",
            "Last modified (submission)", "Last modified (grade)", "Feedback comments"]
ALUMNOS = [(5101, "Juan Pérez García"), (5102, "Juan Pérez García"), (5103, "Lucía Col·lado i Martí"),
           (5104, "Ștefan Popescu"), (5105, "Núria Sánchez-Vidal")]


def hoja_inglesa(ruta: Path):
    with ruta.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(CABECERA)
        for i, n in ALUMNOS:
            w.writerow([f"Participant {i}", n, "x@example.com", "Submitted for grading", "", "10.00", "Yes", "-", "-", ""])
    return ruta


def notas_inglesas(ruta: Path, cod):
    ruta.write_text("code;grade;comment\n" + "".join(f"{cod[str(i)]};{5 + k}.5;Good {i}\n"
                                                      for k, (i, _) in enumerate(ALUMNOS)), encoding="utf-8")
    return ruta


class TestTraducciones(unittest.TestCase):
    def test_python(self):
        usados = set()
        for f in (RAIZ / "src").glob("*.py"):
            for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "L" and isinstance(n.args[0], ast.Constant):
                    usados.add(n.args[0].value)
                    self.assertEqual(n.args[0].value.count("{}"), len(n.args) - 1, n.args[0].value)
        usados |= {"[TELEFONO]", "[ALUMNO]", "[DNI]", "[NIA]"}
        self.assertEqual(usados - set(EN), set(), "textos sin traducir")
        self.assertEqual(set(EN) - usados, set(), "traducciones que sobran")
        for es, en in EN.items():
            self.assertEqual(es.count("{}"), en.count("{}"), es)

    @unittest.skipUnless(NODE, "node no está instalado")
    def test_web(self):
        r = subprocess.run([NODE, str(RAIZ / "tests" / "textos_js.mjs")], capture_output=True, text=True, encoding="utf-8",
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


    def test_instaladores_al_dia(self):
        r = subprocess.run([sys.executable, str(RAIZ / "herramientas" / "crear_instaladores_en.py"), "--comprobar"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class TestProgramaEnIngles(unittest.TestCase):
    def test_moodle_en_ingles(self):
        p = Programa()
        self.addCleanup(p.borrar)
        os.environ["ANONIMIZADOR_IDIOMA"] = "en"
        self.addCleanup(os.environ.pop, "ANONIMIZADOR_IDIOMA", None)
        z = crear_zip_aules(p.trabajo, "Course-Assignment 3-4821.zip")
        r = p.anonimizar(z)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("Done: 6 submissions", r.stdout)
        todo = (z.with_name(z.stem + "_anonymized") / "00_all_submissions.md").read_text(encoding="utf-8")
        for f in FUGAS:
            self.assertFalse(contiene(todo, f), f)
        self.assertIn("# Submission A", todo)
        self.assertIn("[PHONE]", todo)
        self.assertNotIn("[TELEFONO]", todo)
        tabla = list((p.src / "PRIVATE").glob("*.csv"))
        self.assertEqual(len(tabla), 1)
        with tabla[0].open(encoding="utf-8-sig") as f:
            cod = {x["id"]: x["codigo"] for x in csv.DictReader(f, delimiter=";")}
        hoja = hoja_inglesa(p.trabajo / "Grades-Course-Assignment 3-4821.csv")
        r = p.preparar(notas_inglesas(p.trabajo / "grades.csv", cod), hoja)
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("DELETED", r.stdout)
        self.assertEqual(list((p.src / "PRIVATE").glob("*.csv")), [])
        with hoja.with_name(hoja.stem + "_FILLED.csv").open(encoding="utf-8-sig") as f:
            filas = list(csv.DictReader(f))
        self.assertEqual([x["Grade"] for x in filas], ["5.5", "6.5", "7.5", "8.5", "9.5"])
        self.assertEqual(filas[0]["Feedback comments"], "Good 5101")
        self.assertEqual(filas[0]["Maximum Grade"], "10.00")


if __name__ == "__main__":
    unittest.main()
