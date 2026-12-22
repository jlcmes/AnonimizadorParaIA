// Conversión de las entregas a Markdown, dentro del navegador.
// Equivale a la parte de conversión de src/anonimizar_aules.py.
import { FN_INI, FN_FIN, OCR_INI, OCR_FIN } from "./anonimizador.js";
import { L } from "./idioma.js";

const JSZip = window.JSZip;
let pdfjs = null;

const TEXTO = { ".txt": "", ".md": "markdown", ".py": "python", ".java": "java", ".c": "c", ".h": "c",
  ".cpp": "cpp", ".cs": "csharp", ".js": "javascript", ".ts": "typescript", ".php": "php", ".css": "css",
  ".sql": "sql", ".sh": "bash", ".bash": "bash", ".ps1": "powershell", ".bat": "bat", ".cmd": "bat",
  ".xml": "xml", ".json": "json", ".yml": "yaml", ".yaml": "yaml", ".csv": "", ".ini": "ini",
  ".conf": "", ".cfg": "", ".log": "" };
const IMAGENES = new Set([".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg", ".tif", ".tiff"]);
const ANTIGUOS = new Set([".doc", ".ppt", ".xls", ".pps", ".mdb"]);
const PROXIMAMENTE = new Set([".rtf"]);
export const opciones = { ocr: true };
const IMG_OMITIDA = L`*[imagen omitida]*`;
const MIME = { ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
  ".bmp": "image/bmp", ".webp": "image/webp", ".tif": "image/tiff", ".tiff": "image/tiff" };

// ------------------------------------------------------------------ OCR local (Tesseract.js)
let motor = null;
async function motorOcr() {
  if (motor === null) {
    try {
      const base = new URL("../vendor/tesseract/", import.meta.url).href;
      motor = await window.Tesseract.createWorker(["spa", "cat"], 1, {
        workerPath: base + "worker.min.js", corePath: base + "core", langPath: base + "lang", gzip: true });
    } catch (e) { console.error(e); motor = false; }
  }
  return motor || null;
}

/** Texto de una imagen (bytes o Blob). "" si no hay texto o no hay OCR. */
async function ocrImagen(datos, mime = "image/png") {
  const blob = datos instanceof Blob ? datos : new Blob([datos], { type: mime });
  if (!opciones.ocr || blob.size < 2000) return "";
  const m = await motorOcr();
  if (!m) return "";
  try {
    const { data } = await m.recognize(blob);
    const lineas = (data.lines || []).filter((l) => l.confidence >= 50).map((l) => l.text.trim()).filter(Boolean);
    return (lineas.length ? lineas.join("\n") : (data.text || "")).trim();
  } catch (e) { console.error(e); return ""; }
}

function bloqueOcr(texto, titulo = L`Imagen`) {
  if (!texto) return L`*[${titulo.toLowerCase()} sin texto]*`;
  const lineas = texto.split("\n").map((l) => "> " + l).join("\n");
  return L`\n> **${titulo}** (texto obtenido por OCR, puede contener errores):\n>\n${OCR_INI}${lineas}${OCR_FIN}\n`;
}

/** Sustituye las marcas de imagen por su texto OCR. imgs: [[marca, bytes, mime]] */
async function rellenarImagenes(md, imgs) {
  let leidas = 0;
  for (const [marca, bytes, mime] of imgs) {
    let r = IMG_OMITIDA;
    if (bytes && opciones.ocr && MIME[mime] !== undefined) { r = bloqueOcr(await ocrImagen(bytes, MIME[mime])); leidas++; }
    md = md.split(marca).join(r);
  }
  return { md, leidas };
}
const marcaImg = (n) => `\u2063IMG${n}\u2063`;
const rutaRel = (base, target) => {
  const partes = (base + target).split("/"), out = [];
  for (const p of partes) { if (p === "..") out.pop(); else if (p !== ".") out.push(p); }
  return out.join("/");
};
async function relaciones(z, rutaRels) {
  const f = z.file(rutaRels);
  const mapa = {};
  if (f) for (const r of new DOMParser().parseFromString(await f.async("string"), "application/xml").getElementsByTagName("Relationship"))
    mapa[r.getAttribute("Id")] = r.getAttribute("Target");
  return mapa;
}

