// Idioma de la página. El código está escrito en español: L`texto ${dato}` devuelve el texto
// en español o su traducción (textos_en.js, textos_va.js). Un solo programa para los tres idiomas.
// Se elige con ?lang=es|va|en, con los botones de la cabecera o según el idioma del navegador.
import { EN, EN_HTML } from "./textos_en.js";
import { VA, VA_HTML } from "./textos_va.js";

const GUARDADO = "anonimizador-aules:idioma";
const valido = (v) => (["es", "va", "en"].includes(v) ? v : null);
function elegir() {
  const url = valido(new URLSearchParams(location.search).get("lang"));
  if (url) return url;
  try { const g = valido(localStorage.getItem(GUARDADO)); if (g) return g; } catch { /* sin almacenamiento */ }
  const nav = navigator.language || "es"; // el idioma principal del navegador
  return /^ca\b/i.test(nav) ? "va" : /^(es|gl|eu)\b/i.test(nav) ? "es" : "en";
}
export const idioma = elegir();
const TEXTOS = { es: {}, en: EN, va: VA }[idioma], TEXTOS_HTML = { es: {}, en: EN_HTML, va: VA_HTML }[idioma];

export function cambiarIdioma(nuevo) {
  try { localStorage.setItem(GUARDADO, nuevo); } catch { /* sin almacenamiento */ }
  const u = new URL(location.href);
  u.searchParams.set("lang", nuevo);
  location.replace(u);
}

export function L(trozos, ...datos) {
  const es = trozos.join("{}");
  const partes = (TEXTOS[es] ?? es).split("{}");
  return partes.reduce((t, p, i) => t + datos[i - 1] + p);
}

/** [TELEFONO] -> [PHONE], etc. Se hace al final: las reglas no dependen del idioma. */
export const traducirEtiquetas = (t) => [L`[TELEFONO]`, L`[ALUMNO]`, L`[DNI]`, L`[NIA]`]
  .reduce((s, e, i) => s.split(["[TELEFONO]", "[ALUMNO]", "[DNI]", "[NIA]"][i]).join(e), t);

// La página: se traduce antes de que app.js ponga los botones en marcha
export const sinTraducir = [];
if (idioma !== "es") {
  document.documentElement.lang = idioma === "va" ? "ca-ES-valencia" : idioma;
  for (const el of document.querySelectorAll("[data-t]")) {
    const es = el.innerHTML.replace(/\s+/g, " ").trim();
    if (TEXTOS_HTML[es] !== undefined) el.innerHTML = TEXTOS_HTML[es]; else sinTraducir.push(es);
  }
}
document.querySelectorAll("[data-idioma]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.idioma === idioma)));
