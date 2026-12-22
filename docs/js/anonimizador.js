// Anonimizador para Moodle (versión web) — reglas de anonimización.
// Es una traducción directa de src/anonimizar_aules.py: si cambias una regla
// allí, cámbiala también aquí.

import { COMUNES } from "./palabras_comunes.js";

export const PARTICULAS = new Set(["de", "del", "la", "las", "los", "el", "y", "i", "da", "das",
  "do", "dos", "van", "von", "der", "di", "le", "san", "santa"]);

// Con estas empieza un apellido compuesto (van der Berg -> vanderberg, al-Rashid -> alrashid)
const PREFIJOS = new Set([...PARTICULAS, "dela", "al", "bin", "ben", "abu", "ter", "den", "du", "des", "della", "st",
  "o", "ó", "mac", "mc", "ni", "ní"]);
const SUFIJOS = new Set(["jr", "sr", "ii", "iii", "iv"]);       // John Smith Jr.
// Palabras que, sueltas, casi nunca son el nombre aunque un alumno se llame así ("The" y Thế Anh).
// Con el resto del nombre al lado sí se sustituyen.
const NO_SOLAS = new Set([...PARTICULAS, ...SUFIJOS,
  "the", "and", "for", "this", "that", "these", "with", "from", "you", "she", "her", "his", "our", "its",
  "not", "but", "was", "are", "has", "one", "two", "all", "any", "how", "who", "why", "out", "now", "new",
  "can", "an", "al", "so", "no", "go", "to", "in", "on", "at", "as", "is", "it", "he", "we", "me",
  "my", "us", "or", "of", "by", "if", "be", "am", "oh", "hi", "ok", "un", "mi", "tu", "su", "se", "lo",
  "yo", "ya", "es", "en", "si", "ha", "que", "por", "una", "con", "sin", "els", "les", "amb", "per"]);
// Letras que Unicode no separa en letra + signo
const SIN_SIGNO = Object.fromEntries([..."łŁøØđĐðÐıħĦ"].map((c, i) => [c, "lLoOdDdDihH"[i]]));
// Otra forma habitual de escribirlas: Müller -> Mueller, Søren -> Soeren, Weiß -> Weiss
const EN_DOS_LETRAS = { "ü": "ue", "ö": "oe", "ä": "ae", "ß": "ss", "ø": "oe", "å": "aa", "æ": "ae", "þ": "th",
  "Ü": "Ue", "Ö": "Oe", "Ä": "Ae", "Ø": "Oe", "Å": "Aa", "Æ": "Ae", "Þ": "Th" };
const APOSTROFOS = "'’‘ʻʼ`´";

export const FN_INI = "\u2063FN\u2063", FN_FIN = "\u2063/FN\u2063";   // nombres de archivo
export const OCR_INI = "\u2063OCR\u2063", OCR_FIN = "\u2063/OCR\u2063"; // texto leído con OCR

export const sinTildes = (s) => s.normalize("NFD").replace(/\p{Mn}/gu, "").replace(/[łŁøØđĐðÐıħĦ]/g, (c) => SIN_SIGNO[c]);
export const clave = (n) => sinTildes(n).toLowerCase().replace(/,/g, " ").split(/\s+/).filter(Boolean).join(" ");

// Letras con y sin "signos" (\w de Python = letras, números y _)
const W = "\\p{L}\\p{N}_";
const LETRA = /^\p{L}$/u;

/** Para cada letra base, todas sus formas con tilde, diéresis, cedilla...
 * (latín, griego y cirílico): así "Ștefan", "Țurcanu" o "Gonçal" se
 * reconocen aunque en el texto se escriban con o sin el signo. */
