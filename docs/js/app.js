// Anonimizador para Moodle — versión web. Todo se ejecuta en este navegador:
// la página no tiene permiso para conectarse a ningún sitio (ver la cabecera
// Content-Security-Policy de index.html).
import { Anonimizador, codigosAleatorios, clave, cmp, FN_INI, FN_FIN } from "./anonimizador.js";
import { abrirZip, convertir, opciones, leerTexto, tamanoZip } from "./extraer.js";
import { L, idioma, cambiarIdioma, traducirEtiquetas } from "./idioma.js";

export const VERSION = "1.3";
const $ = (s) => document.querySelector(s);
const RE_ENTREGA = /^(.+?)_(\d+)_assignsubmission_([a-z]+)_?(.*)$/;
// (con grupos, delante va el nombre del grupo: "SMR1A-Participante 123456")
const RE_PARTICIPANTE = /^(?:.*-)?(participante|participant)\s*(\d+)$/i;
const MAX_ZIP_AULES = 2 * 1024 ** 3; // descomprimido, para no colgar el navegador
const ALMACEN = "anonimizador-aules:tablas";
const DIAS = 30;

// ------------------------------------------------------------ tablas en el navegador
const leerTablas = () => { try { return JSON.parse(localStorage.getItem(ALMACEN) || "{}"); } catch { return {}; } };
const guardarTablas = (t) => localStorage.setItem(ALMACEN, JSON.stringify(t));

function purgarTablasAntiguas() {
  const t = leerTablas(), limite = Date.now() - DIAS * 864e5, borradas = [];
  for (const [k, v] of Object.entries(t)) if (v.creada < limite) { delete t[k]; borradas.push(k); }
  guardarTablas(t);
  return borradas;
}

function pintarTablas() {
  const t = leerTablas(), cont = $("#tablas");
  const claves = Object.keys(t);
  if (!claves.length) { cont.innerHTML = L`<p class='suave'>No hay ninguna tabla guardada en este navegador.</p>`; return; }
  cont.innerHTML = "<ul>" + claves.map((k) => L`<li><b>${esc(k)}</b> · ${t[k].filas.length} alumnos · ${new Date(t[k].creada).toLocaleDateString(idioma === "es" ? "es-ES" : idioma === "va" ? "ca-ES" : undefined)}
    <button class="peq sec2" data-copia="${esc(k)}">Guardar copia</button> <button class="peq" data-borrar="${esc(k)}">Borrar</button></li>`).join("") + "</ul>";
  cont.querySelectorAll("[data-copia]").forEach((b) => b.onclick = () => {
    const k = b.dataset.copia, v = leerTablas()[k];
    descargar(L`PRIVADO_tabla_${k}.json`, JSON.stringify({ tarea: k, ...v }, null, 1), "application/json");
  });
  cont.querySelectorAll("[data-borrar]").forEach((b) => b.onclick = () => {
    const t2 = leerTablas(); delete t2[b.dataset.borrar]; guardarTablas(t2); pintarTablas();
  });
}

