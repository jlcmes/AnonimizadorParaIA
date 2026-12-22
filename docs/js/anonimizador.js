// Anonimizador para Moodle (versión web) — reglas de anonimización.
// Es una traducción directa de src/anonimizar_aules.py: si cambias una regla
// allí, cámbiala también aquí.

export const PARTICULAS = new Set(["de", "del", "la", "las", "los", "el", "y", "i", "da", "das",
  "do", "dos", "van", "von", "der", "di", "le", "san", "santa"]);

export const FN_INI = "\u2063FN\u2063", FN_FIN = "\u2063/FN\u2063";   // nombres de archivo
export const OCR_INI = "\u2063OCR\u2063", OCR_FIN = "\u2063/OCR\u2063"; // texto leído con OCR

export const sinTildes = (s) => s.normalize("NFD").replace(/\p{Mn}/gu, "");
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

const caracter = (c, soloMayus = false) => LETRA.test(c) ? clase(c, soloMayus) : (c === "·" ? PUNTO_VOLADO : esc(c));

function patronFlexible(palabra, primeraMayus) {
  const ch = [...palabra];
  return clase(ch[0], primeraMayus) + ch.slice(1).map((c) => caracter(c)).join("");
}

const RE_TOKEN = /\p{L}+(?:·\p{L}+)*/gu;
export const tokens = (t) => (t.match(RE_TOKEN) || []).filter((x) => !PARTICULAS.has(x.toLowerCase()));
/** Forma de comparar palabras: sin tildes, en minúsculas y sin el punto volado. */
const norma = (w) => sinTildes(w).toLowerCase().replace(/[·.•-]/g, "");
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
    return [tokens(nom), tokens(ap)];
  }
  const t = tokens(nombre);
  if (t.length >= 3) return [t.slice(0, -2), t.slice(-2)];
  if (t.length === 2) return [t.slice(0, 1), t.slice(1)];
  return [t, []];
}

/** Órdenes posibles del nombre: el normal y, por si Moodle lo da como
 * "Apellido1 Apellido2 Nombre", el inverso. */
function ordenes(nombre, nombres, apellidos) {
  const o = [[nombres, apellidos]];
  const t = tokens(nombre);
  if (!nombre.includes(",") && (t.length === 2 || t.length === 3)) o.push([t.slice(-1), t.slice(0, -1)]);
  return o;
}