function variantes() {
  const v = new Map();
  const rangos = [[0xC0, 0x250], [0x370, 0x500], [0x1E00, 0x1F00]];
  for (const [a, b] of rangos) for (let cp = a; cp < b; cp++) {
    const ch = String.fromCodePoint(cp);
    if (!LETRA.test(ch) || ch !== ch.toLowerCase() || [...ch.toUpperCase()].length !== 1) continue;
    const base = sinTildes(ch);
    if ([...base].length === 1 && base !== ch) {
      if (!v.has(base)) v.set(base, new Set());
      v.get(base).add(ch);
    }
  }
  v.get("i").add("İ"); // turco: en minúscula son dos caracteres, y el bucle no la recoge
  return new Map([...v].map(([b, s]) => [b, b + [...s].sort(cmp).join("")]));
}
/** Orden por puntos de código, como sorted() de Python */
export const cmp = (a, b) => {
  const x = [...a], y = [...b];
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    const d = x[i].codePointAt(0) - y[i].codePointAt(0);
    if (d) return d;
  }
  return x.length - y.length;
};
const VARIANTES = variantes();
// "l·l" valenciana: Col·lado se escribe también Col.lado, Col-lado o Collado
const PUNTO_VOLADO = "[·.•-]?";
// O'Brien se escribe también O’Brien u OBrien
const APOSTROFO = `[${APOSTROFOS}]?`;
const esc = (s) => s.replace(/[-\\^$*+?.()|[\]{}/]/g, "\\$&");
const NO_LETRA_ANTES = "(?<!\\p{L})", NO_LETRA_DESPUES = "(?!\\p{L})";
const len = (s) => [...s].length;

function clase(ch, soloMayus = false) {
  const base = sinTildes(ch).toLowerCase();
  const chars = new Set();
  for (const c of VARIANTES.get(base) || base) {
    const u = c.toUpperCase();
    if (len(u) === 1) chars.add(u);
    if (!soloMayus) chars.add(c);
  }
  if (!chars.size) chars.add(ch);
  return "[" + [...chars].sort(cmp).map(esc).join("") + "]";
}

function claseMinuscula(ch) {
  const base = sinTildes(ch).toLowerCase();
  return "[" + [...(VARIANTES.get(base) || base)].filter((c) => c === c.toLowerCase()).sort(cmp).join("") + "]";
}

const caracter = (c, soloMayus = false) => LETRA.test(c) ? clase(c, soloMayus)
  : (c === "·" ? PUNTO_VOLADO : c === "'" ? APOSTROFO : esc(c));

function patronFlexible(palabra, primeraMayus) {
  const ch = [...palabra];
  return clase(ch[0], primeraMayus) + ch.slice(1).map((c) => caracter(c)).join("");
}