export const extension = (n) => { const m = /\.[^./\\]+$/.exec(n); return m ? m[0].toLowerCase() : ""; };

/** Decodifica nombres de ZIP: UTF-8 si es válido; si no, Windows-1252 (ZIP sin marca UTF-8). */
export function decodificarNombre(bytes) {
  try { return new TextDecoder("utf-8", { fatal: true }).decode(bytes); }
  catch { return new TextDecoder("windows-1252").decode(bytes); }
}

export async function abrirZip(datos) {
  return JSZip.loadAsync(datos, { decodeFileName: decodificarNombre });
}

/** Tamaño descomprimido que declara el ZIP (contra "bombas" de compresión). */
export function tamanoZip(z) {
  const fs = Object.values(z.files);
  if (fs.length > 20000) return Infinity;
  return fs.reduce((t, f) => t + (f._data?.uncompressedSize || 0), 0);
}

export function leerTexto(bytes) {
  for (const enc of ["utf-8", "windows-1252"]) {
    try { return new TextDecoder(enc, { fatal: enc === "utf-8" }).decode(bytes).replace(/^\uFEFF/, ""); }
    catch { /* siguiente */ }
  }
  return new TextDecoder("latin1").decode(bytes);
}

const xml = (txt) => new DOMParser().parseFromString(txt, "application/xml");
const hijos = (el) => Array.from(el.children || []);
const local = (el) => el.localName;

function tablaMd(filas) {
  if (!filas.length) return "";
  const n = Math.max(...filas.map((f) => f.length));
  const norm = filas.map((f) => [...f, ...Array(n - f.length).fill("")].map((c) => c.replace(/\|/g, "/").replace(/\n/g, " ").trim()));
  return ["| " + norm[0].join(" | ") + " |", "|" + "---|".repeat(n), ...norm.slice(1).map((f) => "| " + f.join(" | ") + " |")].join("\n") + "\n";
}

// ------------------------------------------------------------------ Word (.docx)
async function convertirDocx(bytes) {
  const z = await JSZip.loadAsync(bytes);
  const doc = xml(await z.file("word/document.xml").async("string"));
  const body = doc.getElementsByTagNameNS("*", "body")[0];
  const salida = [];
  let imagenes = 0;
  const rels = await relaciones(z, "word/_rels/document.xml.rels");
  const imgs = [];

  const textoParrafo = (p) => {
    let t = "";
    for (const n of p.getElementsByTagNameNS("*", "*")) {
      const k = local(n);
      if (k === "t") t += n.textContent;
      else if (k === "tab") t += " ";
      else if (k === "br" || k === "cr") t += "\n";
      else if (k === "drawing" || k === "pict") {
        imagenes++;
        const blip = n.getElementsByTagNameNS("*", "blip")[0] || n.getElementsByTagNameNS("*", "imagedata")[0];
        const id = blip && (blip.getAttribute("r:embed") || blip.getAttribute("r:id"));
        const destino = id && rels[id] ? rutaRel("word/", rels[id]) : null;
        const marca = marcaImg(imgs.length);
        imgs.push([marca, destino, destino ? extension(destino) : ""]);
        t += ` ${marca} `;
      }
    }
    return t;
  };
  for (const el of hijos(body)) {
    if (local(el) === "p") {
      const estilo = el.getElementsByTagNameNS("*", "pStyle")[0]?.getAttribute("w:val") || "";
      const t = textoParrafo(el).trim();
      if (!t) continue;
      const m = /(?:Heading|Ttulo|Titulo|Title)(\d?)/i.exec(estilo);
      salida.push(m ? "#".repeat(Math.min(+m[1] || 1, 4)) + " " + t : (el.getElementsByTagNameNS("*", "numPr").length ? "- " + t : t));
    } else if (local(el) === "tbl") {
      const filas = Array.from(el.getElementsByTagNameNS("*", "tr")).map((tr) =>
        Array.from(tr.getElementsByTagNameNS("*", "tc")).map((tc) =>
          Array.from(tc.getElementsByTagNameNS("*", "p")).map(textoParrafo).join(" ")));
      salida.push(tablaMd(filas));
    }
  }
  for (const im of imgs) im[1] = im[1] && z.file(im[1]) ? await z.file(im[1]).async("uint8array") : null;
  const r = await rellenarImagenes(salida.join("\n\n"), imgs);
  return { md: r.md, imagenes, leidas: r.leidas };
}

