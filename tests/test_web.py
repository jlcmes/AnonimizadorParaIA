#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prueba de la versión web (docs/) en un navegador real con Playwright.
Se salta si no están playwright y Chrome/Chromium.

    python3 -m pytest tests/test_web.py      (o: python3 -m unittest tests.test_web)

Sirve docs/ en un puerto libre de este ordenador, anonimiza un ZIP de Aules
con nombres difíciles, comprueba que no se escapa ningún nombre y que la página
no pide nada fuera de su propio origen, y después prepara las notas con una
hoja de Aules en valenciano y comprueba que la tabla se borra del navegador.
"""
import csv
import functools
import http.server
import json
import shutil
import sys
import tempfile
import threading
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_anonimizador import crear_zip_aules, contiene  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError:  # pragma: no cover
    sync_playwright = None
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")


class _Silencioso(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@unittest.skipUnless(sync_playwright and CHROME, "hace falta playwright y Chrome/Chromium")
class TestWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(_Silencioso, directory=str(RAIZ / "docs")))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}/index.html"
        cls.tmp = Path(tempfile.mkdtemp(prefix="test_web_"))

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_flujo_web(self):
        z = crear_zip_aules(self.tmp)
        origen = self.url.rsplit("/", 1)[0]
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
            ctx = b.new_context(accept_downloads=True, locale="es-ES")
            pg = ctx.new_page()
            fuera, errores = [], []
            pg.on("request", lambda r: fuera.append(r.url) if not r.url.startswith((origen, "blob:", "data:")) else None)
            pg.on("pageerror", lambda e: errores.append(str(e)))
            pg.goto(self.url)
            pg.uncheck("#ocr")
            pg.set_input_files("#archivo1", str(z))
            pg.wait_for_selector("#res1:not([hidden])", timeout=120000)
            vista = pg.input_value("#vista")
            for palabra in ["juan", "pérez", "perez", "garcía", "garcia", "jperez", "lucía", "lucia", "col·lado",
                            "collado", "ștefan", "stefan", "popescu", "núria", "nuria", "612 345", "12.345.678"]:
                self.assertFalse(contiene(vista, palabra), f"fuga de {palabra!r} en la web")
            self.assertIn("PDF protegido con contraseña", vista)
            t = json.loads(pg.evaluate("localStorage.getItem('anonimizador-aules:tablas')"))
            filas = list(t.values())[0]["filas"]
            self.assertEqual(sorted(f[2] for f in filas), ["5101", "5102", "5103", "5104", "5105"])
            cod = {f[2]: f[0] for f in filas}

            notas = self.tmp / "notas.csv"
            notas.write_text("Código;Nota;Comentari\n" + "".join(
                f"{cod[i]};{n};<img src=x onerror=alert(1)> {i}\n"
                for i, n in [("5101", "7,5"), ("5102", "9"), ("5103", "6"), ("5104", "8"), ("5105", "5")]),
                encoding="utf-8")
            hoja = self.tmp / "Qualificacions.csv"
            with hoja.open("w", encoding="cp1252", errors="replace", newline="") as f:   # guardada con Excel
                w = csv.writer(f, delimiter=";")
                w.writerow(["Identificador", "Nom complet", "Qualificació", "Qualificació màxima",
                            "Comentaris de retroalimentació"])
                for i, n in [(5101, "Juan Pérez García"), (5102, "Juan Pérez García"), (5103, "Col·lado i Martí, Lucía"),
                             (5104, "Stefan Popescu"), (5105, "Núria Sánchez-Vidal")]:
                    w.writerow([f"Participant {i}", n, "", "10,00", ""])
            descargas = []
            pg.on("download", lambda d: descargas.append(d))
            pg.set_input_files("#archivo2", [str(notas), str(hoja)])
            pg.locator("#log2").get_by_text("BORRADA").wait_for(timeout=20000)
            pg.wait_for_timeout(500)
            self.assertNotIn("<img", pg.inner_html("#log2"))
            self.assertEqual(json.loads(pg.evaluate("localStorage.getItem('anonimizador-aules:tablas')")), {})
            rellena = next(d for d in descargas if d.suggested_filename.endswith("_RELLENA.csv"))
            ruta = self.tmp / rellena.suggested_filename
            rellena.save_as(str(ruta))
            filas_h = list(csv.reader(ruta.open(encoding="utf-8")))
            self.assertEqual([f[2] for f in filas_h[1:]], ["7,5", "9", "6", "8", "5"])
            b.close()
        self.assertEqual(fuera, [], "la página ha pedido algo fuera de su origen")
        self.assertEqual(errores, [])

    def test_idioma_del_navegador(self):
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
            for loc, texto in [("en-US", "Anonymize the submissions"), ("fr-FR", "Anonymize the submissions"),
                               ("ca-ES", "Anonimitzar els lliuraments"), ("es-MX", "Anonimizar las entregas"),
                               ("eu-ES", "Anonimizar las entregas")]:
                pg = b.new_context(locale=loc).new_page()
                pg.goto(self.url)
                self.assertIn(texto, pg.inner_text("main"), loc)
                self.assertEqual(pg.evaluate("import('./js/idioma.js').then((m) => m.sinTraducir)"), [], loc)
            pg.click("[data-idioma=en]")
            pg.wait_for_url("**lang=en")
            self.assertIn("Anonymize the submissions", pg.inner_text("main"))
            b.close()


if __name__ == "__main__":
    unittest.main()