const RE_TOKEN = /\p{L}+(?:[·']\p{L}+)*/gu;
/** Forma de comparar palabras: sin tildes, en minúsculas y sin punto volado ni apóstrofo. */
const RE_NORMA = new RegExp(`[·.•${APOSTROFOS}-]`, "g");
const norma = (w) => sinTildes(w).toLowerCase().replace(RE_NORMA, "");

/** ¿Es de un alfabeto sin mayúsculas? (chino, japonés, coreano, árabe, hebreo, hindi...) */
const sinCaja = (ch) => ch.codePointAt(0) >= 0x590 && LETRA.test(ch) && ch.toLowerCase() === ch.toUpperCase();

/** Un solo tipo de apóstrofo; y si Moodle lo ha quitado (OMalley), se vuelve a poner.
 * Si delante va el grupo ("SMR 1A-Juan Pérez"), se quita. */
const normalizarNombre = (n) => n.normalize("NFC")
  .replace(/^[^-]*\d[^-]*-\s*(?=\p{L})/u, "")
  .replace(new RegExp(`(?<=\\p{L})[${APOSTROFOS}](?=\\p{L})`, "gu"), "'")
  .replace(/(?<!\p{L})([OD])(?=[A-Z][a-z])/gu, "$1'");

/** El mismo nombre como se escribe a veces: Mueller por Müller, Minjun por Min-jun. */
const otrasFormas = (n) => [[...n].map((c) => EN_DOS_LETRAS[c] || c).join(""),
  [...n].map((c) => ("ßæÆþÞ".includes(c) ? EN_DOS_LETRAS[c] : c)).join(""), n.replace(/(?<=\p{L})-(?=\p{L})/gu, "")]
  .filter((f) => f !== n);

const palabrasDe = (t) => (t.match(RE_TOKEN) || []).filter((x) => !SUFIJOS.has(sinTildes(x).toLowerCase()));
/** Palabras del nombre sin partículas ni "Jr."... salvo que la partícula sea el
 * propio nombre o apellido: An Do, Kevin Le, Van Nguyen. */
function palabrasNombre(nombre) {
  const todas = palabrasDe(nombre).filter((t) => !sinCaja([...t][0]));
  if (todas.length === 1) return todas;
  return todas.filter((t, i) => !PARTICULAS.has(t.toLowerCase())
    || (esMayus([...t][0]) && (i === todas.length - 1 || (i === 0 && ["van", "do", "le", "di"].includes(t.toLowerCase())))));
}

/** Apellido compuesto, todo junto: Lars van der Berg -> vanderBerg */
function apellidoJunto(nombre) {
  const w = palabrasDe(nombre.split(",")[0]);
  const i = w.slice(0, -1).findIndex((t, j) => PREFIJOS.has(t.toLowerCase()) && (j > 0 || nombre.includes(",")));
  return i < 0 ? null : w.slice(i).join("");
}

/** Nombres en alfabetos sin mayúsculas: se buscan tal cual, también pegados a otras
 * letras, porque el chino o el japonés no separan las palabras. */
function literales(nombre) {
  const ps = nombre.split(/[\s,]+/).filter(Boolean).map((p) => [...p]);
  if (!ps.some((p) => sinCaja(p[0]))) return [];
  const formas = len(nombre) > 1 ? [ps.map((p) => esc(p.join(""))).join("[ \\t,]*")] : [];
  for (const p of ps) {
    const asiatico = p.every((c) => c >= "\u2e80" && c.codePointAt(0) <= 0xd7af);
    if (sinCaja(p[0]) && p.length >= (asiatico ? 2 : 3)) {
      formas.push(asiatico ? esc(p[0]) + "[ \\t]*" + esc(p.slice(1).join("")) : esc(p.join("")));
      if (asiatico && p.length === 3) formas.push(esc(p.slice(1).join(""))); // 李小龙 -> 小龙 (sin el apellido)
    }
  }
  return formas;
}
const esMinus = (c) => c !== c.toUpperCase() && c === c.toLowerCase();
const esMayus = (c) => c !== c.toLowerCase() && c === c.toUpperCase();
/** 'TrabajoJuanPerez' -> ['Trabajo', 'Juan', 'Perez'] */
function trozosCamel(w) {
  const ch = [...w], partes = [];
  let ini = 0;
  for (let i = 1; i < ch.length; i++)
    if (esMinus(ch[i - 1]) && esMayus(ch[i])) { partes.push(ch.slice(ini, i).join("")); ini = i; }
  partes.push(ch.slice(ini).join(""));
  return partes;
}

function partes(nombre) {
  if (nombre.includes(",")) {
    const [ap, nom] = nombre.split(/,(.*)/s);
    return [palabrasNombre(nom), palabrasNombre(ap)];
  }
  const t = palabrasNombre(nombre);
  if (t.length >= 3) return [t.slice(0, -2), t.slice(-2)];
  if (t.length === 2) return [t.slice(0, 1), t.slice(1)];
  return [t, []];
}

/** Órdenes posibles del nombre: el normal y, por si Moodle lo da como
 * "Apellido1 Apellido2 Nombre", el inverso. */
function ordenes(nombre, nombres, apellidos) {
  const o = [[nombres, apellidos]];
  const t = palabrasNombre(nombre), coma = nombre.includes(",");
  if (!coma && (t.length === 2 || t.length === 3)) o.push([t.slice(-1), t.slice(0, -1)]);
  if (!coma && t.length >= 3) o.push([t.slice(0, 1), t.slice(-1)]); // John Quincy Public -> jpublic
  if (!coma && t.length >= 4) o.push([t.slice(-1), t.slice(0, 1)]); // Nguyễn Thị Minh Khai -> knguyen
  const junto = apellidoJunto(nombre);
  if (junto && nombres.length) o.push([nombres.slice(0, 1), [junto]]);
  return o;
}

function pegadosDe(nombres, apellidos) {
  if (!nombres.length || !apellidos.length) return [];
  const n = sinTildes(nombres[0]).toLowerCase();
  const s1 = sinTildes(apellidos[0]).toLowerCase();
  const s2 = apellidos.length > 1 ? sinTildes(apellidos[1]).toLowerCase() : null;
  const sep = "[._-]?";
  const cola = s2 ? `(?:${sep}${patronFlexible(s2, false)})?` : "";
  const nf = patronFlexible(n, false), sf = patronFlexible(s1, false);
  const pats = [];                          // [patrón, ¿poco habitual?, ¿con inicial?]
  if (len(n + s1) >= 5) {
    pats.push([nf + sep + sf + cola, false, false]);
    pats.push([sf + sep + nf, true, false]); // perezjuan
  } else pats.push([nf + "[._-]" + sf, true, false]); // an.do
  if (len(s1) >= 4) {
    pats.push([clase([...n][0]) + sep + sf + cola, false, true]);
    if (nombres.length >= 2) // María José García -> mjgarcia
      pats.push([clase([...n][0]) + sep + clase([...sinTildes(nombres[1])][0]) + sep + sf + cola, false, true]);
  } else { // kle, mkim: muy cortos; solo si se ve que es un usuario
    const c = clase([...n][0]), u = c + sf;
    pats.push([`(?:(?<=[\\\\/@])${u}|${u}(?=\\d)` + (len(s1) === 3 ? `|${c}[._]${sf})` : ")"), true, true]);
  }
  // smithj, emilyj. Con estas iniciales hace falta el punto: si no, puede ser un
  // plural u otro nombre (marks, martina, mario, perez)
  for (const [largo, pat, ini] of [[s1, sf, [...n][0]], [n, nf, [...s1][0]]])
    if (len(largo) >= 4) pats.push([pat + ("aeosz".includes(ini) ? "[._-]" : sep) + clase(ini), true, true]);
  return pats;
}

function distancia(a, b, maximo) {
  if (Math.abs(a.length - b.length) > maximo) return maximo + 1;
  let prev = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const cur = [i];
    for (let j = 1; j <= b.length; j++)
      cur.push(Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] !== b[j - 1] ? 1 : 0)));
    if (Math.min(...cur) > maximo) return maximo + 1;
    prev = cur;
  }
  return prev[b.length];
}