// ------------------------------------------------------------------ LibreOffice Writer (.odt)
async function convertirOdt(bytes) {
  const z = await JSZip.loadAsync(bytes);
  const doc = xml(await z.file("content.xml").async("string"));
  const texto = doc.getElementsByTagNameNS("urn:oasis:names:tc:opendocument:xmlns:office:1.0", "text")[0];
  const salida = [];
  let imagenes = 0;
  const imgs = [];

  const enLinea = (el) => {
    let t = "";
    for (const n of el.childNodes) {
      if (n.nodeType === 3) t += n.nodeValue;
      else if (local(n) === "s") t += " ".repeat(+(n.getAttribute("text:c") || 1));
      else if (local(n) === "tab") t += " ";
      else if (local(n) === "line-break") t += "\n";
      else if (local(n) === "frame" || local(n) === "image") {
        const img = local(n) === "image" ? n : n.getElementsByTagNameNS("*", "image")[0];
        const href = img?.getAttribute("xlink:href");
        if (!img && local(n) === "frame") { t += enLinea(n); continue; }
        imagenes++;
        const marca = marcaImg(imgs.length);
        imgs.push([marca, href || null, href ? extension(href) : ""]);
        t += ` ${marca} `;
      }
      else t += enLinea(n);
    }
    return t;
  };
  const recorrer = (el, prefijo = "") => {
    for (const n of hijos(el)) {
      const k = local(n);
      if (k === "h") salida.push("#".repeat(Math.min(+(n.getAttribute("text:outline-level") || 1), 4)) + " " + enLinea(n).trim());
      else if (k === "p") { const t = enLinea(n).trim(); if (t) salida.push(prefijo + t); }
      else if (k === "list") recorrer(n, "- ");
      else if (k === "list-item" || k === "section") recorrer(n, prefijo);
      else if (k === "table") {
        const filas = Array.from(n.getElementsByTagNameNS("*", "table-row")).map((tr) =>
          hijos(tr).filter((c) => local(c) === "table-cell").map((c) => enLinea(c).trim()));
        salida.push(tablaMd(filas));
      }
    }
  };
  if (texto) recorrer(texto);
  for (const im of imgs) im[1] = im[1] && z.file(im[1]) ? await z.file(im[1]).async("uint8array") : null;
  const r = await rellenarImagenes(salida.join("\n\n"), imgs);
  return { md: r.md, imagenes, leidas: r.leidas };
}