function pegadosDe(nombres, apellidos) {
  if (!nombres.length || !apellidos.length) return [];
  const n = sinTildes(nombres[0]).toLowerCase();
  const s1 = sinTildes(apellidos[0]).toLowerCase();
  const s2 = apellidos.length > 1 ? sinTildes(apellidos[1]).toLowerCase() : null;
  const sep = "[._-]?";
  const cola = s2 ? `(?:${sep}${patronFlexible(s2, false)})?` : "";
  const pats = [];
  if (len(n + s1) >= 5) pats.push(patronFlexible(n, false) + sep + patronFlexible(s1, false) + cola);
  if (len(s1) >= 4) {
    pats.push(clase([...n][0]) + sep + patronFlexible(s1, false) + cola);
    if (nombres.length >= 2) // María José García -> mjgarcia
      pats.push(clase([...n][0]) + sep + clase([...sinTildes(nombres[1])][0]) + sep + patronFlexible(s1, false) + cola);
  }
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
    alumnos = Object.fromEntries(Object.entries(alumnos).map(([c, n]) => [c, n.normalize("NFC")]));
    this.reglas = [
      [new RegExp(`[${W}.+-]+@[${W}-]+(?:\\.[${W}-]+)+`, "gu"), "[EMAIL]"],
      [new RegExp(`(?<![${W}])[XYZxyz][\\s-]?\\d{7}[\\s-]?[A-Za-z](?![${W}])`, "gu"), "[DNI]"],
      [new RegExp(`(?<![${W}])\\d{8}[\\s-]?[A-Za-z](?![${W}])`, "gu"), "[DNI]"],
      [new RegExp(`(?<![${W}.])\\d{2}\\.\\d{3}\\.\\d{3}[\\s-]?[A-Za-z](?![${W}])`, "gu"), "[DNI]"], // 12.345.678-Z
      [/(?<![\d+])(?:\+34[\s-]?)?[6789]\d{2}(?:[\s-]?\d{3}[\s-]?\d{3}|(?:[\s-]?\d{2}){3})(?!\d)/gu, "[TELEFONO]"],
      [/(?<![\d+])(?:\+34[\s-]?)?[6789]\d[\s-]\d{3}(?:[\s-]?\d{2}){2}(?!\d)/gu, "[TELEFONO]"], // 96 123 45 67
    ];
    if (borrarNia) this.reglas.push([/(?<!\d)\d{8}(?!\d)/gu, "[NIA]"]);

    const pegados = new Map();
    const duenos = new Map();
    const propias = new Map();   // codigo -> palabras de su nombre (2 letras o más)
    const duenosN = new Map();   // palabra normalizada -> códigos
    const anadir = (m, k, v) => { if (!m.has(k)) m.set(k, new Set()); m.get(k).add(v); };
    for (const [codigo, nombre] of Object.entries(alumnos)) {
      const [nombres, apellidos] = partes(nombre);
      for (const t of [...nombres, ...apellidos]) {
        const k = sinTildes(t).toLowerCase();
        if (len(t) >= 3) anadir(duenos, k, codigo);
        if (len(t) >= 2) {
          if (!propias.has(codigo)) propias.set(codigo, []);
          if (!propias.get(codigo).includes(k)) propias.get(codigo).push(k);
          anadir(duenosN, norma(t), codigo);
        }
      }
      for (const [noms, aps] of ordenes(nombre, nombres, apellidos))
        for (const pat of pegadosDe(noms, aps)) if (!pegados.has(pat)) pegados.set(pat, codigo);
    }
    const listaPegados = [...pegados].sort((a, b) => b[0].length - a[0].length);
    for (const [pat, codigo] of listaPegados)
      this.reglas.push([new RegExp(NO_LETRA_ANTES + pat + NO_LETRA_DESPUES, "gu"), `[${codigo}]`]);
    // En el texto OCR los separadores se pierden ("C:\Users\jperez" -> "lUsersjperez"):
    // allí los usuarios se buscan también pegados a otras letras.
    this.pegadosOcr = listaPegados.map(([pat, codigo]) => [new RegExp(pat, "gu"), `[${codigo}]`]);

    // Nombre y apellidos seguidos, escritos como sea (también en minúsculas)
    const parts = [...PARTICULAS].sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((x) => patronFlexible(x, false)).join("|");
    const sep = `(?:[ \\t,\\-]+(?:${parts})${NO_LETRA_DESPUES})*[ \\t,\\-]+`;
    this.duenosN = duenosN;
    this.secuencias = [...propias].map(([codigo, ks]) => {
      const alt = [...ks].sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((k) => patronFlexible(k, false)).join("|");
      return [new RegExp(`${NO_LETRA_ANTES}(?:${alt})(?:${sep}(?:${alt}))+${NO_LETRA_DESPUES}`, "gu"), codigo];
    });

    const rep = (cods) => (cods.size === 1 ? `[${[...cods][0]}]` : "[ALUMNO]");
    this.reglasPalabras = [];
    for (const [tok, cods] of [...duenos].sort((a, b) => b[0].length - a[0].length)) {
      const normal = patronFlexible(tok, true);
      const mayus = [...tok].map((c) => caracter(c, true)).join("");
      this.reglasPalabras.push([new RegExp(`${NO_LETRA_ANTES}(?:${mayus}|${normal})${NO_LETRA_DESPUES}`, "gu"), rep(cods)]);
    }

    // Para nombres de archivo: cualquier palabra del nombre, sin importar mayúsculas
    this.tokensCi = new Map();
    for (const [t, c] of duenos) {
      this.tokensCi.set(t, rep(c));
      const sinPunto = t.replace(/·/g, "");
      if (!this.tokensCi.has(sinPunto)) this.tokensCi.set(sinPunto, rep(c));
    }
    // ...y, si tienen 4 letras o más, también dentro de otra palabra (practicajuanperez.pdf)
    this.largos = [...this.tokensCi.keys()].filter((t) => len(t) >= 4).sort((a, b) => (len(b) - len(a)) || cmp(a, b)).map((t) => [...t]);
    this.aprox = new Map([...duenos].filter(([t]) => t.length >= 4).map(([t, c]) => [t, rep(c)]));

    const part = "(?:[ \\t,]+(?:de|del|la|las|los|y|i|DE|DEL|LA|LAS|LOS|Y|I))*[ \\t,]+";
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
    for (const w of txt.split(/[ \t,-]+/)) {
      const k = norma(w), d = this.duenosN.get(k);
      if (k && !PARTICULAS.has(k) && d) cods = cods === null ? d : new Set([...cods].filter((c) => d.has(c)));
    }
    return !cods || cods.size <= 1 ? `[${codigo}]` : "[ALUMNO]";
  }

  palabraFn(w, cuenta) {
    const k = sinTildes(w).toLowerCase();
    const r = this.tokensCi.get(k) || this.tokensCi.get(k.replace(/·/g, ""));
    if (r) { cuenta.n++; return r; }
    const kc = [...k], wc = [...w];
    if (kc.length !== wc.length) return w;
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
    texto = texto.normalize("NFC");
    let total = 0;
    for (const [rx, rep] of this.reglas)
      texto = texto.replace(rx, () => { total++; return rep; });
    for (const [rx, codigo] of this.secuencias)
      texto = texto.replace(rx, (m) => { total++; return this.secuencia(m, codigo); });
    for (const [rx, rep] of this.reglasPalabras)
      texto = texto.replace(rx, () => { total++; return rep; });
    // Texto OCR: nombres mal leídos (una o dos letras distintas)
    texto = texto.replace(new RegExp(`${OCR_INI}([\\s\\S]*?)${OCR_FIN}`, "g"), (_, bloque) =>
      this.pegadosOcr.reduce((b, [rx, rep]) => b.replace(rx, () => { total++; return rep; }), bloque).replace(/\p{L}{4,}/gu, (w) => {
        if (w[0] !== w[0].toUpperCase() || w[0] === w[0].toLowerCase()) return w;
        const k = sinTildes(w).toLowerCase();
        const k2 = k.replace(/fi/g, "n").replace(/rn/g, "m").replace(/cl/g, "d").replace(/1/g, "i");
        for (const [tok, rep] of this.aprox) {
          const tope = tok.length <= 6 ? 1 : 2;
          if (Math.min(distancia(k, tok, tope), distancia(k2, tok, tope)) <= tope) { total++; return rep; }
        }
        return w;
      }));
    // Nombres de archivo: cualquier palabra del nombre, sin importar mayúsculas
    const cuenta = { n: 0 };
    texto = texto.replace(new RegExp(`${FN_INI}([\\s\\S]*?)${FN_FIN}`, "g"), (_, bloque) =>
      bloque.replace(/\p{L}(?:\p{L}|·(?=\p{L}))*/gu, (w) => len(w) < 3 ? w : trozosCamel(w).map((t) => this.palabraFn(t, cuenta)).join("")));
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