export class Anonimizador {
  /** alumnos: { codigo: nombreCompleto } */
  constructor(alumnos, borrarNia = false) {
    alumnos = Object.fromEntries(Object.entries(alumnos).map(([c, n]) => [c, normalizarNombre(n)]));
    this.reglas = [
      [new RegExp(`[${W}.+-]+@[${W}-]+(?:\\.[${W}-]+)+`, "gu"), "[EMAIL]"],
      [new RegExp(`(?<![${W}])[XYZxyz][\\s-]?\\d{7}(?:[\\s-]?[A-Z]|-?[a-z])(?![${W}])`, "gu"), "[DNI]"],
      [new RegExp(`(?<![${W}])\\d{8}(?:[\\s-]?[A-Z]|-?[a-z])(?![${W}])`, "gu"), "[DNI]"], // pero no "10000000 a year"
      [new RegExp(`(?<![${W}.])\\d{2}\\.\\d{3}\\.\\d{3}[\\s-]?[A-Za-z](?![${W}])`, "gu"), "[DNI]"], // 12.345.678-Z
      [new RegExp(`(?<![${W}-])\\d{3}-\\d{2}-\\d{4}(?![${W}-])`, "gu"), "[DNI]"], // EE. UU.: 078-05-1120
      [/(?<![\d+])(?:\+34[\s-]?)?[6789]\d{2}(?:[\s-]?\d{3}[\s-]?\d{3}|(?:[\s-]?\d{2}){3})(?!\d)/gu, "[TELEFONO]"],
      [/(?<![\d+])(?:\+34[\s-]?)?[6789]\d[\s-]\d{3}(?:[\s-]?\d{2}){2}(?!\d)/gu, "[TELEFONO]"], // 96 123 45 67
      // EE. UU.: (555) 123-4567, 555.123.4567. Con solo espacios no: "256 512 1024" es una lista
      [new RegExp(`(?<![${W}.+-])(?:1[ .-])?(?:\\(\\d{3}\\)[ .-]?\\d{3}[ .-]|\\d{3}[ .-]\\d{3}[.-])\\d{4}(?![${W}-])`, "gu"), "[TELEFONO]"],
      [new RegExp(`(?<![${W}.+])\\+\\d(?:[ ().-]{0,2}\\d){7,14}(?!\\d)`, "gu"), "[TELEFONO]"], // +44 20 7946 0958
      // 07700 900123, 020 7946 0958, 0412 345 678, 06 12 34 56 78 (y no binario: 0101 010 1010)
      [new RegExp(`(?<![${W}.])(?=[01 .-]{0,12}[2-9])0(?:\\d{4}[ -]\\d{6}|\\d{2}[ -]\\d{4}[ -]\\d{4}|\\d{3}[ -]\\d{3}[ -]\\d{3,4}|\\d(?:[ .-]\\d{2}){4})(?![${W}-])`, "gu"), "[TELEFONO]"],
    ];
    if (borrarNia) this.reglas.push([/(?<!\d)\d{8}(?!\d)/gu, "[NIA]"]);

    this.reglas = this.reglas.map(([rx, r]) => [rx, r, null]); // [regex, reemplazo, palabras que no se tocan]

    const pegados = new Map();
    const duenos = new Map();
    const propias = new Map();   // codigo -> palabras de su nombre (2 letras o más)
    const pares = new Map();     // nombre+apellido juntos, para nombres de archivo (AnDoEssay)
    const duenosN = new Map();   // palabra normalizada -> códigos
    const anadir = (m, k, v) => { if (!m.has(k)) m.set(k, new Set()); m.get(k).add(v); };
    const rep = (cods) => (cods.size === 1 ? `[${[...cods][0]}]` : "[ALUMNO]");
    const formas = new Map();    // 王伟, अनीता शर्मा...
    for (const [codigo, nombre] of Object.entries(alumnos)) for (const f of literales(nombre)) anadir(formas, f, codigo);
    for (const [f, cods] of [...formas].sort((a, b) => (len(b[0]) - len(a[0])) || cmp(a[0], b[0])))
      this.reglas.push([new RegExp(f, "gu"), rep(cods), null]);

    const todos = Object.entries(alumnos).flatMap(([c, n]) => [n, ...otrasFormas(n)].map((f) => [c, f]));
    for (const [codigo, nombre] of todos) {
      const [nombres, apellidos] = partes(nombre);
      const suyas = [...nombres, ...apellidos], junto = apellidoJunto(nombre);
      suyas.push(...suyas.filter((t) => t.includes("'")).flatMap((t) => t.split("'").filter((x) => len(x) >= 4))); // D'Angelo -> Angelo
      if (junto) suyas.push(junto);
      for (const t of suyas) {
        const k = sinTildes(t).toLowerCase();
        if (len(t) >= 2 && !PARTICULAS.has(k)) anadir(duenos, k, codigo);
        if (len(t) >= 2) {
          if (!propias.has(codigo)) propias.set(codigo, []);
          if (!propias.get(codigo).includes(k)) propias.get(codigo).push(k);
          anadir(duenosN, norma(t), codigo);
        }
      }
      ordenes(nombre, nombres, apellidos).forEach(([noms, aps], i) => {
        for (const [pat, raro, conInicial] of pegadosDe(noms, aps)) {
          // Los menos habituales van detrás: jgarcia es antes Javier García que Juan Pérez García
          const nivel = i || raro ? 1 : 0;
          const antes = pegados.get(pat);
          if (!antes || antes[0] > nivel) pegados.set(pat, [nivel, codigo, raro, conInicial]);
          else if (antes[0] === nivel && antes[1] !== codigo) pegados.set(pat, [nivel, "ALUMNO", raro, conInicial]); // jperez: ¿Juan o Jorge Pérez?
        }
        if (noms.length && aps.length) for (const par of [noms[0] + aps[0], aps[0] + noms[0]]) anadir(pares, norma(par), codigo);
      });
      if (junto && len(junto) >= 6) { // alrashid, vanderberg: tampoco en minúsculas es otra palabra
        const pat = patronFlexible(sinTildes(junto).toLowerCase(), false);
        if (!pegados.has(pat)) pegados.set(pat, [1, codigo, true, false]);
      }
    }
    // Un usuario con inicial no puede ser una palabra corriente ("along" y Amy Long)
    // ni el nombre de otro alumno ("martina" y Martin A.)
    const noUsuario = new Set([...COMUNES, ...duenos.keys()]);
    const listaPegados = [...pegados].sort((a, b) => (a[1][0] - b[1][0]) || (b[0].length - a[0].length));
    for (const [pat, [, codigo, , conInicial]] of listaPegados)
      this.reglas.push([new RegExp(NO_LETRA_ANTES + pat + NO_LETRA_DESPUES, "gu"), `[${codigo}]`, conInicial ? noUsuario : null]);
    // En el texto OCR los separadores se pierden ("C:\Users\jperez" -> "lUsersjperez"):
    // allí los usuarios se buscan también pegados a otras letras.
    this.pegadosOcr = listaPegados.filter(([, [, , raro]]) => !raro)
      .map(([pat, [, codigo, , conInicial]]) => [new RegExp(pat, "gu"), `[${codigo}]`, conInicial ? noUsuario : null]);

    // Nombre y apellidos seguidos, escritos como sea (también en minúsculas)
    const parts = [...PARTICULAS].sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((x) => patronFlexible(x, false)).join("|");
    const sep = `(?:[ \\t,\\-]+(?:${parts}|[A-Za-z]\\.)${NO_LETRA_DESPUES})*[ \\t,\\-]+`;
    this.duenosN = duenosN;
    this.secuencias = [...propias].map(([codigo, ks]) => {
      const alt = [...ks].sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((k) => patronFlexible(k, false)).join("|");
      return [new RegExp(`${NO_LETRA_ANTES}(?:${alt})(?:${sep}(?:${alt}))+${NO_LETRA_DESPUES}`, "gu"), codigo];
    });

    this.pares = new Map([...pares].map(([k, c]) => [k, rep(c)]));
    this.reglasPalabras = [];
    for (const [tok, cods] of [...duenos].sort((a, b) => b[0].length - a[0].length)) {
      let normal = patronFlexible(tok, true);
      let mayus = [...tok].map((c) => caracter(c, true)).join("");
      if (len(tok) === 2) mayus = normal = clase([...tok][0], true) + claseMinuscula([...tok][1]); // Li, Ng; pero no LI ni li
      this.reglasPalabras.push([new RegExp(`${NO_LETRA_ANTES}(?:${mayus}|${normal})${NO_LETRA_DESPUES}`, "gu"), rep(cods), NO_SOLAS]);
    }

    // Para nombres de archivo: cualquier palabra del nombre, sin importar mayúsculas
    this.tokensCi = new Map();
    for (const [t, c] of duenos) {
      if (len(t) < 3 || NO_SOLAS.has(t)) continue;
      this.tokensCi.set(t, rep(c));
      const sinPunto = norma(t);
      if (!this.tokensCi.has(sinPunto)) this.tokensCi.set(sinPunto, rep(c));
    }
    // ...y, si tienen 4 letras o más, también dentro de otra palabra (practicajuanperez.pdf)
    this.largos = [...this.tokensCi.keys()].filter((t) => len(t) >= 4).sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((t) => [...t]);
    this.aprox = new Map([...duenos].filter(([t]) => t.length >= 4).map(([t, c]) => [t, rep(c)]));

    const part = "(?:[ \\t,]+(?:de|del|la|las|los|y|i|DE|DEL|LA|LAS|LOS|[A-Z]\\.?))*[ \\t,]+"; // y "[A101] Q. [A101]"
    this.colapsar = new RegExp(`\\[(A\\d+|ALUMNO)\\](?:${part}\\[\\1\\])+`, "g");
    this.mixto1 = new RegExp(`\\[ALUMNO\\]${part}\\[(A\\d+)\\]`, "g");
    this.mixto2 = new RegExp(`\\[(A\\d+)\\]${part}\\[ALUMNO\\]`, "g");
  }

