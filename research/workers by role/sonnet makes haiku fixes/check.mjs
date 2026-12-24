// Code checks of the fridge order. node check.mjs <video.js> [--times f] [--json out.json]
// The pretend canvas (no browser) is the one of explainer wave 1: every painted shape is measured and counted to its named part.
import fs from "node:fs"; import vm from "node:vm"; import path from "node:path"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), KIT = path.join(HERE, "../../kinds by skill/animation 2d/kit");
const SUBJ = JSON.parse(fs.readFileSync(process.env.SUBJECT + "/subject.json", "utf8"));
export const IDS = SUBJ.ids;
const WATER = new Set(), FPS = 5, blue = () => false;
const rgbOf = c => { if (typeof c !== "string") return null; if (c[0] === "#") { let h = c.slice(1); if (h.length === 3) h = [...h].map(x => x + x).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)).concat(h.length === 8 ? parseInt(h.slice(6), 16) / 255 : 1); } const m = c.match(/[\d.]+/g); if (/^rgb/.test(c) && m) return [+m[0], +m[1], +m[2], m[3] === undefined ? 1 : +m[3]]; return c === "white" ? [255, 255, 255, 1] : c === "black" ? [0, 0, 0, 1] : c === "transparent" ? [0, 0, 0, 0] : [128, 128, 128, 1]; };
class Path { constructor() { this.p = []; } moveTo(x, y) { this.p.push([x, y]); } lineTo(x, y) { this.p.push([x, y]); } closePath() { } rect(x, y, w, h) { this.p.push([x, y], [x + w, y], [x, y + h], [x + w, y + h]); } roundRect(x, y, w, h) { this.rect(x, y, w, h); } arc(x, y, r) { this.ellipse(x, y, r, r); } ellipse(x, y, rx, ry) { this.p.push([x - rx, y - ry], [x + rx, y - ry], [x - rx, y + ry], [x + rx, y + ry]); } quadraticCurveTo(a, b, c, d) { this.p.push([a, b], [c, d]); } bezierCurveTo(a, b, c, d, e, f) { this.p.push([a, b], [c, d], [e, f]); } arcTo(a, b, c, d) { this.p.push([a, b], [c, d]); } addPath(o) { this.p.push(...o.p); } }
function context(rec) {
  let S = { m: [1, 0, 0, 1, 0, 0], clip: null, a: 1, fillStyle: "#000", strokeStyle: "#000", lineWidth: 1, font: "10px x" }, stack = [], cur = new Path();
  const dev = (x, y) => [S.m[0] * x + S.m[2] * y + S.m[4], S.m[1] * x + S.m[3] * y + S.m[5]];
  const boxOf = (pts, pad = 0) => { if (!pts.length) return null; let b = [1e9, 1e9, -1e9, -1e9]; for (const [x, y] of pts) { const [u, v] = dev(x, y); if (u < b[0]) b[0] = u; if (v < b[1]) b[1] = v; if (u > b[2]) b[2] = u; if (v > b[3]) b[3] = v; } const k = Math.hypot(S.m[0], S.m[1]) * pad; b = [b[0] - k, b[1] - k, b[2] + k, b[3] + k]; if (S.clip) b = [Math.max(b[0], S.clip[0]), Math.max(b[1], S.clip[1]), Math.min(b[2], S.clip[2]), Math.min(b[3], S.clip[3])]; return b[2] > b[0] && b[3] > b[1] ? b : null; };
  const put = (style, box, kind) => { if (!box || S.a < .05) return; const st = typeof style === "object" && style ? style.stops?.[0] : style; const c = rgbOf(st); if (!c || c[3] < .05) return; rec(box, c, kind); };
  const own = {
    save() { stack.push({ ...S, m: S.m.slice(), clip: S.clip && S.clip.slice() }); }, restore() { if (stack.length) S = stack.pop(); },
    translate(x, y) { const m = S.m; m[4] += m[0] * x + m[2] * y; m[5] += m[1] * x + m[3] * y; }, scale(x, y) { const m = S.m; m[0] *= x; m[1] *= x; m[2] *= y; m[3] *= y; },
    rotate(r) { const c = Math.cos(r), s = Math.sin(r), [a, b, c2, d] = S.m; S.m[0] = a * c + c2 * s; S.m[1] = b * c + d * s; S.m[2] = -a * s + c2 * c; S.m[3] = -b * s + d * c; },
    setTransform(a, b, c, d, e, f) { S.m = typeof a === "object" ? [a.a, a.b, a.c, a.d, a.e, a.f] : [a, b, c, d, e, f]; }, resetTransform() { S.m = [1, 0, 0, 1, 0, 0]; }, transform(a, b, c, d, e, f) { const m = S.m; S.m = [m[0] * a + m[2] * b, m[1] * a + m[3] * b, m[0] * c + m[2] * d, m[1] * c + m[3] * d, m[0] * e + m[2] * f + m[4], m[1] * e + m[3] * f + m[5]]; }, getTransform() { const [a, b, c, d, e, f] = S.m; return { a, b, c, d, e, f }; },
    beginPath() { cur = new Path(); }, fill(p) { put(S.fillStyle, boxOf((p instanceof Path ? p : cur).p), "fill"); }, stroke(p) { put(S.strokeStyle, boxOf((p instanceof Path ? p : cur).p, S.lineWidth / 2), "stroke"); },
    clip(p) { const q = (p instanceof Path ? p : cur).p, old = S.clip; S.clip = null; const b = boxOf(q); S.clip = old; if (!b) return; S.clip = old ? [Math.max(b[0], old[0]), Math.max(b[1], old[1]), Math.min(b[2], old[2]), Math.min(b[3], old[3])] : b; },
    fillRect(x, y, w, h) { const p = new Path(); p.rect(x, y, w, h); put(S.fillStyle, boxOf(p.p), "fill"); }, strokeRect(x, y, w, h) { const p = new Path(); p.rect(x, y, w, h); put(S.strokeStyle, boxOf(p.p, S.lineWidth / 2), "stroke"); }, clearRect() { },
    measureText(t) { const s = +(/([\d.]+)px/.exec(S.font)?.[1] || 10); return { width: String(t).length * s * .55, actualBoundingBoxAscent: s * .7, actualBoundingBoxDescent: s * .2 }; },
    fillText(t, x, y) { const s = +(/([\d.]+)px/.exec(S.font)?.[1] || 10), w = String(t).length * s * .55, x0 = own.textAlign === "center" ? x - w / 2 : x; const p = new Path(); p.rect(x0, y - s * .55, w, s * 1.1); const b = boxOf(p.p); if (b && S.a > .5) rec(b, rgbOf(S.fillStyle) || [0, 0, 0, 1], "text", String(t), s * Math.hypot(S.m[0], S.m[1])); }, strokeText() { },
    createLinearGradient() { const g = { stops: [], addColorStop(_, c) { g.stops.push(c); } }; return g; }, createRadialGradient() { return own.createLinearGradient(); }, createConicGradient() { return own.createLinearGradient(); }, createPattern() { return "#888888"; },
    getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(Math.max(4, Math.min(4e6, w * h * 4 | 0))), width: w, height: h }; }, createImageData(w, h) { return own.getImageData(0, 0, w, h); }, putImageData() { }, drawImage() { }, setLineDash() { }, getLineDash() { return []; },
  };
  for (const n of ["moveTo", "lineTo", "closePath", "rect", "roundRect", "arc", "ellipse", "quadraticCurveTo", "bezierCurveTo", "arcTo"]) own[n] = (...a) => cur[n](...a);
  return new Proxy(own, { get: (o, k) => k in o ? o[k] : k === "globalAlpha" ? S.a : k in S ? S[k] : o[k], set: (o, k, v) => { if (k === "globalAlpha") { if (Number.isFinite(v)) S.a = v; } else if (k in S) S[k] = v; else o[k] = v; return true; } });
}
export function run(file, times = path.join(process.env.SUBJECT, "times.json")) {
  const T = JSON.parse(fs.readFileSync(times, "utf8")), code = fs.readFileSync(file, "utf8"), ids = [];
  let frame = null;
  const rec = (b, c, kind, text, size) => { if (!frame) return; frame.n = (frame.n || 0) + 1; frame.h = ((frame.h || 7) * 31 + Math.round(b[0]) * 7 + Math.round(b[1]) * 13 + Math.round(b[2]) * 17 + Math.round(b[3]) * 19 + Math.round(c[0]) + 3 * Math.round(c[1]) + 5 * Math.round(c[2])) % 1000000007; if (kind === "text") frame.texts.push({ text, box: b, size }); const id = ids[ids.length - 1]; if (!id) return; const o = frame.ids[id] || (frame.ids[id] = { box: null, cols: new Map(), sig: 0 });
    o.box = o.box ? [Math.min(o.box[0], b[0]), Math.min(o.box[1], b[1]), Math.max(o.box[2], b[2]), Math.max(o.box[3], b[3])] : b.slice(); o.sig = (o.sig * 31 + Math.round(b[0]) * 7 + Math.round(b[1]) * 13 + Math.round(b[2]) * 17 + Math.round(b[3]) * 19 + c[0] + 3 * c[1] + 5 * c[2]) % 1000000007;
    if (kind === "fill") { const k = c.slice(0, 3).join(","); o.cols.set(k, (o.cols.get(k) || 0) + (b[2] - b[0]) * (b[3] - b[1])); } };
  class OC { constructor(w, h) { this.width = w; this.height = h; } getContext() { return context(() => { }); } }
  class DP { constructor(x = 0, y = 0) { this.x = x; this.y = y; } matrixTransform(m) { return new DP(m.a * this.x + m.c * this.y + m.e, m.b * this.x + m.d * this.y + m.f); } }
  const sand = { DOMPoint: DP, Path2D: Path, OffscreenCanvas: OC, document: { createElement: () => new OC(1, 1) }, console: { log() { }, warn() { }, error() { } } }; vm.createContext(sand);
  for (const m of ["kit", "figures", "inside", "movement", "words", "worlds"]) vm.runInContext(fs.readFileSync(path.join(KIT, m + ".js"), "utf8") + "\n;0", sand, { filename: m + ".js" });
  sand.__push = id => ids.push(id); sand.__pop = () => ids.pop(); sand.__known = IDS;
  vm.runInContext(`TIMES = ${JSON.stringify(T)}; LOOK.grain = 0; { const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { if (typeof o === "function" || !o || !__known.includes(o.id)) return at0.call(this, o, draw); __push(o.id); try { return at0.call(this, o, draw); } finally { __pop(); } }; }`, sand);
  const out = { T, frames: [], errors: [], scenes: [] };
  try { vm.runInContext(`(() => {${code}\n})();0`, sand, { filename: "video.js", timeout: 20000 }); } catch (e) { out.errors.push({ t: null, msg: `does not load: ${e.message} ${/video\.js:\d+/.exec(e.stack || "")?.[0] || ""}` }); return out; }
  out.scenes = JSON.parse(vm.runInContext("JSON.stringify(SCENES.map(s => [s.from, s.to]))", sand));
  sand.__ctx = context(rec);
  const N = Math.floor(T.length * FPS); let spent = Date.now();
  for (let i = 0; i < N; i++) { const t = i / FPS + .001; frame = { t, ids: {}, texts: [] }; ids.length = 0;
    try { vm.runInContext(`picture(__ctx, ${t}, { subs: false })`, sand, { timeout: 5000 }); } catch (e) { const msg = String(e.message).replace(/scene \d+ at second [\d.]+: /, ""); if (!out.errors.some(x => x.msg === msg)) out.errors.push({ t: +t.toFixed(1), msg }); if (out.errors.length > 5) { out.frames.push(frame); break; } }
    out.frames.push(frame); if (Date.now() - spent > 240000) break; }
  out.camera = !!vm.runInContext("!!globalThis.CAMERA", sand);
  out.report = JSON.parse(vm.runInContext("JSON.stringify(globalThis.ROLE_ERRORS || {})", sand));
  return out;
}
// which part must change in which line
export const NEEDS = SUBJ.needs;
const lineWindow = l => [l.s - .3, l.e + .4];
export function acted(R) {      // per line: the parts that are seen AND change during it
  return R.T.lines.map(l => { const [a, b] = lineWindow(l), F = R.frames.filter(f => f.t >= a && f.t <= b); return IDS.filter(id => new Set(F.map(f => f.ids[id]?.sig).filter(x => x !== undefined)).size > 2); });
}
export function check(file, times) {
  const R = run(file, times), F = [], add = (type, id, msg) => { if (!F.some(x => x.type === type && x.id === id && (type === "ACT" || type === "RUN" ? x.msg === msg : true))) F.push({ type, id, msg }); };
  for (const [who, msg] of Object.entries(R.report || {})) add("RUN", who, msg);
  for (const e of R.errors.slice(0, 4)) add("RUN", "code", e.msg + (e.t !== null ? ` at second ${e.t}` : ""));
  if (R.frames.length < 10) { add("RUN", "code", "nothing could be drawn"); return { faults: F, R, acted: [] }; }
  const fr = R.frames, L = R.T.lines;
  for (const id of IDS) if (!fr.some(f => f.ids[id]?.box)) add("MISSING", id, `the part "${id}" is never drawn`);
  if (R.scenes.length) { const end = Math.max(...R.scenes.map(s => s[1])), start = Math.min(...R.scenes.map(s => s[0])); if (end < R.T.length - .6 || start > .05) add("LENGTH", "video", `scenes cover ${start.toFixed(2)} to ${end.toFixed(2)} s, not 0 to ${R.T.length}`); }
  const BIG = new Set(SUBJ.big);
  for (const f of fr) for (const [id, o] of Object.entries(f.ids)) { const b = o.box; if (!b || BIG.has(id) || R.camera) continue; const area = (b[2] - b[0]) * (b[3] - b[1]);
    const vis = Math.max(0, Math.min(1080, b[2]) - Math.max(0, b[0])) * Math.max(0, Math.min(1920, b[3]) - Math.max(0, b[1])), band = Math.max(0, Math.min(1080, b[2]) - Math.max(0, b[0])) * Math.max(0, Math.min(1515, b[3]) - Math.max(1385, b[1]));
    if (vis < area * .7) add("FRAME", id, `"${id}" is more than a third outside the picture at second ${f.t.toFixed(1)} (box x ${b[0].toFixed(0)}..${b[2].toFixed(0)}, y ${b[1].toFixed(0)}..${b[3].toFixed(0)})`);
    else if (band > area * .25) add("SUBTITLE", id, `"${id}" lies on the subtitles (y 1385..1515) at second ${f.t.toFixed(1)}: its y is ${b[1].toFixed(0)}..${b[3].toFixed(0)}`);
    if (Math.max(b[2] - b[0], b[3] - b[1]) < 90) add("TINY", id, `"${id}" is only ${Math.round(Math.max(b[2] - b[0], b[3] - b[1]))} points at second ${f.t.toFixed(1)}; at least 90`); }
  const ac = acted(R);
  NEEDS.forEach((need, i) => { if (!L[i]) return; for (const id of need) { const [a, b] = lineWindow(L[i]); const seen = fr.some(f => f.t >= a && f.t <= b && f.ids[id]?.box); if (!ac[i].includes(id)) add("ACT", id, `line ${i + 1} (${L[i].s}-${L[i].e} s, "${L[i].text}"): "${id}" ${seen ? "does not move or change" : "is not seen"}`); } });
  const texts = new Set(); for (const f of fr) { for (const x of f.texts) { texts.add(x.text); const b = x.box, q = `"${x.text}" at second ${f.t.toFixed(1)}`; if (b[0] < 30 || b[2] > 1050 || b[1] < 30 || b[3] > 1890) add("WORDS", x.text, `${q} is at the edge or outside`); if (b[3] > 1388 && b[1] < 1512) add("WORDS", x.text, `${q} lies on the subtitles`); if (x.size < 40 && !fr.some(g => g.texts.some(y => y.text === x.text && y.size >= 40))) add("WORDS", x.text, `${q} is too small (${x.size.toFixed(0)}, at least 44)`); }
    for (let i = 0; i < f.texts.length; i++) for (let j = 0; j < i; j++) { const a = f.texts[i].box, b = f.texts[j].box; if (Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 10 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 10 && f.texts[i].text !== f.texts[j].text) add("WORDS", f.texts[i].text, `"${f.texts[i].text}" lies over "${f.texts[j].text}" at second ${f.t.toFixed(1)}`); } }
  if (texts.size > 12) add("WORDS", "labels", `${texts.size} different labels; at most 10`);
  return { faults: F, R, acted: ac };
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [file, ...rest] = process.argv.slice(2), opt = n => { const i = rest.indexOf("--" + n); return i < 0 ? undefined : rest[i + 1]; };
  const { faults, R, acted: ac } = check(file, opt("times"));
  // for the fixes: the signature of every part at every looked-at frame, and the compressor's size and colour
  const sig = R.frames.filter((_, i) => i % 5 === 2).map(f => Object.fromEntries(Object.entries(f.ids).map(([k, o]) => [k, o.sig])));
  let area = 0, n = 0; const cols = new Map(); for (const f of R.frames) { const o = f.ids[SUBJ.main]; if (!o?.box) continue; area += (o.box[2] - o.box[0]) * (o.box[3] - o.box[1]); n++; for (const [k, v] of o.cols) cols.set(k, (cols.get(k) || 0) + v); }
  const main = [...cols.entries()].sort((a, b) => b[1] - a[1]).slice(0, 2).map(x => x[0]);
  const boxes = R.frames.filter((_, i) => i % 5 === 2).map(f => ({ t: f.t, ids: Object.fromEntries(Object.entries(f.ids).map(([k, o]) => [k, o.box && o.box.map(Math.round)])), texts: f.texts.map(x => x.text) }));
  if (opt("json")) fs.writeFileSync(opt("json"), JSON.stringify({ n: faults.length, faults, acted: ac, frames: R.frames.filter((_, i) => i % 5 === 2).map(f => ({ t: f.t, h: f.h || 0, n: f.n || 0 })), compressor: { area: n ? Math.round(area / n) : 0, main }, sig, boxes }));
  console.log(`${faults.length} faults`); for (const f of faults) console.log(`${f.type} [${f.id}] ${f.msg}`);
}