// ------------------------------------------------------------ utilidades
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function descargar(nombre, contenido, tipo = "text/plain;charset=utf-8") {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(contenido instanceof Blob ? contenido : new Blob([contenido], { type: tipo }));
  a.download = nombre;
  document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

function zonaArchivos(zona, input, alSoltar) {
  zona.addEventListener("click", () => input.click());
  input.addEventListener("change", () => { if (input.files.length) alSoltar([...input.files]); input.value = ""; });
  zona.addEventListener("dragover", (e) => { e.preventDefault(); zona.classList.add("encima"); });
  zona.addEventListener("dragleave", () => zona.classList.remove("encima"));
  zona.addEventListener("drop", (e) => { e.preventDefault(); zona.classList.remove("encima"); alSoltar([...e.dataTransfer.files]); });
}

// ------------------------------------------------------------ 1. ANONIMIZAR
let resultado = null; // { tarea, entregas: {codigo: md}, todas }

async function anonimizar(archivo) {
  const log = $("#log1"), out = $("#res1");
  out.hidden = true;
  log.innerHTML = L`Leyendo <b>${esc(archivo.name)}</b>…`;
  const tarea = archivo.name.replace(/\.zip$/i, "");
  let z;
  try { z = await abrirZip(await archivo.arrayBuffer()); }
  catch { log.innerHTML = L`<p class='error'>[X] No es un ZIP válido. Descarga otra vez las entregas desde Moodle.</p>`; return; }
  if (tamanoZip(z) > MAX_ZIP_AULES) { log.innerHTML = L`<p class='error'>[X] El ZIP es demasiado grande para la versión web: usa la versión de escritorio.</p>`; return; }

  // Si todo va dentro de una única carpeta, se entra en ella
  let rutas = Object.keys(z.files).filter((r) => !z.files[r].dir && !r.includes("__MACOSX"));
  const primeros = new Set(rutas.map((r) => r.split("/")[0]));
  let prefijo = "";
  if (primeros.size === 1 && rutas.every((r) => r.includes("/")) && !RE_ENTREGA.test([...primeros][0])) prefijo = [...primeros][0] + "/";

  // La clave es el número de participante de la carpeta (el mismo que la columna
  // "Identificador" de la hoja de Moodle): así dos alumnos que se llamen igual no se mezclan.
  const grupos = new Map(); // clave -> { nombre, id, archivos: [[nombreArchivo, ruta]] }
  for (const r of rutas) {
    const rel = r.slice(prefijo.length);
    const [raiz, ...resto] = rel.split("/");
    const m = RE_ENTREGA.exec(raiz);
    let k, nombre = null, nombreArch;
    if (!m) { k = L`SIN_ALUMNO`; nombreArch = rel; }
    else {
      nombre = m[1].trim();
      const part = RE_PARTICIPANTE.exec(nombre);
      k = part ? "P" + part[2] : "@" + m[2];
      if (part) nombre = null;
      nombreArch = resto.length ? resto.join("/") : m[4];
      if (m[3] === "onlinetext" && /onlinetext\.html$/i.test(nombreArch || "")) nombreArch = L`texto_en_linea.html`;
    }
    if (!grupos.has(k)) grupos.set(k, { nombre, id: m ? m[2] : null, archivos: [] });
    grupos.get(k).archivos.push([nombreArch || raiz, r]);
  }

  const claves = [...grupos.keys()].filter((k) => k.startsWith("@"));
  const codigos = codigosAleatorios(claves.length);
  const codigoDe = new Map(claves.map((k, i) => [k, codigos[i]]));
  const alumnos = Object.fromEntries(claves.map((k) => [codigoDe.get(k), grupos.get(k).nombre]));
  const anon = new Anonimizador(alumnos, $("#nia").checked);

  const entregas = {}, avisos = [], resumen = [];
  const orden = [...grupos.keys()].map((k) => [codigoDe.get(k) || k, k]).sort((a, b) => cmp(a[0], b[0]));
  let n = 0;
  for (const [codigo, k] of orden) {
    const g = grupos.get(k);
    let md = L`# Entrega ${codigo}\n`;
    g.archivos.sort((a, b) => cmp(a[0], b[0]) || cmp(a[1], b[1]));
    for (const [i, [nombreArch, ruta]] of g.archivos.entries()) {
      log.innerHTML = L`Convirtiendo ${++n} de ${rutas.length}…`;
      const r = await convertir(nombreArch, await z.file(ruta).async("uint8array"));
      md += L`\n## Archivo ${i + 1}: ${anon.nombreArchivo(nombreArch)}\n`;
      if (r.aviso) { md += `\n> ⚠️ ${r.aviso}\n`; avisos.push([codigo, anon.nombreArchivo(nombreArch), r.aviso.split(FN_INI).join("").split(FN_FIN).join("")]); }
      md += "\n" + r.md.trim() + "\n";
    }
    const { texto, total } = anon.anonimizar(md);
    entregas[codigo] = traducirEtiquetas(texto);
    resumen.push([codigo, g.archivos.length, total]);
  }

  // Tabla de correspondencia: solo en este navegador
  if (claves.length) {
    const t = leerTablas();
    if (t[tarea] && !window.confirm(L`Ya anonimizaste «${tarea}» en este navegador.\n\nSi continúas, los alumnos reciben códigos NUEVOS y las notas que te dé la IA con los códigos anteriores ya no servirán.\n\n¿Anonimizarla de nuevo?`)) {
      log.innerHTML = L`<p>No se ha cambiado nada: la tabla anterior sigue guardada.</p>`; return;
    }
    t[tarea] = { creada: Date.now(), filas: claves.map((k) => [codigoDe.get(k), grupos.get(k).nombre, grupos.get(k).id]) };
    guardarTablas(t);
  }
  const todas = Object.values(entregas).join("\n\n---\n\n");
  resultado = { tarea, entregas, todas };

  log.innerHTML = "";
  $("#resumen1").innerHTML = L`<p class="ok">Listo: ${resumen.length} entregas, ${rutas.length} archivos.</p>
    <table><tr><th>Código</th><th>Archivos</th><th>Datos anonimizados</th></tr>
    ${resumen.map(([c, a, t]) => `<tr><td>${c}</td><td>${a}</td><td>${t}</td></tr>`).join("")}</table>
    ${claves.length ? "" : L`<p class='aviso'>[!] Este ZIP no parece una descarga de Moodle (no hay carpetas de alumnos).</p>`}
    ${avisos.length ? L`<div class="aviso"><b>Revisa a mano:</b><ul>${avisos.map(([c, f, a]) => `<li>${c} · ${esc(f)}: ${esc(a)}</li>`).join("")}</ul></div>` : ""}`;
  $("#vista").value = todas;
  out.hidden = false;
  pintarTablas();
}

// ------------------------------------------------------------ 2. PREPARAR NOTAS
function filasDeTexto(texto) {
  texto = texto.replace(/^\uFEFF/, "").replace(/^\s*```[a-zA-Z]*\s*$/gm, "");
  const md = texto.split(/\r?\n/).filter((l) => l.trim().startsWith("|"));
  if (md.length >= 2) {
    return md.map((l) => l.trim().replace(/^\||\|$/g, "").split("|").map((c) => c.trim()))
      .filter((c) => !c.every((x) => /^:?-{2,}:?$/.test(x) || !x));
  }
  const delim = delimitador(texto);
  const filas = parseCsv(texto.trim(), delim).filter((f) => f.some((c) => c.trim()));
  return esHojaMoodle(filas) ? filas : filas.map((f) => recomponer(f, filas[0].length, delim));
}

const esHojaMoodle = (filas) => filas.length > 0 && ["identificador", "identifier", "identificador unic"].includes(clave(filas[0][0] || ""));

/** El separador se mira junto al primer código (A101;7,5;...) o en la cabecera: los
 * comentarios pueden llevar más comas que separadores tiene el archivo. */
function delimitador(texto) {
  const m = /^[^\p{L}\p{N}_\n]*(?:A\d{3}|P\d+)[^\p{L}\p{N}_\n;,\t]*([;,\t])/imu.exec(texto);
  if (m) return m[1];
  const cabecera = texto.split(/\r?\n/).find((l) => l.trim()) || "";
  return [";", ",", "\t"].sort((a, b) => cabecera.split(b).length - cabecera.split(a).length)[0];
}

/** Fila con más celdas que la cabecera: la IA no ha puesto comillas a una nota con
 * coma decimal (A101,7,5,Bien) o a un comentario que lleva el separador. */
function recomponer(f, n, delim) {
  if (n < 2 || f.length <= n) return f;
  if (delim === "," && f.slice(1, 3).every((c) => /^\s*\d+\s*$/.test(c))) f = [f[0], `${f[1].trim()},${f[2].trim()}`, ...f.slice(3)];
  return [...f.slice(0, n - 1), f.slice(n - 1).join(delim)];
}

function parseCsv(t, d) {
  const filas = []; let fila = [], campo = "", comillas = false;
  for (let i = 0; i < t.length; i++) {
    const c = t[i];
    if (comillas) {
      if (c === '"') { if (t[i + 1] === '"') { campo += '"'; i++; } else comillas = false; }
      else campo += c;
    } else if (c === '"') comillas = true;
    else if (c === d) { fila.push(campo); campo = ""; }
    else if (c === "\n" || c === "\r") { if (c === "\r" && t[i + 1] === "\n") i++; fila.push(campo); filas.push(fila); fila = []; campo = ""; }
    else campo += c;
  }
  fila.push(campo); filas.push(fila);
  return filas;
}

/** Igual para "Juan Pérez García" y "Pérez García, Juan" */
const claveNombre = (n) => clave(n).split(" ").sort().join(" ");
const csvCelda = (v) => '"' + String(v ?? "").replace(/"/g, '""') + '"';
const columna = (cab, claves, evitar = []) => cab.findIndex((c) => { const k = clave(c); return claves.some((x) => k.includes(x)) && !evitar.some((x) => k.includes(x)); });

function leerNotasIa(filas) {
  if (!filas.length) return new Map();
  const cab = filas[0];
  let ic = columna(cab, ["codigo", "codi", "code", "alumno", "student"]), inota = columna(cab, ["nota", "calificacion", "qualificacio", "grade", "puntuacion", "score"]);
  let icom = columna(cab, ["comentario", "retroal", "feedback", "observ", "comentari", "comment"]);
  let datos = filas.slice(1);
  if (ic < 0 || inota < 0) { ic = 0; inota = 1; icom = cab.length > 2 ? 2 : -1; datos = filas; }
  const notas = new Map();
  for (const f of datos) {
    const m = /\b(?:A\d{3}|P\d+)\b/i.exec(f[ic] || "");
    if (!m) continue;
    notas.set(m[0].toUpperCase(), [(f[inota] || "").trim(), icom >= 0 ? (f[icom] || "").trim() : ""]);
  }
  return notas;
}

function numero(n) { const m = /-?\d+(?:[.,]\d+)?/.exec(n || ""); return m ? parseFloat(m[0].replace(",", ".")) : null; }
/** El número de una nota (7,5 | 7.5 | 7,5/10 | 8 puntos), o null si no se puede pasar a
 * Moodle tal cual: letras (B+), porcentajes o notas sobre otra escala (17/20). */
function leerNota(nota, maxima) {
  const m = /^\s*(-?\d+(?:[.,]\d+)?)\s*(?:\/\s*(\d+(?:[.,]\d+)?)|(%)|(?:p|pt|pts|punt|punts|puntos?|points?)\.?)?\s*$/i.exec(nota || "");
  if (!m) return null;
  const sobre = m[3] ? 100 : numero(m[2]);
  return sobre !== null && maxima !== null && sobre !== maxima ? null : numero(m[1]);
}
function formato(x, coma) { const t = x.toFixed(2).replace(/0+$/, "").replace(/\.$/, ""); return coma ? t.replace(".", ",") : t; }

async function prepararNotas(archivos) {
  const log = $("#log2");
  let notas = new Map(), hoja = null, nombreHoja = null;
  for (const f of archivos) {
    const filas = filasDeTexto(leerTexto(new Uint8Array(await f.arrayBuffer())));
    if (esHojaMoodle(filas)) { hoja = filas; nombreHoja = f.name; }
    else { const n = leerNotasIa(filas); if (n.size) notas = new Map([...notas, ...n]); }
  }
  if (!notas.size) { log.innerHTML = L`<p class='error'>[X] No he encontrado notas con códigos (A123). Pide a la IA el archivo notas.csv con las columnas codigo;nota;comentario.</p>`; return; }

  // Buscar la tabla de esta tarea en el navegador
  const codsA = [...notas.keys()].filter((c) => c.startsWith("A"));
  let tareaTabla = null, tabla = new Map(), ids = new Map();
  if (codsA.length) {
    const t = leerTablas();
    const puntuadas = Object.entries(t).map(([k, v]) => [k, codsA.filter((c) => v.filas.some((f) => f[0] === c)).length])
      .filter(([, p]) => p > 0).sort((a, b) => b[1] - a[1]);
    if (!puntuadas.length) { log.innerHTML = L`<p class='error'>[X] Ninguna tabla guardada en este navegador contiene estos códigos. ¿Anonimizaste la tarea en otro ordenador o navegador, o ya pasaste las notas?</p>`; return; }
    // Los códigos son aleatorios: una tabla de OTRA tarea puede compartir uno o dos por casualidad
    if (puntuadas[0][1] * 2 < codsA.length) { log.innerHTML = L`<p class='error'>[X] Solo ${puntuadas[0][1]} de ${codsA.length} códigos están en alguna tabla de este navegador: no parece la tarea correcta (¿ya pasaste estas notas?). No se ha borrado nada.</p>`; return; }
    tareaTabla = puntuadas[0][0];
    const empatadas = puntuadas.filter(([, p]) => p === puntuadas[0][1]).map(([k]) => k);
    if (empatadas.length > 1) {
      const r = window.prompt(L`Varias tablas encajan con estos códigos. Escribe el número de la tarea correcta:\n`
        + empatadas.map((k, i) => `${i + 1}. ${k}`).join("\n"), "1");
      const i = parseInt(r, 10);
      if (!(i >= 1 && i <= empatadas.length)) { log.innerHTML = L`<p class='error'>[X] No se ha elegido ninguna tabla. No se ha borrado nada.</p>`; return; }
      tareaTabla = empatadas[i - 1];
    }
    tabla = new Map(t[tareaTabla].filas.map((f) => [f[0], f[1]]));
    ids = new Map(t[tareaTabla].filas.map((f) => [f[0], f[2] ? String(f[2]) : ""]));
  }
  for (const c of notas.keys()) if (c.startsWith("P")) tabla.set(c, L`Participante ` + c.slice(1));
  const desconocidos = [...notas.keys()].filter((c) => !tabla.has(c));
  const sinNota = [...tabla.keys()].filter((c) => !notas.has(c));

  const salida = [];
  if (tareaTabla) salida.push(L`Tabla usada: <b>${esc(tareaTabla)}</b>`);
  let noEncontrados = [];
  const porEncima = [], noValidas = [];
  if (hoja) {
    const cab = hoja[0], inomC = columna(cab, ["nombre", "nom complet", "full name"]), inom = inomC < 0 ? 1 : inomC;
    const inota = columna(cab, ["calificacion", "qualificacio", "grade"], ["maxima", "maxim", "maximum", "cambiada", "canviada", "canviar", "changed", "modific", "modified"]);
    const imax = columna(cab, ["maxima", "maxim", "maximum"]);
    const icom = columna(cab, ["comentario", "comentaris", "retroal", "retroac", "feedback"]);
    if (inota < 0) { log.innerHTML = L`<p class='error'>[X] La hoja de Moodle no tiene columna de calificación. No se ha borrado nada.</p>`; return; }
    const coma = imax >= 0 && hoja.slice(1).some((f) => (f[imax] || "").includes(","));
    // Cada fila se busca por su número de participante ("Participante 123456", el mismo
    // de la carpeta del ZIP) y, si no, por el nombre (si no está repetido)
    const codigoDeId = new Map([...ids].filter(([, i]) => i).map(([c, i]) => [i, c]));
    const porNombre = new Map();
    for (const [c, a] of tabla) { const k = claveNombre(a); porNombre.set(k, [...(porNombre.get(k) || []), c]); }
    const encontrados = new Set();
    let rellenas = 0;
    for (const f of hoja.slice(1)) {
      const mp = /(\d+)/.exec(f[0] || ""), nombreFila = f[inom] !== undefined ? claveNombre(f[inom]) : "";
      let cod = mp ? codigoDeId.get(mp[1]) : undefined;
      if (cod && claveNombre(tabla.get(cod)) !== nombreFila && porNombre.has(nombreFila)) cod = undefined; // el número es de otro alumno de la tabla
      if (!cod && mp && notas.has("P" + mp[1])) cod = "P" + mp[1];
      if (!cod && (porNombre.get(nombreFila) || []).length === 1) cod = porNombre.get(nombreFila)[0];
      if (!cod) continue;
      encontrados.add(cod);
      if (!notas.has(cod)) continue;
      const [nota, com] = notas.get(cod), maxima = imax >= 0 ? numero(f[imax]) : null, x = leerNota(nota, maxima);
      if (x === null && nota) noValidas.push(`${tabla.get(cod)} (${nota})`);
      if (x !== null && inota < f.length) {
        f[inota] = formato(x, coma); rellenas++;
        if (maxima !== null && x > maxima) porEncima.push(`${tabla.get(cod)} (${nota} > ${f[imax]})`);
      }
      if (icom >= 0 && com && icom < f.length) f[icom] = com.replace(/\n/g, "<br>");
    }
    noEncontrados = [...tabla].filter(([c]) => notas.has(c) && !encontrados.has(c)).map(([, a]) => a);
    const nombre = nombreHoja.replace(/\.csv$/i, "") + L`_RELLENA.csv`;
    // Con BOM, como la descarga Moodle: así Excel muestra bien las tildes
    descargar(nombre, "\uFEFF" + hoja.map((f) => f.map(csvCelda).join(",")).join("\r\n") + "\r\n", "text/csv;charset=utf-8");
    salida.push(L`<span class="ok">Hoja de Moodle rellena (${rellenas} notas): se ha descargado <b>${esc(nombre)}</b></span>`);
    if (icom < 0) salida.push(L`(La hoja no tiene columna de comentarios: activa «Comentarios de retroalimentación» en la tarea si los quieres.)`);
    if (noEncontrados.length) salida.push(L`[!] No encontrados en la hoja de Moodle: ${noEncontrados.map(esc).join(", ")}`);
    if (porEncima.length) salida.push(L`<span class="error">[!] Notas mayores que la calificación máxima de la tarea (¿la IA ha puntuado sobre otra escala?): ${porEncima.map(esc).join("; ")}</span>`);
  }
  if (noValidas.length) salida.push(L`<span class="error">[!] Notas que no son un número sobre la calificación máxima (letras, 85%, 17/20...). NO se han puesto en la hoja: ${noValidas.map(esc).join("; ")}</span>`);
  if (!hoja || sinNota.length || noEncontrados.length) {
    const filas = [L`alumno;codigo;nota;comentario`.split(";"), ...[...tabla].sort((a, b) => cmp(clave(a[1]), clave(b[1])))
      .map(([c, a]) => [a, c, ...(notas.get(c) || ["", L`SIN NOTA DE LA IA: corrígelo a mano`])])];
    const nombre = L`notas_con_nombres_${tareaTabla || L`envios_anonimos`}.csv`;
    descargar(nombre, "\uFEFF" + filas.map((f) => f.map(csvCelda).join(";")).join("\r\n") + "\r\n", "text/csv;charset=utf-8");
    salida.push(L`Listado con nombres: se ha descargado <b>${esc(nombre)}</b>`);
  }
  if (desconocidos.length) salida.push(L`[!] Códigos de la IA que no están en la tabla: ${desconocidos.join(", ")}`);
  if (sinNota.length) salida.push(L`[!] ${sinNota.length} alumno(s) sin nota de la IA: corrígelos a mano.`);
  salida.push(L`<span class='aviso-txt'>Revisa las notas antes de subirlas: la calificación la decides tú.</span>`);

  if (tareaTabla) {
    if (desconocidos.length) salida.push(L`<span class='error'>[!] NO se ha borrado la tabla porque la IA devolvió códigos que no están en ella. Comprueba que es la tarea correcta.</span>`);
    else if (noValidas.length || porEncima.length) salida.push(L`<span class='error'>[!] NO se ha borrado la tabla porque hay notas por corregir. Pide a la IA las notas solo con números, sobre la calificación máxima de la tarea, y repite este paso.</span>`);
    else {
      const t = leerTablas(); delete t[tareaTabla]; guardarTablas(t);
      salida.push(L`<span class="ok">Tabla de correspondencia <b>${esc(tareaTabla)}</b> BORRADA. Desde ahora, las entregas y notas que recibió la IA son ANÓNIMAS: ya no se pueden relacionar con ningún alumno, ni siquiera por ti.</span>`);
    }
  }
  salida.push(L`Cuando subas las notas, borra de tu carpeta de descargas el archivo _RELLENA.csv, el listado con nombres (si lo hay) y el ZIP de Moodle.`);
  log.innerHTML = salida.map((s) => `<p>${s}</p>`).join("");
  pintarTablas();
}

// ------------------------------------------------------------ arranque
document.addEventListener("DOMContentLoaded", () => {
  $("#version").textContent = VERSION;
  document.querySelectorAll("[data-idioma]").forEach((b) => b.onclick = () => {
    if (b.dataset.idioma === idioma || (resultado && !window.confirm(L`Si cambias de idioma, la página se recarga y se pierde el texto que tienes en pantalla (la tabla no se borra). ¿Cambiar?`))) return;
    cambiarIdioma(b.dataset.idioma);
  });
  const borradas = purgarTablasAntiguas();
  if (borradas.length) $("#purga").textContent = L`Se han borrado ${borradas.length} tabla(s) con más de ${DIAS} días.`;
  pintarTablas();
  zonaArchivos($("#zona1"), $("#archivo1"), (fs) => { const z = fs.find((f) => /\.zip$/i.test(f.name)); if (z) anonimizar(z); else $("#log1").innerHTML = L`<p class='error'>Suelta el ZIP descargado de Moodle.</p>`; });
  zonaArchivos($("#zona2"), $("#archivo2"), prepararNotas);
  $("#ocr").onchange = () => { opciones.ocr = $("#ocr").checked; };
  $("#cargarCopia").onclick = () => $("#archivoCopia").click();
  $("#archivoCopia").onchange = async () => {
    const f = $("#archivoCopia").files[0]; $("#archivoCopia").value = "";
    try {
      const d = JSON.parse(await f.text());
      if (!d.tarea || !Array.isArray(d.filas) || !d.filas.every((f) => Array.isArray(f) && typeof f[0] === "string" && typeof f[1] === "string")) throw new Error();
      const t = leerTablas(); t[d.tarea] = { creada: d.creada || Date.now(), filas: d.filas }; guardarTablas(t); pintarTablas();
    } catch { alert(L`Ese archivo no es una copia de tabla del anonimizador.`); }
  };
  $("#descTodas").onclick = () => descargar(L`00_todas_las_entregas.md`, $("#vista").value, "text/markdown;charset=utf-8");
  $("#copiar").onclick = async () => { await navigator.clipboard.writeText($("#vista").value); $("#copiar").textContent = L`Copiado ✓`; setTimeout(() => $("#copiar").textContent = L`Copiar todo`, 2000); };
  $("#descZip").onclick = async () => {
    const z = new window.JSZip();
    z.file(L`00_todas_las_entregas.md`, $("#vista").value);
    for (const [c, md] of Object.entries(resultado.entregas)) z.file(`${c}.md`, md);
    descargar(L`${resultado.tarea}_anonimizado.zip`, await z.generateAsync({ type: "blob" }));
  };
});