  nombreArchivo(nombre) {
    return this.anonimizar(FN_INI + nombre + FN_FIN).texto;
  }

  /** "juan pérez": el código si solo hay un alumno con todas esas palabras; [ALUMNO] si hay varios. */
  secuencia(txt, codigo) {
    let cods = null; // alumnos que tienen TODAS esas palabras
    const ws = txt.split(/[ \t,-]+/);
    // "do an" no es An Do: con palabras tan corrientes, solo si van en mayúscula
    if (ws.every((w) => NO_SOLAS.has(w.toLowerCase())) && ws.some((w) => w && esMinus([...w][0]))) return null;
    for (const w of ws) {
      const k = norma(w), d = this.duenosN.get(k);
      if (k && !PARTICULAS.has(k) && d) cods = cods === null ? d : new Set([...cods].filter((c) => d.has(c)));
    }
    return !cods || cods.size <= 1 ? `[${codigo}]` : "[ALUMNO]";
  }

  /** Como replace, pero deja como están las palabras de «no». */
  sustituir(texto, [rx, rep, no], cuenta) {
    return texto.replace(rx, (m) => {
      const w = m.toLowerCase();
      if (no && no.has(no === NO_SOLAS ? w : sinTildes(w))) return m;
      cuenta.n++;
      return rep;
    });
  }

