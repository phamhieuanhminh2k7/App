// The code checks of this order. node check.mjs <video.js> [--json out.json] [--summary]
// Runs the video.js against the drawing kit on a pretend canvas (no browser, no picture): every painted shape is
// measured with its transform and clip, and counted to the named part it belongs to.
import fs from "node:fs"; import vm from "node:vm"; import path from "node:path"; import { fileURLToPath } from "node:url";
const HERE = path.dirname(fileURLToPath(import.meta.url)), KIT = path.join(HERE, "../../kinds by skill/animation 2d/kit");
export const IDS = ["tank", "tankwater", "bowl", "bowlwater", "pipe", "pipewater", "handle", "chain", "flap", "float", "tap", "tapflow", "person"];
const WATER = new Set(["tankwater", "bowlwater", "pipewater", "tapflow"]), FPS = 10;
const rgbOf = c => { if (typeof c !== "string") return null; if (c[0] === "#") { let h = c.slice(1); if (h.length === 3) h = [...h].map(x => x + x).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)).concat(h.length === 8 ? parseInt(h.slice(6), 16) / 255 : 1); } const m = c.match(/[\d.]+/g); if (/^rgb/.test(c) && m) return [+m[0], +m[1], +m[2], m[3] === undefined ? 1 : +m[3]]; return c === "white" ? [255, 255, 255, 1] : c === "black" ? [0, 0, 0, 1] : c === "transparent" ? [0, 0, 0, 0] : [128, 128, 128, 1]; };
const blue = c => c && c[2] > c[0] + 25 && c[2] > 135 && c[0] + c[1] + c[2] < 640;   // not the dark ink outline (34,48,74), not the pale glass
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
export function run(file, times = path.join(HERE, "times.json")) {
  const T = JSON.parse(fs.readFileSync(times, "utf8")), code = fs.readFileSync(file, "utf8"), ids = [];
  let frame = null;
  const rec = (b, c, kind, text, size) => { if (!frame) return; if (kind === "text") { frame.texts.push({ text, box: b, size }); } const id = ids[ids.length - 1]; if (!id) return; const o = frame.ids[id] || (frame.ids[id] = { box: null, cols: new Map(), sig: 0, n: 0, wbox: null }); const grow = (q) => q ? [Math.min(q[0], b[0]), Math.min(q[1], b[1]), Math.max(q[2], b[2]), Math.max(q[3], b[3])] : b.slice();
    const paleGlass = WATER.has(id) && !blue(c); if (!paleGlass) o.box = grow(o.box); o.n++; o.sig = (o.sig * 31 + Math.round(b[0]) * 7 + Math.round(b[1]) * 13 + Math.round(b[2]) * 17 + Math.round(b[3]) * 19 + c[0]) % 1000000007; if (kind === "fill") { const k = c.slice(0, 3).join(","); o.cols.set(k, (o.cols.get(k) || 0) + (b[2] - b[0]) * (b[3] - b[1])); } };
  class OC { constructor(w, h) { this.width = w; this.height = h; } getContext() { return context(() => { }); } }
  class DP { constructor(x = 0, y = 0) { this.x = x; this.y = y; } matrixTransform(m) { return new DP(m.a * this.x + m.c * this.y + m.e, m.b * this.x + m.d * this.y + m.f); } }
  const sand = { DOMPoint: DP, Path2D: Path, OffscreenCanvas: OC, document: { createElement: () => new OC(1, 1) }, console: { log() { }, warn() { }, error() { } } }; vm.createContext(sand);
  for (const m of ["kit", "figures", "inside", "movement", "words", "worlds"]) vm.runInContext(fs.readFileSync(path.join(KIT, m + ".js"), "utf8") + "\n;0", sand, { filename: m + ".js" });
  sand.__push = id => ids.push(id); sand.__pop = () => ids.pop(); sand.__known = IDS;
  vm.runInContext(`TIMES = ${JSON.stringify(T)}; LOOK.grain = 0; { const at0 = Pen.prototype.at; Pen.prototype.at = function (o, draw) { if (typeof o === "function" || !o || !__known.includes(o.id)) return at0.call(this, o, draw); __push(o.id); try { return at0.call(this, o, draw); } finally { __pop(); } }; }`, sand);
  const out = { T, frames: [], errors: [], scenes: [] };
  try { vm.runInContext(`(() => {${code}\n})();0`, sand, { filename: "video.js", timeout: 20000 }); } catch (e) { out.errors.push({ t: null, msg: `does not load: ${e.message}` + (/video\.js:(\d+)/.exec(e.stack || "")?.[0] ? ` (${/video\.js:(\d+)/.exec(e.stack)[0]})` : "") }); return out; }
  out.scenes = JSON.parse(vm.runInContext("JSON.stringify(SCENES.map(s => [s.from, s.to]))", sand));
  sand.__ctx = context(rec);
  for (let i = 0; i < 20 * FPS; i++) { const t = i / FPS + .001; frame = { t, ids: {}, texts: [] }; ids.length = 0;
    try { vm.runInContext(`picture(__ctx, ${t}, { subs: false })`, sand, { timeout: 5000 }); } catch (e) { const msg = String(e.message).replace(/scene \d+ at second [\d.]+: /, ""); if (!out.errors.some(x => x.msg === msg)) out.errors.push({ t: +t.toFixed(1), msg }); }
    out.frames.push(frame); }
  out.roles = JSON.parse(vm.runInContext("JSON.stringify(globalThis.ROLE_ERRORS || {})", sand));
  return out;
}
const cx = b => (b[0] + b[2]) / 2, cy = b => (b[1] + b[3]) / 2, wd = b => b[2] - b[0], ht = b => b[3] - b[1];
const touch = (a, b, pad) => a[0] - pad <= b[2] && b[0] - pad <= a[2] && a[1] - pad <= b[3] && b[1] - pad <= a[3];
const inside = (a, b, pad) => a[0] >= b[0] - pad && a[1] >= b[1] - pad && a[2] <= b[2] + pad && a[3] <= b[3] + pad;
export function check(file) {
  const R = run(file), F = [], add = (type, id, msg) => { if (!F.some(x => x.type === type && x.id === id && (type !== "ACT" && type !== "RUN" || x.msg === msg))) F.push({ type, id, msg }); };
  for (const [who, msg] of Object.entries(R.roles || {})) add("RUN", "role:" + who, `the file of "${who}" throws: ${msg}`);
  for (const e of R.errors.slice(0, 4)) add("RUN", "code", e.msg + (e.t !== null ? ` at second ${e.t}` : ""));
  if (!R.frames.length) { add("RUN", "code", "nothing could be drawn"); return { faults: F, R }; }
  const L = R.T.lines, fr = R.frames, between = (a, b) => fr.filter(f => f.t >= a && f.t <= b);
  if (R.scenes.length) { const end = Math.max(...R.scenes.map(s => s[1])), start = Math.min(...R.scenes.map(s => s[0])); if (Math.abs(end - 20) > .1 || start > .05) add("LENGTH", "video", `scenes cover ${start.toFixed(2)} to ${end.toFixed(2)} s, not 0 to 20`); }
  for (const id of IDS) if (!fr.some(f => f.ids[id]?.box)) add("MISSING", id, `the part "${id}" is never drawn`);
  // in the frame, free of the subtitles
  for (const f of fr) for (const [id, o] of Object.entries(f.ids)) { const b = o.box; if (!b) continue; if (b[0] < -2 || b[2] > 1082 || b[1] < -2 || b[3] > 1922) add("FRAME", id, `"${id}" leaves the picture at second ${f.t.toFixed(1)} (box x ${b[0].toFixed(0)}..${b[2].toFixed(0)}, y ${b[1].toFixed(0)}..${b[3].toFixed(0)})`); if (b[3] > 1388 && b[1] < 1512) add("SUBTITLE", id, `"${id}" lies on the subtitles (y 1385..1515) at second ${f.t.toFixed(1)}: its y is ${b[1].toFixed(0)}..${b[3].toFixed(0)}`); }
  // the same look
  const firstOf = id => fr.find(f => f.ids[id]?.box)?.ids[id];
  const main = o => [...o.cols.entries()].sort((a, b) => b[1] - a[1])[0]?.[0];
  for (const id of ["tank", "bowl", "pipe", "handle", "flap", "float", "tap"]) { const a = firstOf(id); if (!a) continue; const d0 = Math.hypot(wd(a.box), ht(a.box)), c0 = main(a);
    for (const f of fr) { const o = f.ids[id]; if (!o?.box) continue; const d = Math.hypot(wd(o.box), ht(o.box)), c = main(o); if (c && c0 && c.split(",").some((v, i) => Math.abs(v - c0.split(",")[i]) > 30)) add("LOOK", id, `"${id}" changes its colour, rgb(${c0}) to rgb(${c}) at second ${f.t.toFixed(1)}`); if (id !== "float" && (d > d0 * 1.3 || d < d0 / 1.3)) add("LOOK", id, `"${id}" changes its size (${d0.toFixed(0)} to ${d.toFixed(0)} across) at second ${f.t.toFixed(1)}`); } }
  { const cols = {}; for (const id of WATER) for (const f of fr) { const o = f.ids[id]; if (!o) continue; for (const k of o.cols.keys()) { const c = k.split(",").map(Number); if (blue(c)) (cols[id] || (cols[id] = new Map())).set(k, c); } if (o.cols.size && !o.box) add("LOOK", id, `"${id}" is not drawn blue`); }
    const ref = cols.tankwater || Object.values(cols)[0]; if (ref) for (const [id, set] of Object.entries(cols)) if (![...set.values()].some(c => [...ref.values()].some(r => Math.hypot(c[0] - r[0], c[1] - r[1], c[2] - r[2]) <= 45))) add("LOOK", id, `"${id}" is another blue, rgb(${[...set.values()][0]}), than the tank water rgb(${[...ref.values()][0]})`); }
  // parts that touch
  for (const f of fr) { const I = f.ids, b = id => I[id]?.box, at = ` at second ${f.t.toFixed(1)}`;
    if (b("float") && b("tankwater")) { const gap = cy(b("float")) - b("tankwater")[1], lim = ht(b("float")) * .8 + 15; if (Math.abs(gap) > lim && f.t > .5) add("TOUCH", "float", `the float does not ride on the tank water: its middle is y ${cy(b("float")).toFixed(0)}, the water's top is y ${b("tankwater")[1].toFixed(0)}${at}`); if (cx(b("float")) < b("tankwater")[0] || cx(b("float")) > b("tankwater")[2]) add("TOUCH", "float", `the float is beside the tank water, not over it${at}`); }
    if (b("chain")) { if (b("handle") && !touch(b("chain"), b("handle"), 25)) add("TOUCH", "chain", `the chain does not reach the handle (chain y ${b("chain")[1].toFixed(0)}..${b("chain")[3].toFixed(0)} x ${b("chain")[0].toFixed(0)}..${b("chain")[2].toFixed(0)}, handle x ${b("handle")[0].toFixed(0)}..${b("handle")[2].toFixed(0)} y ${b("handle")[1].toFixed(0)}..${b("handle")[3].toFixed(0)})${at}`); if (b("flap") && !touch(b("chain"), b("flap"), 25)) add("TOUCH", "chain", `the chain does not reach the flap (chain bottom y ${b("chain")[3].toFixed(0)}, flap top y ${b("flap")[1].toFixed(0)})${at}`); }
    if (b("tankwater") && b("tank") && !inside(b("tankwater"), b("tank"), 20)) add("TOUCH", "tankwater", `water stands outside the tank: water x ${b("tankwater")[0].toFixed(0)}..${b("tankwater")[2].toFixed(0)} y ${b("tankwater")[1].toFixed(0)}..${b("tankwater")[3].toFixed(0)}, tank x ${b("tank")[0].toFixed(0)}..${b("tank")[2].toFixed(0)} y ${b("tank")[1].toFixed(0)}..${b("tank")[3].toFixed(0)}${at}`);
    if (b("bowlwater") && b("bowl") && !inside(b("bowlwater"), b("bowl"), 25)) add("TOUCH", "bowlwater", `water stands outside the bowl: water x ${b("bowlwater")[0].toFixed(0)}..${b("bowlwater")[2].toFixed(0)} y ${b("bowlwater")[1].toFixed(0)}..${b("bowlwater")[3].toFixed(0)}, bowl x ${b("bowl")[0].toFixed(0)}..${b("bowl")[2].toFixed(0)} y ${b("bowl")[1].toFixed(0)}..${b("bowl")[3].toFixed(0)}${at}`);
    if (b("pipewater") && b("pipe") && !inside(b("pipewater"), b("pipe"), 30)) add("TOUCH", "pipewater", `water stands outside the pipe${at}: water x ${b("pipewater")[0].toFixed(0)}..${b("pipewater")[2].toFixed(0)} y ${b("pipewater")[1].toFixed(0)}..${b("pipewater")[3].toFixed(0)}, pipe x ${b("pipe")[0].toFixed(0)}..${b("pipe")[2].toFixed(0)} y ${b("pipe")[1].toFixed(0)}..${b("pipe")[3].toFixed(0)}`);
    if (b("pipe") && b("bowl") && !touch(b("pipe"), b("bowl"), 15)) add("TOUCH", "pipe", `the pipe does not start at the bowl${at}`);
    if (b("tap") && b("tank") && !touch(b("tap"), b("tank"), 25)) add("TOUCH", "tap", `the tap is not at the tank${at}`);
    if (b("handle") && b("tank") && !touch(b("handle"), b("tank"), 25)) add("TOUCH", "handle", `the handle is not on the tank${at}`);
    if (b("tapflow") && b("tap") && !touch(b("tapflow"), b("tap"), 30)) add("TOUCH", "tapflow", `the tap's water does not come out of the tap${at}`);
    if (b("flap") && b("tankwater") && b("tank") && (f.t < 3 || f.t > 17.2) && Math.abs(b("flap")[3] - b("tank")[3]) > 60) add("TOUCH", "flap", `the closed flap does not sit on the tank's floor (flap bottom y ${b("flap")[3].toFixed(0)}, tank bottom y ${b("tank")[3].toFixed(0)})${at}`);
  }
  // every sentence is acted in its seconds
  const series = (id, a, b, get) => between(a, b).map(f => f.ids[id]?.box).filter(Boolean).map(get);
  const moves = (id, a, b) => new Set(between(a, b).map(f => f.ids[id]?.sig ?? "none")).size > 2;
  const rise = (id, a, b) => { const s = series(id, a, b, q => q[1]); return s.length < 2 ? 0 : s[0] - Math.min(...s); };   // how far the top goes up
  const fall = (id, a, b) => { const s = series(id, a, b, q => q[1]); return s.length < 2 ? 0 : Math.max(...s) - s[0]; };   // how far the top goes down
  const need = (n, ok, id, msg) => { if (!ok) add("ACT", id, `line ${n} (${L[n - 1].s}-${L[n - 1].e} s, "${L[n - 1].text}"): ${msg}`); };
  const P = n => [L[n - 1].s - .35, L[n - 1].e + .35];
  need(1, moves("person", ...P(1)), "person", "the person does not move");
  need(2, moves("handle", ...P(2)), "handle", "the handle does not move");
  need(2, between(2.5, 4.3).some(f => f.ids.person?.box && f.ids.handle?.box && touch(f.ids.person.box, f.ids.handle.box, 20)), "person", "the person's hand never reaches the handle");
  need(2, moves("chain", ...P(2)), "chain", "the chain does not move");
  need(2, rise("flap", 2.7, 6.0) >= 30, "flap", "the flap does not go up (by 30 or more)");
  need(3, fall("tankwater", 5.7, 8.8) >= 60, "tankwater", "the tank water does not go down (by 60 or more)");
  need(3, rise("bowlwater", 5.7, 8.8) >= 20, "bowlwater", "the bowl water does not go up (by 20 or more)");
  need(4, (series("pipewater", 8.4, 9.0, q => q[1]).length === 0 && series("pipewater", 9.5, 11.8, q => q[1]).length > 0) || rise("pipewater", 8.4, 11.8) >= 30, "pipewater", "no water climbs in the pipe");
  need(5, fall("bowlwater", 11.5, 14.2) >= 40 || (series("bowlwater", 11.4, 12, q => q[1]).length && series("bowlwater", 13.6, 14.2, q => q[1]).length === 0), "bowlwater", "the bowl water does not go down (by 40 or more)");
  need(6, (() => { const a = series("float", 5.8, 6.2, cy)[0], b = series("float", 14.3, 15.5, cy)[0]; return a !== undefined && b !== undefined && b - a >= 60; })(), "float", "the float is not lower than before the flush");
  need(6, series("tapflow", 14.3, 17.2, cy).length >= 10, "tapflow", "no water comes out of the tap");
  need(6, (() => { const f = between(14.3, 16.8).map(x => x.ids.flap?.box && x.ids.tank?.box ? Math.abs(x.ids.flap.box[3] - x.ids.tank.box[3]) : null).filter(x => x !== null); return f.length && Math.min(...f) <= 60; })(), "flap", "the flap is not closed again");
  need(7, rise("tankwater", 16.9, 19.9) >= 60, "tankwater", "the tank water does not go up (by 60 or more)");
  need(7, (() => { const s = series("float", 16.9, 19.9, cy); return s.length > 2 && s[0] - Math.min(...s) >= 40; })(), "float", "the float does not ride up");
  if (series("tapflow", 0, 14, cy).length) add("ACT", "tapflow", "the tap already pours before second 14");
  if (series("tapflow", 19.9, 20, cy).length) add("ACT", "tapflow", "the tap has not stopped at the end");
  // words
  const texts = new Set(); for (const f of fr) { for (const x of f.texts) { texts.add(x.text); const b = x.box, q = `"${x.text}" at second ${f.t.toFixed(1)}`; if (b[0] < 38 || b[2] > 1042 || b[1] < 40 || b[3] > 1880) add("WORDS", x.text, `${q} is too near the edge or outside (x ${b[0].toFixed(0)}..${b[2].toFixed(0)})`); if (b[3] > 1388 && b[1] < 1512) add("WORDS", x.text, `${q} lies on the subtitles`); if (x.size < 40) add("WORDS", x.text, `${q} is too small (${x.size.toFixed(0)}, at least 44)`); }
    for (let i = 0; i < f.texts.length; i++) for (let j = 0; j < i; j++) { const a = f.texts[i].box, b = f.texts[j].box; if (Math.min(a[2], b[2]) - Math.max(a[0], b[0]) > 10 && Math.min(a[3], b[3]) - Math.max(a[1], b[1]) > 10 && f.texts[i].text !== f.texts[j].text) add("WORDS", f.texts[i].text, `"${f.texts[i].text}" lies over "${f.texts[j].text}" at second ${f.t.toFixed(1)}`); } }
  if (texts.size > 6) add("WORDS", "labels", `${texts.size} different labels; at most 6`);
  return { faults: F, R };
}
export function summary(R) {       // what a manager reads instead of a render
  const at = [1, 4, 5.4, 8, 11, 13.5, 15, 17, 19.8], out = ["Boxes of the named parts (x0 y0 x1 y1), per second:"];
  for (const id of IDS) out.push(`${id}: ` + at.map(t => { const b = R.frames[Math.floor(t * FPS)]?.ids[id]?.box; return `${t}s ${b ? b.map(v => Math.round(v)).join(" ") : "-"}`; }).join(" | "));
  out.push("labels: " + [...new Set(R.frames.flatMap(f => f.texts.map(x => `${x.text} (${f.t.toFixed(0)}s)`)).map(s => s))].filter((v, i, a) => a.findIndex(w => w.split(" (")[0] === v.split(" (")[0]) === i).join(", "));
  return out.join("\n");
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [file, ...rest] = process.argv.slice(2), { faults, R } = check(file), j = rest.indexOf("--json");
  if (j >= 0) fs.writeFileSync(rest[j + 1], JSON.stringify({ n: faults.length, faults, summary: summary(R) }, null, 1));
  console.log(`${faults.length} faults`); for (const f of faults) console.log(`${f.type} [${f.id}] ${f.msg}`); if (rest.includes("--summary")) console.log(summary(R));
}