// ------------------------------------------------------------------ PowerPoint (.pptx)
async function convertirPptx(bytes) {
  const z = await JSZip.loadAsync(bytes);
  const num = (p) => +(/(\d+)\.xml$/.exec(p)?.[1] || 0);
  const slides = Object.keys(z.files).filter((p) => /^ppt\/slides\/slide\d+\.xml$/.test(p)).sort((a, b) => num(a) - num(b));
  const salida = [];
  let imagenes = 0;
  const parrafos = (el) => Array.from(el.getElementsByTagNameNS("*", "p"))
    .filter((p) => p.namespaceURI?.includes("drawingml"))
    .map((p) => Array.from(p.getElementsByTagNameNS("*", "t")).map((t) => t.textContent).join(""))
    .filter((t) => t.trim()).join("\n");

  const imgs = [];
  for (const [i, ruta] of slides.entries()) {
    const doc = xml(await z.file(ruta).async("string"));
    const relsSlide = await relaciones(z, ruta.replace("slides/", "slides/_rels/") + ".rels");
    salida.push(L`### Diapositiva ${i + 1}\n`);
    const tree = doc.getElementsByTagNameNS("*", "spTree")[0];
    const visitar = (el) => {
      for (const n of hijos(el)) {
        const k = local(n);
        if (k === "grpSp") visitar(n);
        else if (k === "sp") { const t = parrafos(n); if (t) salida.push(t + "\n"); }
        else if (k === "pic") {
          imagenes++;
          const id = n.getElementsByTagNameNS("*", "blip")[0]?.getAttribute("r:embed");
          const destino = id && relsSlide[id] ? rutaRel("ppt/slides/", relsSlide[id]) : null;
          const marca = marcaImg(imgs.length);
          imgs.push([marca, destino, destino ? extension(destino) : ""]);
          salida.push(marca + "\n");
        }
        else if (k === "graphicFrame") {
          const tbl = n.getElementsByTagNameNS("*", "tbl")[0];
          if (tbl) salida.push(tablaMd(Array.from(tbl.getElementsByTagNameNS("*", "tr")).map((tr) =>
            Array.from(tr.getElementsByTagNameNS("*", "tc")).map(parrafos))));
        }
      }
    };
    if (tree) visitar(tree);
    // Notas del orador (a través de las relaciones de la diapositiva)
    const rels = z.file(ruta.replace("slides/", "slides/_rels/") + ".rels");
    if (rels) {
      const r = xml(await rels.async("string"));
      const nota = Array.from(r.getElementsByTagName("Relationship")).find((x) => /notesSlide/.test(x.getAttribute("Type")));
      if (nota) {
        const destino = "ppt/" + nota.getAttribute("Target").replace(/^\.\.\//, "");
        const f = z.file(destino);
        if (f) {
          const nd = xml(await f.async("string"));
          const cuerpo = Array.from(nd.getElementsByTagNameNS("*", "sp")).filter((sp) =>
            Array.from(sp.getElementsByTagNameNS("*", "ph")).some((ph) => ph.getAttribute("type") === "body"));
          const t = cuerpo.map(parrafos).join("\n").trim();
          if (t) salida.push(L`*Notas del orador:* ${t}\n`);
        }
      }
    }
  }
  for (const im of imgs) im[1] = im[1] && z.file(im[1]) ? await z.file(im[1]).async("uint8array") : null;
  const r = await rellenarImagenes(salida.join("\n"), imgs);
  return { md: r.md, imagenes, leidas: r.leidas };
}

// ------------------------------------------------------------------ Hojas de cálculo (.xlsx, .ods)
function convertirHoja(bytes, maxFilas = 200, maxCols = 30) {
  const wb = window.XLSX.read(bytes, { type: "array", cellFormula: true, cellText: true, cellDates: false });
  const salida = [];
  let recortado = false;
  for (const nombre of wb.SheetNames) {
    const ws = wb.Sheets[nombre];
    salida.push(L`### Hoja: ${nombre}\n`);
    if (!ws["!ref"]) { salida.push(L`*(hoja vacía)*\n`); continue; }
    const rango = window.XLSX.utils.decode_range(ws["!ref"]);
    const filas = Math.min(rango.e.r + 1, maxFilas), cols = Math.min(rango.e.c + 1, maxCols);
    recortado ||= rango.e.r + 1 > maxFilas || rango.e.c + 1 > maxCols;
    const datos = [], formulas = [];
    for (let r = 0; r < filas; r++) {
      const fila = [];
      for (let c = 0; c < cols; c++) {
        const cel = ws[window.XLSX.utils.encode_cell({ r, c })];
        let v = "";
        if (cel) {
          v = cel.w ?? (cel.v ?? "");
          if (cel.f) {
            const f = cel.f.replace(/^(of|ooow|msoxl):=?/, "").replace(/\[\./g, "[").replace(/:\./g, ":").replace(/[[\]]/g, "");
            formulas.push(`- ${window.XLSX.utils.encode_cell({ r, c })}: \`=${f}\``); if (v === "") v = "=" + f;
          }
        }
        fila.push(String(v).replace(/\|/g, "/").replace(/\n/g, " ").trim());
      }
      datos.push(fila);
    }
    while (datos.length && !datos[datos.length - 1].some(Boolean)) datos.pop();
    if (!datos.length) { salida.push(L`*(hoja vacía)*\n`); continue; }
    let n = cols;
    while (n > 1 && !datos.some((f) => f[n - 1])) n--;
    salida.push(L`| fila | ` + Array.from({ length: n }, (_, c) => window.XLSX.utils.encode_col(c)).join(" | ") + " |");
    salida.push("|---|" + "---|".repeat(n));
    datos.forEach((f, i) => salida.push(`| ${i + 1} | ` + f.slice(0, n).join(" | ") + " |"));
    if (formulas.length) salida.push(L`\n**Fórmulas** (con los nombres de función en inglés: SUM = SUMA):\n`, ...formulas);
    salida.push("");
  }
  return { md: salida.join("\n"), aviso: recortado ? L`hoja muy grande: solo se incluyen ${maxFilas} filas y ${maxCols} columnas` : null };
}

// ------------------------------------------------------------------ RAR y 7z (libarchive.js)
let libarchive = null;
async function extraerComprimido(bytes) {
  if (!libarchive) {
    libarchive = await import("../vendor/libarchive/libarchive.js");
    libarchive.Archive.init({ workerUrl: new URL("../vendor/libarchive/worker-bundle.js", import.meta.url).href });
  }
  const archivo = await libarchive.Archive.open(new File([bytes], "entrega"));
  const arbol = await archivo.extractFiles();
  const lista = [];
  const recorrer = (obj, ruta) => {
    for (const [k, v] of Object.entries(obj)) {
      if (v instanceof File || v instanceof Blob) lista.push([ruta + k, v]);
      else if (v && typeof v === "object") recorrer(v, ruta + k + "/");
    }
  };
  recorrer(arbol, "");
  if (archivo.close) await archivo.close();
  return lista;
}

// ------------------------------------------------------------------ PDF
async function convertirPdf(bytes) {
  if (!pdfjs) {
    pdfjs = await import("../vendor/pdf.min.mjs");
    pdfjs.GlobalWorkerOptions.workerSrc = new URL("../vendor/pdf.worker.min.mjs", import.meta.url).href;
  }
  const doc = await pdfjs.getDocument({ data: bytes, disableFontFace: true, useSystemFonts: false,
    isEvalSupported: false, stopAtErrors: false }).promise;
  const paginas = [];
  let escaneadas = 0;
  for (let i = 1; i <= doc.numPages; i++) {
    const pg = await doc.getPage(i);
    const tc = await pg.getTextContent();
    let t = "";
    for (const it of tc.items) t += it.str + (it.hasEOL ? "\n" : "");
    t = t.replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
    if (t.length < 20) {
      escaneadas++;
      if (opciones.ocr) {
        const vista = pg.getViewport({ scale: 2 });
        const lienzo = document.createElement("canvas");
        lienzo.width = Math.ceil(vista.width); lienzo.height = Math.ceil(vista.height);
        await pg.render({ canvasContext: lienzo.getContext("2d"), viewport: vista }).promise;
        const blob = await new Promise((ok) => lienzo.toBlob(ok, "image/png"));
        paginas.push(bloqueOcr(await ocrImagen(blob), L`Página ${i} escaneada`));
      } else paginas.push(L`*[página ${i} escaneada: OCR desactivado]*`);
    } else paginas.push(t);
  }
  await doc.destroy();
  return { md: paginas.join("\n\n"), escaneadas };
}

// ------------------------------------------------------------------ HTML (texto en línea de Moodle)
function convertirHtml(texto) {
  const d = new DOMParser().parseFromString(texto, "text/html");
  d.querySelectorAll("img").forEach((i) => i.replaceWith(IMG_OMITIDA));
  d.querySelectorAll("br").forEach((b) => b.replaceWith("\n"));
  d.querySelectorAll("p,div,li,h1,h2,h3,h4,tr").forEach((b) => b.append("\n"));
  d.querySelectorAll("li").forEach((li) => li.prepend("- "));
  return (d.body?.textContent || "").replace(/\n{3,}/g, "\n\n").trim();
}

/** Convierte un archivo. Devuelve { md, aviso }. */
export async function convertir(nombre, bytes, profundidad = 0) {
  const ext = extension(nombre);
  try {
    const avisoImg = (imagenes, leidas) => !imagenes ? null
      : leidas ? L`${leidas} imagen(es) leída(s) con OCR: revisa el texto`
        : L`${imagenes} imagen(es) omitida(s)${opciones.ocr ? "" : L` (OCR desactivado)`}`;
    if (ext === ".docx" || ext === ".odt" || ext === ".pptx") {
      const f = { ".docx": convertirDocx, ".odt": convertirOdt, ".pptx": convertirPptx }[ext];
      const { md, imagenes, leidas } = await f(bytes);
      return { md, aviso: avisoImg(imagenes, leidas) || (md.trim() ? null : L`documento vacío`) };
    }
    if (ext === ".pdf") {
      const { md, escaneadas } = await convertirPdf(bytes);
      return { md, aviso: !escaneadas ? null : opciones.ocr ? L`${escaneadas} página(s) leída(s) con OCR: revisa que el texto sea correcto`
        : L`${escaneadas} página(s) escaneada(s) sin leer (OCR desactivado)` };
    }
    if (ext === ".xlsx" || ext === ".xlsm" || ext === ".ods") return convertirHoja(bytes);
    if (ext === ".html" || ext === ".htm") return { md: convertirHtml(leerTexto(bytes)), aviso: null };
    if (ext in TEXTO) {
      const c = leerTexto(bytes);
      const valla = c.includes("```") ? "````" : "```";
      return { md: `${valla}${TEXTO[ext]}\n${c.trimEnd()}\n${valla}\n`, aviso: null };
    }
    if (IMAGENES.has(ext)) {
      if (!opciones.ocr || ext === ".svg") return { md: IMG_OMITIDA + "\n", aviso: ext === ".svg" ? L`imagen SVG no leída` : L`imagen omitida (OCR desactivado)` };
      return { md: bloqueOcr(await ocrImagen(bytes, MIME[ext])), aviso: L`imagen leída con OCR: revisa el texto` };
    }
    if (ANTIGUOS.has(ext)) return { md: "", aviso: L`formato antiguo de Office (${ext}) no admitido: pide al alumno que lo guarde como .docx/.pptx/.xlsx, o revísalo a mano` };
    if ((ext === ".zip" || ext === ".rar" || ext === ".7z") && profundidad === 0) {
      let lista;
      try {
        if (ext === ".zip") {
          const z = await abrirZip(bytes);
          if (tamanoZip(z) > 1024 ** 3) throw new Error("demasiado grande");
          lista = Object.entries(z.files).filter(([, f]) => !f.dir).map(([r, f]) => [r, f]);
        } else lista = await extraerComprimido(bytes);
      } catch (e) { return { md: "", aviso: L`${ext} dañado, con contraseña, sospechoso o no admitido: revísalo a mano` }; }
      const partes = [], avisos = [];
      for (const [ruta, f] of lista) {
        if (ruta.includes("__MACOSX") || /(^|\/)\./.test(ruta)) continue;
        const n = ruta.split("/").pop();
        if (/^(thumbs\.db|desktop\.ini)$/i.test(n)) continue;
        const datos = f.async ? await f.async("uint8array") : new Uint8Array(await f.arrayBuffer());
        const r = await convertir(n, datos, 1);
        partes.push(`#### ${FN_INI}${n}${FN_FIN}\n\n${r.md}`);
        if (r.aviso) avisos.push(`${FN_INI}${n}${FN_FIN}: ${r.aviso}`);
      }
      return { md: partes.join("\n"), aviso: avisos.join("; ") || null };
    }
    if (PROXIMAMENTE.has(ext)) return { md: "", aviso: L`formato ${ext} todavía no admitido en la versión web: usa la versión de escritorio o revísalo a mano` };
    return { md: "", aviso: L`formato ${ext || L`sin extensión`} no convertido: revísalo a mano` };
  } catch (e) {
    if (e?.name === "PasswordException") return { md: "", aviso: L`PDF protegido con contraseña: revísalo a mano` };
    // el mensaje puede llevar nombres: se anonimiza como un nombre de archivo
    return { md: "", aviso: L`error al convertir (${FN_INI}${e.message || e}${FN_FIN})` };
  }
}
