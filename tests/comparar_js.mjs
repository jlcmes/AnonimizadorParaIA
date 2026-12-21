// Ejecuta las reglas de docs/js/anonimizador.js sobre los casos que recibe por
// la entrada estándar (JSON) y devuelve los resultados (JSON). Lo usa
// tests/test_anonimizador.py para comprobar que la web y el escritorio
// anonimizan exactamente igual.
import { readFileSync } from "node:fs";
import { Anonimizador } from "../docs/js/anonimizador.js";

const casos = JSON.parse(readFileSync(0, "utf-8"));
const salida = casos.map(({ alumnos, nia, textos, archivos }) => {
  const an = new Anonimizador(alumnos, !!nia);
  return {
    textos: textos.map((t) => { const r = an.anonimizar(t); return [r.texto, r.total]; }),
    archivos: archivos.map((a) => an.nombreArchivo(a)),
  };
});
process.stdout.write(JSON.stringify(salida));