  /** Palabra de un nombre de archivo. IanMcDonaldEssay: primero se prueban los trozos juntos (McDonald) y luego sueltos */
  trozosFn(w, cuenta) {
    const r = this.tokensCi.get(norma(w));
    if (r) { cuenta.n++; return r; }
    const ts = w.split(new RegExp(`([${APOSTROFOS}])`)).flatMap(trozosCamel);
    let salida = "", i = 0;
    while (i < ts.length) {
      let j = ts.length;
      const buscar = () => { const k = norma(ts.slice(i, j).join("")); return this.pares.get(k) || this.tokensCi.get(k); };
      while (j > i + 1 && !buscar()) j--;
      if (j > i + 1) { salida += buscar(); cuenta.n++; i = j; }
      else { salida += this.palabraFn(ts[i], cuenta); i++; }
    }
    return salida;
  }

  palabraFn(w, cuenta) {
    const k = sinTildes(w).toLowerCase();
    const r = this.tokensCi.get(k) || this.tokensCi.get(norma(w));
    if (r) { cuenta.n++; return r; }
    const kc = [...k], wc = [...w];
    if (kc.length !== wc.length || COMUNES.has(k)) return w;
    let salida = "", i = 0;
    while (i < kc.length) {
      const tok = this.largos.find((t) => t.every((c, j) => kc[i + j] === c));
      if (tok) { salida += this.tokensCi.get(tok.join("")); cuenta.n++; i += tok.length; }
      else { salida += wc[i]; i++; }
    }
    return salida;
  }

