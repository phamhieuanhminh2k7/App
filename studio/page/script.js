// The film script: one plain text. Every line picks something; nothing in it is code. Seconds are those of the voice, from the beginning of the film.
//   film title=".." voice=".." | who NAME = FIGURE ... | unit NAME = FIGURE,FIGURE.. ... | set NAME ... | scene NAME set=.. light=.. | shot N from-to | cam .. | NAME: .. ; .. | crowd/fight/press/volley/fallen/thing/duel/splash/dust/sign ..
export class Wrong extends Error {}
const num = s => { const v = parseFloat(s); return isFinite(v) && /^-?[\d.]+$/.test(s) ? v : null; }, two = s => { const m = /^(-?[\d.]+)[,x](-?[\d.]+)$/.exec(s || ""); return m ? [+m[1], +m[2]] : null; };
export const span = s => { const m = /^(-?[\d.]+)-(-?[\d.]+)$/.exec(s || ""); return m ? [+m[1], +m[2]] : null; };
const words = s => s.match(/[^\s"]+="[^"]*"|"[^"]*"|\S+/g) || [];
/** "walk to 3,4 2.1-3 fast x=1" -> {w: [words], o: {x: "1"}, at: second, span: [from, to]} */
export function item(s) { const w = [], o = {}; let at = null, sp = null; for (const x of words(s.trim())) { const m = /^([a-z_]+)=(.*)$/i.exec(x); if (m) o[m[1]] = m[2].replace(/^"|"$/g, ""); else if (/^@-?[\d.]+$/.test(x)) at = +x.slice(1); else if (span(x)) sp = span(x); else if (/^@[\d.]+-[\d.]+$/.test(x)) sp = span(x.slice(1)); else w.push(x.replace(/^"|"$/g, "")); } return { w, o, at, span: sp, raw: s.trim() }; }
const GROUPS = new Set(["crowd", "fight", "press", "volley", "fallen", "thing", "duel", "splash", "dust", "horsemen", "row", "column", "smoke", "fire", "blast", "gas"]);
export const hash = s => { let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return h >>> 0; };
export function parse(text) {
  const F = { film: {}, who: {}, units: {}, sets: {}, scenes: [], shots: [], signs: [] }; let scene = null, shot = null, set = null; const bad = (n, m) => { throw new Wrong(`line ${n}: ${m}`); };
  const read = (line, k) => { const n = k + 1; let s = line.replace(/(^|\s)#.*$/, "").trim(); if (!s) return;
    if (/^shot .*;/.test(s)) { for (const x of s.split(";")) read(x, k); return; }      // the camera or a deed behind the shot's seconds, on the same line
    if (/^cam /.test(s)) s = s.replace(/(?<!;)\s+(drift|push|pull|rise|slide|orbit|shake)(?=\s|$)/g, " ; $1");
    { const m = /^(\w+\s*:\s*.*?);?\s*(duel \w+ \w+ \w+ @[\d.]+)(.*)$/.exec(s); if (m && scene) { read(m[2], k); s = (m[1] + m[3]).replace(/;\s*;/g, ";").trim(); if (/:\s*$/.test(s)) return; } } const i = item(s), [a, b] = i.w; i.line = n; i.key = hash(s) % 1e6;
    if (a === "film") { F.film = { ...F.film, ...i.o }; return; }
    if (a === "who" || a === "unit") { const m = /^(?:who|unit)\s+([\w-]+)\s*=\s*(.*)$/.exec(s); if (!m) bad(n, `write: ${a} NAME = FIGURE hold=..`); const d = item(m[2]); for (const k of ["hold", "left"]) if (d.o[k] === "nothing") delete d.o[k]; (a === "who" ? F.who : F.units)[m[1]] = { name: m[1], figures: d.w.join(" ").split(/[\s,]+/).filter(Boolean), ...d.o, line: n }; return; }
    if (a === "set") { set = F.sets[b] = { name: b, ...i.o, parts: [], line: n, raw: s }; scene = shot = null; return; }
    if (a === "scene") { set = null; shot = null; scene = { name: b, ...i.o, line: n, raw: s, lines: [], shots: [] }; F.scenes.push(scene); return; }
    if (a === "shot") { if (!scene) bad(n, "a shot stands in a scene"); if (!i.span) bad(n, "write: shot 7 12.3-14.6"); shot = { n: b, from: i.span[0], to: i.span[1], ...i.o, scene, cams: [], lines: [], line: n, key: i.key }; scene.shots.push(shot); F.shots.push(shot); return; }
    if (a === "sign") { if (i.o.size && !["small", "middle", "big", "huge"].includes(i.o.size)) bad(n, `a sign has no size "${i.o.size}". There are: small middle big huge`); if (i.o.box && !["none", "dark", "red", "blue", "gold", "green", "white"].includes(i.o.box)) bad(n, `a sign has no box "${i.o.box}". There are: dark red blue gold green white none`); F.signs.push({ ...i, text: i.w.slice(1).join(" "), shot }); return; }
    if (set) { set.parts.push(i); return; }
    if (!scene) bad(n, `"${a}" stands outside of a scene`);
    if (a === "cam" || a === "to" || a === "shake" || a === "push" || a === "pull" || a === "follow" || a === "drift" || a === "orbit" || a === "slide" || a === "rise") { if (!shot) bad(n, "a camera stands in a shot"); for (const p of s.split(";")) { const q = item(p); q.line = n; q.key = i.key; shot.cams.push(q); } return; }
    const m = /^([\w, -]+?)\s*:\s*(.*)$/.exec(s), t0 = shot ? shot.from : null; if (m && !GROUPS.has(m[1].split(" ")[0])) { for (const nm of m[1].split(",").map(x => x.trim())) { const it = m[2].split(";").map(item).filter(x => x.w.length || Object.keys(x.o).length); for (const x of it) { x.line = n; x.t0 = t0; if (x.w[0] === "facing") x.w = ["turn", "to", x.w[1] || "n"]; if (x.w[0] === "left" && x.w[1]) x.w = ["hold", x.w[1], "left"]; if (x.w[0] === "move" && x.w[1]) x.w = [x.o.with || "walk_b", "by", x.w[1]]; if (/^(speaks?|says|talks)$/.test(x.w[0] || "")) x.w = ["talk"]; } (shot || scene).lines.push({ who: nm, items: it, line: n, shot }); } return; }
    if (GROUPS.has(a)) { i.t0 = t0; i.shot = shot; scene.lines.push({ group: a, ...i }); return; }
    bad(n, `"${a}" is not known here. A line begins with a name and ":", or with cam, to, shake, crowd, column, fight, press, volley, fallen, thing, duel, splash, dust, smoke, fire, blast, gas, row, horsemen, sign, shot, scene.`);
  };
  text.split(/\r?\n/).forEach(read);
  for (const s of F.scenes) { s.from = Math.min(...s.shots.map(x => x.from)); s.to = Math.max(...s.shots.map(x => x.to)); if (!s.shots.length) bad(s.line, `scene ${s.name} has no shot`); for (const x of s.shots) for (const l of x.lines) s.lines.push(l); }
  const S = [...F.shots].sort((a, b) => a.from - b.from); F.shots = S; for (let i = 1; i < S.length; i++) if (Math.abs(S[i].from - S[i - 1].to) > .02) bad(S[i].line, `shot ${S[i].n} begins at ${S[i].from}, but shot ${S[i - 1].n} ends at ${S[i - 1].to}: no gap and no overlap, please`);
  F.end = S.length ? S.at(-1).to : 0; return F;
}
export { num, two };
/** the list of words with their seconds (the form the agent Voices writes): who speaks when, and how wide a mouth is open */
export function voice(text) {
  const W = [], P = []; for (const l of (text || "").split(/\r?\n/)) { let m = /^\s*(\d+)\s+([\d.]+)\s+([\d.]+)\s+(\S+)\s*$/.exec(l); if (m) { W.push({ a: +m[2], b: +m[3], w: m[4] }); continue; } m = /^\s*([\d.]+)\s+([\d.]+)\s{1,}([A-Z][A-Z ]+?)(?:\s{2,}|\s*$)/.exec(l); if (m && +m[2] > +m[1]) P.push({ a: +m[1], b: +m[2], who: m[3].trim().toLowerCase() }); }
  for (const w of W) { const p = P.find(p => w.a >= p.a - .03 && w.a < p.b); w.who = p ? p.who : ""; w.loud = w.w.length > 1 ? w.w === w.w.toUpperCase() && /[A-Z]/.test(w.w) : !!W.find(x => x !== w && x.who === w.who && Math.abs(x.a - w.a) < 1.5 && x.w.length > 1 && x.w === x.w.toUpperCase()); }
  const SH = { a: 1, e: .7, i: .5, o: .85, u: .6, y: .4, m: 0, b: 0, p: 0, f: .25, v: .25, w: .3 };
  for (const w of W) { const c = [...w.w.toLowerCase()].filter(x => /[a-z]/.test(x)); w.m = c.map(x => SH[x] ?? .35); }
  const open = (w, t) => { const u = (t - w.a) / (w.b - w.a), i = Math.min(w.m.length - 1, Math.floor(u * w.m.length)); return w.m[i] ?? .5; };
  return { words: W, turns: P, end: Math.max(0, ...W.map(w => w.b)), /** {open 0..1, loud} or null when this person is silent */ of(who, t, late = 0) { t -= late; for (const w of W) if (t >= w.a && t < w.b && (w.who === who || w.who.endsWith(" " + who) || w.who.startsWith(who + " "))) return { open: w.loud ? Math.max(.6, open(w, t)) : open(w, t), loud: w.loud, w }; return null; } };
}
