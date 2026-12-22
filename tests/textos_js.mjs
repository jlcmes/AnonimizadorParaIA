// Comprueba que cada texto L`...` de la web tiene traducción en textos_en.js y que no sobra ninguna.
// Lo usa tests/test_idiomas.py. No necesita dependencias: se ejecuta cada plantilla con un L que apunta la clave.
import { readFileSync } from "node:fs";
import { EN, EN_HTML } from "../docs/js/textos_en.js";
import { VA, VA_HTML } from "../docs/js/textos_va.js";

/** Claves de las plantillas L`...` (también las anidadas dentro de ${ }). */
function claves(src) {
  const out = [];
  const plantilla = (i) => { // i: justo después de la comilla invertida. Devuelve [clave, fin]
    let crudo = "";
    for (;;) {
      if (i >= src.length) throw new Error("plantilla sin cerrar");
      if (src[i] === "\\") { crudo += src.slice(i, i + 2); i += 2; }
      else if (src[i] === "`") return [Function("return `" + crudo + "`")(), i + 1];
      else if (src[i] === "$" && src[i + 1] === "{") { crudo += "{}"; i = codigo(i + 2, true); }
      else crudo += src[i++];
    }
  };
  const codigo = (i, dentro) => {
    let llaves = 0;
    while (i < src.length) {
      const c = src[i];
      if (dentro && c === "}" && llaves-- === 0) return i + 1;
      if (c === "{") llaves++;
      if (c === "`") { const l = src[i - 1] === "L" && !/\w/.test(src[i - 2]); const [k, f] = plantilla(i + 1); if (l) out.push(k); i = f; continue; }
      if (c === "/" && src[i + 1] === "*") { i = src.indexOf("*/", i) + 2; continue; }
      if (c === "/" && src[i + 1] === "/") { i = src.indexOf("\n", i); continue; }
      if (c === '"' || c === "'") { i++; while (i < src.length && src[i] !== c) i += src[i] === "\\" ? 2 : 1; i++; continue; }
      if (c === "/" && /[(,=:!&|>]\s*$/.test(src.slice(Math.max(0, i - 3), i))) { // expresión regular
        let clase = false; i++;
        while (i < src.length && (src[i] !== "/" || clase)) { if (src[i] === "\\") i++; else if (src[i] === "[") clase = true; else if (src[i] === "]") clase = false; i++; }
      }
      i++;
    }
    return i;
  };
  codigo(0, false);
  return out;
}

const usados = new Set();
for (const f of ["app.js", "extraer.js", "idioma.js"])
  for (const k of claves(readFileSync(new URL("../docs/js/" + f, import.meta.url), "utf-8"))) usados.add(k);
const problemas = [];
for (const [idioma, D] of Object.entries({ en: EN, va: VA })) {
  for (const k of usados) if (D[k] === undefined) problemas.push(`${idioma}: falta ${k}`);
  for (const [k, v] of Object.entries(D)) {
    if (!usados.has(k)) problemas.push(`${idioma}: sobra ${k}`);
    if (k.split("{}").length !== v.split("{}").length) problemas.push(`${idioma}: huecos {} distintos en ${k}`);
  }
}
for (const k of new Set([...Object.keys(EN_HTML), ...Object.keys(VA_HTML)]))
  if (!(k in EN_HTML && k in VA_HTML)) problemas.push("solo en un idioma: " + k);
if (usados.size < 40 || problemas.length) {
  console.log(usados.size + " textos\n" + problemas.join("\n"));
  process.exit(1);
}
