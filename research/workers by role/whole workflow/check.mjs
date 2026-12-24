// Code checks across the jobs of one run. node check.mjs <run folder> <jobs: script,direction,beats,picture,subs,sound> [maxLength]
// The picture runs against the drawing kit on a pretend canvas (no browser, no picture).
import fs from "node:fs"; import vm from "node:vm"; import path from "node:path"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), KIT = path.join(HERE, "../../kinds by skill/animation 2d/kit"), FPS = 5;
const [R, jobsArg, maxArg] = process.argv.slice(2), JOBS = jobsArg.split(","), MAXLEN = +(maxArg || 61);
const rd = f => { try { return fs.readFileSync(path.join(R, f), "utf8"); } catch { return null; } };
const js = f => { try { return JSON.parse(rd(f)); } catch { return null; } };
const faults = [], add = (job, role, type, msg) => { const k = m => m.replace(/\d+(\.\d+)?/g, "#"); if (!faults.some(x => x.role === role && x.type === type && k(x.msg) === k(msg))) faults.push({ job, role, type, msg }); };
const bare = w => String(w).toLowerCase().replace(/[^a-z0-9']/g, "");
const lines = (rd("script.txt") || "").split(/\r?\n/).map(s => s.trim()).filter(Boolean), wordsOf = s => String(s).split(/\s+/).filter(w => bare(w));
const has = (n, w) => wordsOf(lines[n - 1] || "").some(x => bare(x) === bare(w));
if (JOBS.includes("script")) {
  const A = (m, t = "SCRIPT") => add("script", "lines", t, m), n = lines.reduce((a, l) => a + wordsOf(l).length, 0);
  if (lines.length < 11 || lines.length > 14) A(`${lines.length} lines, 11 to 14 wanted`);
  if (n < 130 || n > 148) A(`${n} words together, 130 to 148 wanted: ${n < 130 ? "add " + (138 - n) : "cut " + (n - 140)} words`);
  lines.forEach((l, i) => { const k = wordsOf(l).length; if (k < 5 || k > 16) A(`line ${i + 1} has ${k} words, 5 to 16 wanted`); });
  const facts = [[/keep|hold/i, /lend|lent|loan/i], [/few|same (time|day|moment)|at once|all at|together/i], [/back|quick|fast|lock|stuck/i], [/rumou?r|news|whisper|fear|worr|doubt|hears?\b|post/i], [/first|early/i], [/queue|line\b|crowd/i], [/sell|sold|loss|cheap/i, /fail|collapse|broke|break|die|clos|sink|falls?\b/i], [/insur|guarantee|central bank/i]];
  let from = 1;      // line 1 is the hook
  facts.forEach((res, k) => { let last = from; for (const re of res) { const i = lines.findIndex((l, j) => j >= from && re.test(l)); if (i < 0) { A(`fact ${k + 1} is missing or comes too early (looked for ${re.source} from line ${from + 1} on)`); return; } last = Math.max(last, i); } from = last; });
  for (const l of lines) for (const m of l.match(/\d[\d,.]*|\b(thousand|million|billion|percent)\b/gi) || []) if (!["100", "10", "90"].includes(m.replace(/[.,]$/, ""))) A(`the number "${m}" is not one of the given facts`);
}
const T = js("times.json");
if (JOBS.includes("direction")) {
  const P = js("pace.json"), Q = js("pauses.json"), S = js("stress.json");
  if (!P) add("direction", "pace", "PARSE", "pace.json is not readable JSON of the asked form");
  if (!Q) add("direction", "pauses", "PARSE", "pauses.json is not readable JSON of the asked form");
  if (!S) add("direction", "stress", "PARSE", "stress.json is not readable JSON of the asked form");
  lines.forEach((l, i) => { const n = i + 1;
    if (P && !(P[n] >= .85 && P[n] <= 1.15)) add("direction", "pace", "MARK", `line ${n}: pace ${P[n]} must be 0.85 to 1.15`);
    if (Q && !(Q[n] >= .15 && Q[n] <= 1.6)) add("direction", "pauses", "MARK", `line ${n}: pause ${Q[n]} must be 0.15 to 1.6 seconds`);
    if (S && !(S[n] && has(n, S[n]))) add("direction", "stress", "MARK", `line ${n}: stressed word "${S[n]}" is not a word of that line ("${l}")`); });
  if (T && (T.length < 59 || T.length > MAXLEN)) { const sum = lines.reduce((a, _, i) => a + (Q?.[i + 1] || 0), 0), want = sum + (60 - T.length);
    add("direction", "pauses", "LENGTH", `the video is ${T.length.toFixed(1)} s, 59 to ${MAXLEN} wanted. Your pauses add up to ${sum.toFixed(1)} s now; they must add up to about ${want.toFixed(1)} s`); }
}
const beats = js("beats.json"), OWNERS = ["bank", "people", "money", "labels", "all"], B = {};
if (JOBS.includes("beats")) {
  const A = m => add("picture", "beats", "BEATS", m);
  if (!Array.isArray(beats)) A("beats.json is not a JSON list"); else {
    const seen = new Set();
    for (const e of beats) { if (!/^ev_\w+$/.test(e.id) || seen.has(e.id)) A(`event id "${e.id}" is missing, wrong or used twice`); seen.add(e.id); if (!OWNERS.includes(e.owner)) A(`${e.id}: owner "${e.owner}" is not bank, people, money or labels`); if (!has(e.line, e.word)) A(`${e.id}: the word "${e.word}" is not in line ${e.line} ("${lines[e.line - 1]}")`); }
    lines.forEach((l, i) => { const k = beats.filter(e => e.line === i + 1).length; if (!k) A(`line ${i + 1} ("${l}") has no event`); if (k > 3) A(`line ${i + 1} has ${k} events, at most 3`); });
    if (beats.filter(e => e.owner === "labels").length > 8) A("more than 8 events for labels");
  }
}
for (const e of Array.isArray(beats) ? beats : []) B[e.id] = e;
const evSec = id => { const e = B[id]; if (!e || !T) return null; const w = T.words.find(w => w.line === e.line && bare(w.w) === bare(e.word)); return w ? w.s : null; };
// ---------- the pretend canvas ----------
const rgbOf = c => { if (typeof c !== "string") return null; if (c[0] === "#") { let h = c.slice(1); if (h.length === 3) h = [...h].map(x => x + x).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); } const m = c.match(/[\d.]+/g); if (/^rgb/.test(c) && m) return m[3] !== undefined && +m[3] < .05 ? null : [+m[0], +m[1], +m[2]]; return c === "white" ? [255, 255, 255] : c === "black" ? [0, 0, 0] : c === "transparent" ? null : [128, 128, 128]; };
class Path { constructor() { this.p = []; } moveTo(x, y) { this.p.push([x, y]); } lineTo(x, y) { this.p.push([x, y]); } closePath() { } rect(x, y, w, h) { this.p.push([x, y], [x + w, y], [x, y + h], [x + w, y + h]); } roundRect(x, y, w, h) { this.rect(x, y, w, h); } arc(x, y, r) { this.ellipse(x, y, r, r); } ellipse(x, y, rx, ry) { this.p.push([x - rx, y - ry], [x + rx, y - ry], [x - rx, y + ry], [x + rx, y + ry]); } quadraticCurveTo(a, b, c, d) { this.p.push([a, b], [c, d]); } bezierCurveTo(a, b, c, d, e, f) { this.p.push([a, b], [c, d], [e, f]); } arcTo(a, b, c, d) { this.p.push([a, b], [c, d]); } addPath(o) { this.p.push(...o.p); } }
function context(rec) {
  let S = { m: [1, 0, 0, 1, 0, 0], clip: null, a: 1, fillStyle: "#000", strokeStyle: "#000", lineWidth: 1, font: "10px x", textAlign: "left" }, stack = [], cur = new Path();
  const dev = (x, y) => [S.m[0] * x + S.m[2] * y + S.m[4], S.m[1] * x + S.m[3] * y + S.m[5]];
  const boxOf = (pts, pad = 0) => { if (!pts.length) return null; let b = [1e9, 1e9, -1e9, -1e9]; for (const [x, y] of pts) { const [u, v] = dev(x, y); b = [Math.min(b[0], u), Math.min(b[1], v), Math.max(b[2], u), Math.max(b[3], v)]; } const k = Math.hypot(S.m[0], S.m[1]) * pad; b = [b[0] - k, b[1] - k, b[2] + k, b[3] + k]; if (S.clip) b = [Math.max(b[0], S.clip[0]), Math.max(b[1], S.clip[1]), Math.min(b[2], S.clip[2]), Math.min(b[3], S.clip[3])]; return b[2] - b[0] > 2 && b[3] - b[1] > 2 ? b : null; };
  const put = (style, box, kind) => { if (!box || S.a < .05) return; const c = rgbOf(typeof style === "object" && style ? style.stops?.[0] : style); if (c) rec(box, c, kind); };
  const own = {
    save() { stack.push({ ...S, m: S.m.slice(), clip: S.clip && S.clip.slice() }); }, restore() { if (stack.length) S = stack.pop(); },
    translate(x, y) { const m = S.m; m[4] += m[0] * x + m[2] * y; m[5] += m[1] * x + m[3] * y; }, scale(x, y) { const m = S.m; m[0] *= x; m[1] *= x; m[2] *= y; m[3] *= y; },
    rotate(r) { const c = Math.cos(r), s = Math.sin(r), [a, b, c2, d] = S.m; S.m[0] = a * c + c2 * s; S.m[1] = b * c + d * s; S.m[2] = -a * s + c2 * c; S.m[3] = -b * s + d * c; },
    setTransform(a, b, c, d, e, f) { S.m = typeof a === "object" ? [a.a, a.b, a.c, a.d, a.e, a.f] : [a, b, c, d, e, f]; }, resetTransform() { S.m = [1, 0, 0, 1, 0, 0]; }, transform(a, b, c, d, e, f) { const m = S.m; S.m = [m[0] * a + m[2] * b, m[1] * a + m[3] * b, m[0] * c + m[2] * d, m[1] * c + m[3] * d, m[0] * e + m[2] * f + m[4], m[1] * e + m[3] * f + m[5]]; }, getTransform() { const [a, b, c, d, e, f] = S.m; return { a, b, c, d, e, f }; },
    beginPath() { cur = new Path(); }, fill(p) { put(S.fillStyle, boxOf((p instanceof Path ? p : cur).p), "fill"); }, stroke(p) { put(S.strokeStyle, boxOf((p instanceof Path ? p : cur).p, S.lineWidth / 2), "stroke"); },
    clip(p) { const q = (p instanceof Path ? p : cur).p, old = S.clip; S.clip = null; const b = boxOf(q); S.clip = old; if (!b) return; S.clip = old ? [Math.max(b[0], old[0]), Math.max(b[1], old[1]), Math.min(b[2], old[2]), Math.min(b[3], old[3])] : b; },
    fillRect(x, y, w, h) { const p = new Path(); p.rect(x, y, w, h); put(S.fillStyle, boxOf(p.p), "fill"); }, strokeRect(x, y, w, h) { const p = new Path(); p.rect(x, y, w, h); put(S.strokeStyle, boxOf(p.p, S.lineWidth / 2), "stroke"); }, clearRect() { },
    measureText(t) { const s = +(/([\d.]+)px/.exec(S.font)?.[1] || 10); return { width: String(t).length * s * .55, actualBoundingBoxAscent: s * .7, actualBoundingBoxDescent: s * .2 }; },
    fillText(t, x, y) { if (process.env.CHECKS2 && !(Number.isFinite(x) && Number.isFinite(y))) rec(null, null, "nan", String(t)); const s = +(/([\d.]+)px/.exec(S.font)?.[1] || 10), w = String(t).length * s * .55, x0 = S.textAlign === "center" ? x - w / 2 : x; const p = new Path(); p.rect(x0, y - s * .55, w, s * 1.1); const b = boxOf(p.p); if (b && S.a > .5) rec(b, rgbOf(S.fillStyle) || [0, 0, 0], "text", String(t), s * Math.hypot(S.m[0], S.m[1])); }, strokeText() { },
    createLinearGradient() { const g = { stops: [], addColorStop(_, c) { g.stops.push(c); } }; return g; }, createRadialGradient() { return own.createLinearGradient(); }, createConicGradient() { return own.createLinearGradient(); }, createPattern() { return "#888888"; },
    getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(Math.max(4, Math.min(4e6, w * h * 4 | 0))), width: w, height: h }; }, createImageData(w, h) { return own.getImageData(0, 0, w, h); }, putImageData() { }, drawImage() { }, setLineDash() { }, getLineDash() { return []; },
  };
  for (const n of ["moveTo", "lineTo", "closePath", "rect", "roundRect", "arc", "ellipse", "quadraticCurveTo", "bezierCurveTo", "arcTo"]) own[n] = (...a) => cur[n](...a);
  return new Proxy(own, { get: (o, k) => k in o ? o[k] : k === "globalAlpha" ? S.a : k in S ? S[k] : o[k], set: (o, k, v) => { if (k === "globalAlpha") { if (Number.isFinite(v)) S.a = v; } else if (k in S) S[k] = v; else o[k] = v; return true; } });
}
let pic = null;
const out_nan = [];
function run() {
  const code = rd("video.js"), ids = []; let frame = null;
  const rec = (b, c, kind, text, size) => { if (!frame) return; if (kind === "nan") { out_nan.push({ text, ids: ids.slice() }); return; } if (kind === "text") frame.texts.push({ text, box: b, size, ids: ids.slice() });
    for (const id of ids) { const o = frame.ids[id] || (frame.ids[id] = { box: null, cols: new Map(), sig: 0 }); o.box = o.box ? [Math.min(o.box[0], b[0]), Math.min(o.box[1], b[1]), Math.max(o.box[2], b[2]), Math.max(o.box[3], b[3])] : b.slice(); o.sig = (o.sig * 31 + Math.round(b[0] + 7 * b[1] + 13 * b[2] + 17 * b[3]) + c[0]) % 1000000007; if (kind === "fill") { const k = c.join(","); o.cols.set(k, (o.cols.get(k) || 0) + (b[2] - b[0]) * (b[3] - b[1])); } }
    if (kind !== "text" && (b[2] - b[0]) < 1000) frame.all = (frame.all * 31 + Math.round(b[0] + 7 * b[1] + 13 * b[2] + 17 * b[3]) + c[0] + 3 * c[1]) % 1000000007; };
  class OC { constructor(w, h) { this.width = w; this.height = h; } getContext() { return context(() => { }); } }
  class DP { constructor(x = 0, y = 0) { this.x = x; this.y = y; } matrixTransform(m) { return new DP(m.a * this.x + m.c * this.y + m.e, m.b * this.x + m.d * this.y + m.f); } }
  const sand = { DOMPoint: DP, Path2D: Path, OffscreenCanvas: OC, document: { createElement: () => new OC(1, 1) }, console: { log() { }, warn() { }, error() { } } }; vm.createContext(sand);
  for (const m of ["kit", "figures", "inside", "movement", "words", "worlds"]) vm.runInContext(fs.readFileSync(path.join(KIT, m + ".js"), "utf8") + "\n;0", sand, { filename: m + ".js" });
  sand.__push = id => ids.push(id); sand.__pop = () => ids.pop();
  vm.runInContext(`TIMES = ${JSON.stringify(T)}; LOOK.grain = 0; { const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { if (typeof o === "function" || !o || !o.id) return at0.call(this, o, draw); __push(o.id); try { return at0.call(this, o, draw); } finally { __pop(); } }; }`, sand);
  const out = { frames: [], errors: [], roles: {}, col: {} };
  try { vm.runInContext(`(() => {${code}\n})();0`, sand, { filename: "video.js", timeout: 20000 }); } catch (e) { out.errors.push(`does not load: ${e.message}`); return out; }
  sand.__ctx = context(rec);
  for (let i = 0; i < Math.floor(T.length * FPS); i++) { const t = i / FPS + .001; frame = { t, ids: {}, texts: [], all: 0 }; ids.length = 0;
    try { vm.runInContext(`picture(__ctx, ${t}, { subs: false })`, sand, { timeout: 5000 }); } catch (e) { const m = String(e.message).replace(/scene \d+ at second [\d.]+: /, ""); if (out.errors.length < 4 && !out.errors.some(x => x.startsWith(m))) out.errors.push(`${m} (second ${t.toFixed(1)})`); }
    out.frames.push(frame); }
  out.roles = JSON.parse(vm.runInContext("JSON.stringify(globalThis.ROLE_ERRORS || {})", sand));
  out.col = JSON.parse(vm.runInContext("JSON.stringify(globalThis.SHEET_COL || {})", sand));
  return out;
}
const main = o => [...o.cols.entries()].sort((a, b) => b[1] - a[1])[0]?.[0].split(",").map(Number);
if (JOBS.includes("picture") && T && rd("video.js")) {
  pic = run(); const fr = pic.frames, roleFiles = fs.existsSync(path.join(R, "roles")) ? fs.readdirSync(path.join(R, "roles")).map(f => f.replace(/\.js$/, "")) : [];
  const one = roleFiles.includes("all"), own = r => one ? "all" : r, ownerOf = ids => { for (const id of ids) { if (B[id]) return own(B[id].owner); if (id === "bank") return own("bank"); if (id === "mia" || id === "people") return own("people"); } return null; };
  for (const [who, msg] of Object.entries(pic.roles)) add("picture", who === "sheet" ? "sheet" : who, "RUN", `the file of "${who}" fails: ${msg}`);
  for (const e of pic.errors) add("picture", own("bank"), "RUN", "the joined video fails: " + e);
  if (fr.length) {
    for (const [id, r] of [["bank", "bank"], ["mia", "people"], ["people", "people"]]) if (!fr.some(f => f.ids[id]?.box)) add("picture", own(r), "MISSING", `the group "${id}" is never drawn`);
    for (const e of Object.values(B)) { const s = evSec(e.id); if (s === null) continue; const f = fr.find(f => f.ids[e.id]?.box), r = own(e.owner);
      if (!f) add("picture", r, "EVENT", `event ${e.id} ("${e.what}") is never drawn: draw it inside g.at({ id: "${e.id}" }, ...) from S.ev("${e.id}")`);
      else if (f.t < s - .45 || f.t > s + .65) add("picture", r, "EVENT", `event ${e.id} first appears at ${f.t.toFixed(1)} s, its word is at ${s.toFixed(1)} s: its group must be empty before S.ev("${e.id}") - 0.25 and shown from then`); }
    const bk = fr[5]?.ids.bank; if (bk && pic.col.bank) { const c = main(bk), w = rgbOf(pic.col.bank); if (c && w && Math.hypot(c[0] - w[0], c[1] - w[1], c[2] - w[2]) > 45) add("picture", own("bank"), "COLOUR", `the biggest filled form of "bank" is rgb(${c}), not S.col.bank ${pic.col.bank}`); }
    if (process.env.CHECKS2) {
      for (const x of out_nan) { const r = ownerOf([...x.ids].reverse()) || own("labels"); add("picture", r, "ARGS", `g.text got its arguments in the wrong order (it wrote "${x.text}" at no place): it is g.text("THE WORDS", x, y, {size, color, plate}), the words FIRST. The same for g.label(word, [x, y], [dx, dy])`); }
      for (const e of Object.values(B)) { let big = 0, seen = false; for (const f of fr) { const b = f.ids[e.id]?.box; if (b) { seen = true; big = Math.max(big, b[2] - b[0], b[3] - b[1]); } } if (seen && big < 150) add("picture", own(e.owner), "SMALL", `event ${e.id} ("${e.what}") is tiny, ${big | 0} points at its largest; draw it at least 200 across so a phone shows it`); }
    }
    const texts = new Set();
    for (const f of fr) { const s = f.t.toFixed(1);
      for (const [id, o] of Object.entries(f.ids)) { const b = o.box, r = ownerOf([id]); if (!b || !r) continue; if (b[0] < -30 || b[2] > 1110 || b[1] < -30 || b[3] > 1945) add("picture", r, "FRAME", `"${id}" leaves the picture (around second ${s}: x ${b[0] | 0}..${b[2] | 0}, y ${b[1] | 0}..${b[3] | 0})`); if (b[3] > 1400 && b[1] < 1505) add("picture", r, "SUBTITLE", `"${id}" lies on the subtitles (y 1385..1515; around second ${s} its y is ${b[1] | 0}..${b[3] | 0})`); }
      for (const [i, x] of f.texts.entries()) { texts.add(x.text); const b = x.box, r = ownerOf([...x.ids].reverse()) || own("labels");
        if (b[0] < 30 || b[2] > 1050 || b[1] < 20 || b[3] > 1900) add("picture", r, "WORDS", `the text "${x.text}" is cut or at the edge (x ${b[0] | 0}..${b[2] | 0})`);
        if (b[3] > 1388 && b[1] < 1512) add("picture", r, "WORDS", `the text "${x.text}" lies on the subtitles`);
        if (x.size < 38) add("picture", r, "WORDS", `the text "${x.text}" is too small (${x.size | 0}, at least 44)`);
        for (const y of f.texts.slice(0, i)) if (x.text !== y.text && Math.min(b[2], y.box[2]) - Math.max(b[0], y.box[0]) > 12 && Math.min(b[3], y.box[3]) - Math.max(b[1], y.box[1]) > 12) add("picture", r, "OVERLAP", `the text "${x.text}" lies over the text "${y.text}" (second ${s})`);
        for (const m of x.text.match(/\d+/g) || []) if (!["100", "10", "90"].includes(m)) add("picture", r, "FACT", `the text "${x.text}" shows ${m}, not one of the given numbers 100, 10, 90`); } }
    if (texts.size > 14) add("picture", own("labels"), "WORDS", `${texts.size} different texts; at most 14 (8 labels and a few numbers)`);
    (T.lines || []).forEach((l, i) => { const s = new Set(fr.filter(f => f.t >= l.s && f.t <= l.e).map(f => f.all)); if (s.size < 2) add("picture", own("people"), "STILL", `nothing moves or changes during line ${i + 1} ("${lines[i]}")`); });
  }
  for (const r of roleFiles) { const c = rd(`roles/${r}.js`) || ""; const m = c.match(/\bt\s*(?:[<>]=?|-)\s*(?:[2-9]|[1-5]\d)(?:\.\d+)?\b(?!\s*[*/])|\b(?:ease|lin|pop|spring|out|into|land)\(\s*t\s*,\s*(?:[2-9]|[1-5]\d)(?:\.\d+)?\s*[,)]/); if (m) add("picture", r, "SECONDS", `a bare second is written ("${m[0]}"): use S.ev(id) or line(n).s instead`); }
}
if (JOBS.includes("subs")) {
  const C = js("breaks.json"), E = js("emph.json");
  if (!C) add("subtitles", "breaks", "PARSE", "breaks.json is not readable JSON of the asked form");
  if (!E) add("subtitles", "emph", "PARSE", "emph.json is not readable JSON of the asked form");
  lines.forEach((l, i) => { const n = i + 1;
    if (C) { const c = C[n] || []; if (wordsOf(c.join(" ")).join(" ") !== wordsOf(l).join(" ")) add("subtitles", "breaks", "WORDS", `line ${n}: the pieces do not give the line word for word ("${l}")`); for (const p of c) if (wordsOf(p).length > 5) add("subtitles", "breaks", "LONG", `line ${n}: the piece "${p}" has more than 5 words`); }
    if (E && !(E[n] && has(n, E[n]))) add("subtitles", "emph", "MARK", `line ${n}: "${E[n]}" is not a word of that line`); });
}
const cues = [];
if (JOBS.includes("sound")) {
  const SH = JSON.parse(fs.readFileSync(path.join(HERE, "shelf.json"), "utf8")), M = js("music.json"), X = js("sfx.json"), m = SH.music.find(c => c.id === M?.id);
  if (!m) add("sound", "music", "CARD", `music "${M?.id}" is not a card of the shelf`); else { if (T && m.seconds < T.length) add("sound", "music", "LENGTH", `music "${m.id}" lasts ${m.seconds} s, the video ${T.length.toFixed(1)} s`); if (!m.mood.some(x => ["tense", "serious", "curious"].includes(x))) add("sound", "music", "MOOD", `music "${m.id}" has the mood ${m.mood}, this video is serious, tense or curious`); }
  if (!Array.isArray(X)) add("sound", "sfx", "PARSE", "sfx.json is not a JSON list"); else {
    if (X.length < 3 || X.length > 8) add("sound", "sfx", "COUNT", `${X.length} sounds, 3 to 8 wanted`);
    for (const c of X) { if (!SH.sounds.some(s => s.id === c.sound)) add("sound", "sfx", "CARD", `sound "${c.sound}" is not a card of the shelf`); const s = evSec(c.event); if (s === null) add("sound", "sfx", "EVENT", `"${c.event}" is not an event of the list`); else cues.push({ ...c, at: +s.toFixed(2) }); }
    cues.sort((a, b) => a.at - b.at); for (let i = 1; i < cues.length; i++) if (cues[i].at - cues[i - 1].at < .6) add("sound", "sfx", "CLOSE", `two sounds within 0.6 s: ${cues[i - 1].event} and ${cues[i].event}`);
    if (pic) for (const c of cues) { const f = pic.frames.find(f => f.ids[c.event]?.box); if (f && Math.abs(f.t - c.at) > .65) add("picture", pic.frames && B[c.event] ? (fs.existsSync(path.join(R, "roles/all.js")) ? "all" : B[c.event].owner) : "bank", "SYNC", `the sound of ${c.event} lies at ${c.at} s but the picture shows it at ${f.t.toFixed(1)} s`); }
  }
}
const colours = {}; if (pic) for (const id of ["bank", "mia", "people", ...Object.keys(B)]) { const f = pic.frames.find(f => f.ids[id]?.box && f.ids[id].cols.size); if (f) colours[id] = main(f.ids[id]); }
const events = Object.values(B).map(e => { const f = pic?.frames.find(f => f.ids[e.id]?.box), b = f?.ids[e.id].box; return `${e.id} line ${e.line} "${e.word}" ${evSec(e.id)?.toFixed(1)}s ${e.owner}: ${e.what}${pic ? b ? ` -> drawn ${f.t.toFixed(1)}s x ${b[0] | 0}..${b[2] | 0} y ${b[1] | 0}..${b[3] | 0}` : " -> NOT DRAWN" : ""}`; });
fs.writeFileSync(path.join(R, process.argv[5] || "check.json"), JSON.stringify({ n: faults.length, faults, cues, events, colours, texts: pic ? [...new Set(pic.frames.flatMap(f => f.texts.map(x => x.text)))] : [], stills: pic ? (T.lines || []).map((l, i) => new Set(pic.frames.filter(f => f.t >= l.s && f.t <= l.e).map(f => f.all)).size) : [] }, null, 1));
console.log(faults.length);