  /** Devuelve { texto, total } */
  anonimizar(texto) {
    // (la minúscula de "İ" en otros programas son dos caracteres: i + punto)
    texto = texto.normalize("NFC").replace(/i\u0307/g, "i");
    let total = 0;
    const cuenta = { n: 0 };
    for (const regla of this.reglas) texto = this.sustituir(texto, regla, cuenta);
    for (const [rx, codigo] of this.secuencias)
      texto = texto.replace(rx, (m) => { const r = this.secuencia(m, codigo); if (r) total++; return r || m; });
    for (const regla of this.reglasPalabras) texto = this.sustituir(texto, regla, cuenta);
    // Texto OCR: nombres mal leídos (una o dos letras distintas)
    texto = texto.replace(new RegExp(`${OCR_INI}([\\s\\S]*?)${OCR_FIN}`, "g"), (_, bloque) =>
      this.pegadosOcr.reduce((b, regla) => this.sustituir(b, regla, cuenta), bloque).replace(/\p{L}{4,}/gu, (w) => {
        if (w[0] !== w[0].toUpperCase() || w[0] === w[0].toLowerCase()) return w;
        const k = sinTildes(w).toLowerCase();
        if (COMUNES.has(k)) return w; // "More" no es "Moore" mal leído
        const k2 = k.replace(/fi/g, "n").replace(/rn/g, "m").replace(/cl/g, "d").replace(/1/g, "i");
        for (const [tok, rep] of this.aprox) {
          const tope = tok.length <= 6 ? 1 : 2;
          if (Math.min(distancia(k, tok, tope), distancia(k2, tok, tope)) <= tope) { total++; return rep; }
        }
        return w;
      }));
    // Nombres de archivo: cualquier palabra del nombre, sin importar mayúsculas
    texto = texto.replace(new RegExp(`${FN_INI}([\\s\\S]*?)${FN_FIN}`, "g"), (_, bloque) =>
      bloque.replace(/\p{L}(?:\p{L}|[·'’‘ʻʼ`´](?=\p{L}))*/gu, (w) => len(w) < 3 ? w : this.trozosFn(w, cuenta)));
    total += cuenta.n;
    texto = texto.split(OCR_INI).join("").split(OCR_FIN).join("");
    for (let i = 0; i < 3; i++) {
      texto = texto.replace(this.colapsar, "[$1]").replace(this.mixto1, "[$1]").replace(this.mixto2, "[$1]");
    }
    return { texto, total };
  }
}

/** Códigos aleatorios A100–A999, sin repetir, con el generador seguro del navegador. */
export function codigosAleatorios(n) {
  if (n > 900) throw new Error("Demasiados alumnos en una sola tarea (máximo 900).");
  const libres = Array.from({ length: 900 }, (_, i) => i + 100);
  const r = new Uint32Array(n);
  crypto.getRandomValues(r);
  const out = [];
  for (let i = 0; i < n; i++) {
    const j = i + (r[i] % (libres.length - i));
    [libres[i], libres[j]] = [libres[j], libres[i]];
    out.push("A" + libres[i]);
  }
  return out;
}
