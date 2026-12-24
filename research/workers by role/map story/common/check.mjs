// code checks for one film.json: node check.mjs film.json [origins.json] [--fix]   -> JSON {faults:[{kind,owner,text}], fix:{...}}
import { readFileSync } from "node:fs"; import { dirname, join } from "node:path"; import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url)), TOOL = join(HERE, "../../../kinds by skill/map story/tool");
const A = process.argv.slice(2), rd = f => JSON.parse(readFileSync(f, "utf8").replace(/^\uFEFF/, ""));
const out = { faults: [] }, fault = (kind, owner, text) => out.faults.push({ kind, owner, text });
const done = () => { console.log(JSON.stringify(out)); process.exit(0); };
let F, OR = { camera: [], things: [] }; try { F = rd(A[0]); } catch (e) { fault("parse", "all", "the file is not valid JSON: " + e.message); done(); }
if (A[1]) OR = rd(A[1]);
const WO = rd(join(HERE, "words.json")), SENT = rd(join(HERE, "sentences.json")), WORLD = rd(join(TOOL, "world.json"));
// a canvas that draws nothing but measures text roughly
const nothing = () => {}; const fakeG = () => { const st = [], p = { globalAlpha: 1, font: "40px x", letterSpacing: "0px" }; const g = new Proxy(p, { get(o, k) { if (k in o) return o[k]; if (k === "save") return () => st.push({ ...p }); if (k === "restore") return () => Object.assign(p, st.pop()); if (k === "measureText") return s => ({ width: String(s).length * (+(/(\d+(\.\d+)?)px/.exec(p.font)?.[1] ?? 40)) * .56 + String(s).length * parseFloat(p.letterSpacing || 0) }); if (k === "createLinearGradient" || k === "createRadialGradient" || k === "createPattern" || k === "createConicGradient") return () => ({ addColorStop: nothing }); if (k === "getImageData" || k === "createImageData") return (a, b, c, d) => ({ data: new Uint8ClampedArray(4) }); if (k === "getTransform") return () => ({}); if (k === "canvas") return { width: 1080, height: 1920 }; return nothing; } }); return g; };
globalThis.Path2D = class { constructor() { return new Proxy(this, { get: () => nothing }); } };
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return fakeG(); } };
globalThis.DOMMatrix = class { constructor() { return new Proxy(this, { get: () => nothing }); } };
let src = readFileSync(join(TOOL, "film.js"), "utf8"); if (!src.includes("return { draw, check, bad,")) throw new Error("tool changed");
src = src.replace("return { draw, check, bad,", "return { camera, view, vec, things, along, progress, countryAt2: countryAt, boxes: () => boxes, draw, check, bad,");
const film = new Function(src + "\nreturn film;")();
const own = (list, i) => OR[list]?.[i] ?? "all";
const g = fakeG(); let FL, R;
try { FL = film(structuredClone(F), WO, WORLD); R = FL.check(g); for (let t = 0; t <= 20; t += 1 / 30) FL.draw(g, t); }
catch (e) { fault("throws", "all", "the drawing program breaks: " + e.message); done(); }
const who = s => { let m = /thing (\d+)/.exec(s); if (m) return own("things", +m[1] - 1); m = /camera (\d+)/i.exec(s); if (m) return own("camera", +m[1] - 1); if (/CAMERA|ZOOM|EMPTY|NOTHING HAPPENS/.test(s)) return own("camera", 0); return "all"; };
for (const s of R.wrong) fault("tool: wrong field", who(s), s);
const shipHints = R.hints.filter(s => s.startsWith("A SHIP ON LAND")); for (const s of R.hints) if (!s.startsWith("A SHIP ON LAND")) fault("tool: " + s.split(":")[0], who(s), s);
const D2 = Math.PI / 180, km = (a, b) => { const [l1, p1] = [a[0] * D2, a[1] * D2], [l2, p2] = [b[0] * D2, b[1] * D2]; return 6371 * Math.acos(Math.max(-1, Math.min(1, Math.sin(p1) * Math.sin(p2) + Math.cos(p1) * Math.cos(p2) * Math.cos(l2 - l1)))); };
const geo = p => [Math.atan2(p[1], p[0]) / D2, Math.asin(Math.max(-1, Math.min(1, p[2] / Math.hypot(...p)))) / D2];
const P = { Lisbon: [-9.14, 38.72], Cape: [18.47, -34.36], Malindi: [40.12, -3.22], Calicut: [75.78, 11.25] };
const word = w => WO.words.filter(x => x.word.toLowerCase().replace(/[^\p{L}\p{N}]/gu, "") === w.toLowerCase());
const things = FL.things, cameraOwner = own("camera", 0), otherOwner = r => [...OR.things].find(Boolean) ?? r;
const marksOwner = (dflt) => OR.marks ?? dflt, routeOwner = OR.route ?? "all";
// 1. the camera shows what is spoken
const shows = (t, p) => { const V = FL.view(FL.camera(t)), x = V.on(FL.vec(...p)); return { ok: !!x && x[0] >= 60 && x[0] <= 1020 && x[1] >= 120 && x[1] <= 1150, x, wide: V.K.wide }; };
const SPOKEN = [["Lisbon", [1.7, 2.9], P.Lisbon], ["Lisbon (S2, both ends of the straight line)", [5.0, 6.4], P.Lisbon], ["Calicut (S2, both ends of the straight line)", [5.0, 6.4], P.Calicut], ["Africa", [7.3, 8.5], [20, 2]], ["the Atlantic", [9.6, 9.9], [-22, -8]], ["the Cape", [12.1, 13.1], P.Cape], ["Malindi", [14.8, 16.2], P.Malindi], ["Calicut", [18.5, 19.8], P.Calicut], ["India", [19.2, 19.8], [77, 14]]];
for (const [n, ts, p] of SPOKEN) { const bad = ts.map(t => [t, shows(t, p)]).filter(x => !x[1].ok); if (bad.length) { const [t, s] = bad[0]; fault("camera does not show what is spoken", cameraOwner, `at ${t} s the narrator speaks of ${n} at [${p}], but it is ${s.x ? `at x ${Math.round(s.x[0])}, y ${Math.round(s.x[1])}, outside the picture's free area (x 60-1020, y 120-1150)` : "behind the globe"}; the camera there is wide ${Math.round(s.wide)} km`); } }
// 2. true coordinates, names, marks
const NAMES = [[/lisbon/i, P.Lisbon], [/good hope|\bcape\b/i, P.Cape], [/malindi/i, P.Malindi], [/calicut|kozhikode/i, P.Calicut]];
things.forEach(T => { if (!(T.do === "dot" || T.do === "label" || T.do === "icon") || !T.p) return; const at = geo(T.p), t = T.text ?? ""; if (T.do !== "icon") for (const [re, p] of NAMES) if (re.test(t) && km(at, p) > 60 && !/km|line|1[45]\d\d/i.test(t)) fault("name at a wrong place", own("things", T.i), `${T.who} stands at [${at.map(x => x.toFixed(2))}], the true place is [${p}]`);
  if (/^africa$/i.test(t) && !(FL.countryAt2(T.p) && at[0] > -18 && at[0] < 52)) fault("name at a wrong place", own("things", T.i), `the label Africa at [${at.map(x => x.toFixed(1))}] is not on Africa`);
  if (/^india$/i.test(t) && FL.countryAt2(T.p) !== "IN") fault("name at a wrong place", own("things", T.i), `the label India at [${at.map(x => x.toFixed(1))}] is not on India`);
  if (/atlantic/i.test(t) && (FL.countryAt2(T.p) || at[0] < -70 || at[0] > 15)) fault("name at a wrong place", own("things", T.i), `the label Atlantic at [${at.map(x => x.toFixed(1))}] is not in the Atlantic sea`); });
for (const [n, re, p, t] of [["Lisbon", NAMES[0][0], P.Lisbon, 1.7], ["the Cape of Good Hope", NAMES[1][0], P.Cape, 12.1], ["Malindi", NAMES[2][0], P.Malindi, 14.8], ["Calicut", NAMES[3][0], P.Calicut, 18.5]]) {
  const d = things.find(T => T.do === "dot" && T.p && km(geo(T.p), p) <= 60 && T.a <= t + .2 && T.z >= t + .4);
  if (!d) fault("a stop has no mark when spoken", marksOwner("all"), `there is no "dot" at ${n} [${p}] that is on the picture at ${t} s when the narrator names it`);
  else if (!things.some(T => (T.do === "dot" || T.do === "label") && re.test(T.text ?? "") && T.p && km(geo(T.p), p) <= 300 && T.a <= t + .2 && T.z >= t + .4)) fault("a stop has no name", marksOwner("all"), `${n} has no name on the picture at ${t} s`); }
// 3. the route
const isStraight = T => T.stops.length === 2 && km(geo(T.stops[0]), P.Lisbon) < 100 && km(geo(T.stops[1]), P.Calicut) < 100 && T.head !== "ship";
const lines = things.filter(T => T.do === "line" && !isStraight(T)).sort((a, b) => a.a - b.a);
if (!lines.length) fault("no route", routeOwner, "there is no route line through the four stops");
else {
  const pts = lines.flatMap(T => T.path.map(geo));
  let last = 0, okOrder = true;
  for (const [n, p] of Object.entries(P)) { let j = -1; for (let i = last; i < pts.length; i++) if (km(pts[i], p) < 150) { j = i; break; } if (j < 0) { fault("route misses a stop or has the wrong order", routeOwner, `the route does not reach ${n} [${p}] after the stop before it`); okOrder = false; } else last = j; }
  if (km(pts[0], P.Lisbon) > 150) fault("route misses a stop or has the wrong order", routeOwner, "the route does not start at Lisbon");
  if (km(pts.at(-1), P.Calicut) > 150) fault("route misses a stop or has the wrong order", routeOwner, "the route does not end at Calicut");
  const crossed = new Map(); for (const q of pts) { if (Object.values(P).some(p => km(q, p) < 250)) continue; const c = FL.countryAt2(FL.vec(...q)); if (c && !crossed.has(c)) crossed.set(c, q); }
  if (crossed.size || shipHints.length) fault("ship runs over land", routeOwner, `the sea route crosses land: ${[...[...crossed].slice(0, 6).map(([c, q]) => `${WORLD.countries[c].name} at [${q.map(x => x.toFixed(1))}]`), ...shipHints.slice(0, 6).map(h => h.replace("A SHIP ON LAND: ", ""))].join("; ")}; put points at sea around it`);
  const iC = pts.findIndex(q => km(q, P.Cape) < 150); if (iC > 0 && Math.min(...pts.slice(0, iC).map(q => q[0])) > -18) fault("route does not swing out west", routeOwner, "between Lisbon and the Cape the route must swing far out west into the Atlantic (a longitude of -20 or less)");
  const tip = t => { let T = lines[0]; for (const L of lines) if (L.a <= t) T = L; if (t < T.a) return null; return [T, geo(FL.along(T, FL.progress(T, t)))]; };
  if (lines[0].a > 3.5) fault("route starts late", routeOwner, `the route only begins at ${lines[0].a.toFixed(1)} s`);
  if (okOrder) for (const [n, p, w] of [["the Cape", P.Cape, "Cape"], ["Malindi", P.Malindi, "Malindi"], ["Calicut", P.Calicut, "Calicut"]]) { const due = word(w)[0].start; let got = null; for (let t = 0; t <= 20; t += .1) { const q = tip(t); if (q && km(q[1], p) < 150) { got = t; break; } } if (got == null) fault("ship does not arrive", routeOwner, `the ship's tip never reaches ${n} within the film`); else if (Math.abs(got - due) > 1.0) fault("ship arrives at the wrong second", routeOwner, `the ship reaches ${n} at ${got.toFixed(1)} s, but the narrator says "${w}" at ${due} s`); }
  let gone = 0, first = null; for (let t = 0; t <= 20; t += .25) { const q = tip(t); if (!q || q[0].by.at(-1)[0] <= t) continue; const x = FL.view(FL.camera(t)).on(FL.vec(...q[1])); if (!x || x[0] < 0 || x[0] > 1080 || x[1] < 60 || x[1] > 1180) { gone += .25; first ??= t; } }
  if (gone > .75) fault("the moving ship is out of the picture", cameraOwner, `the ship is outside the picture for ${gone} s of its way, first at ${first} s`);
  if (!lines.some(T => T.head === "ship")) fault("no ship at the tip", routeOwner, 'the route line has no "head": "ship"');
}
// 4. the straight line of S2
const straight = things.find(T => (T.do === "measure" && km(geo(T.pa), P.Lisbon) < 100 && km(geo(T.pb), P.Calicut) < 100) || (T.do === "line" && isStraight(T)));
if (!straight || straight.a > 5.5 || straight.z < 5.5) fault("S2 has no picture of the straight line", OR.distance ?? marksOwner("all"), 'at 5.5 s there must be a straight line from Lisbon to Calicut (a "measure", or a 2-point "line" without a ship)');
else if (!(straight.do === "measure" && (!straight.text || /8[, ]?800|8[, ]?79\d/.test(straight.text))) && !things.some(T => /8[, ]?800/.test(T.text ?? "") || (T.do === "number" && Math.abs(T.to - 8800) < 450))) fault("S2 does not show the right km", OR.distance ?? marksOwner("all"), "the straight line's length 8,800 km is not written on the picture");
for (const T of things) { if (T.do === "number" && Math.abs(T.to - 8800) > 450 && T.to > 5000) fault("a wrong number", own("things", T.i), `${T.who} counts to ${T.to}; the only distance given is 8,800 km`); }
// 5. words on the subtitles; sentences; length
const low = new Set(); for (let t = 0; t < 20; t += .1) { FL.draw(g, t); for (const b of FL.boxes()) if (b.T && !b.icon && b.a > .6 && b.y1 > 1185 && b.y0 < 1320 && !low.has(b.T.i)) { low.add(b.T.i); if (!R.hints.some(h => h.startsWith("BEHIND THE SUB") && h.includes(b.T.who))) fault("words on the subtitles", own("things", b.T.i), `${b.T.who} lies on the subtitles at ${t.toFixed(1)} s (y ${Math.round(b.y0)}-${Math.round(b.y1)})`); } }
SENT.forEach(([a, b, s], i) => { if (!things.some(T => T.a >= a - .5 && T.a <= b - .2) && !FL_cam().some(k => k >= a - .5 && k <= b - .2)) fault("a sentence has no new picture", cameraOwner, `during S${i + 1} (${a}-${b} s) nothing new appears and the camera does not start a move`); });
function FL_cam() { return (F.camera ?? []).map(k => { if (typeof k.at === "number") return k.at; const m = /^(after )?(.*?)(?:#(\d+))?([+-]\d*\.?\d+)?$/.exec(String(k.at)); const w = word(m[2].split(" ")[0].replace(/[^\p{L}\p{N}]/gu, ""))[(+m[3] || 1) - 1]; return w ? (m[1] ? w.end : w.start) + +(m[4] ?? 0) : -9; }); }
if (F.length != null && Math.abs(F.length - 20) > .5) fault("wrong length", "all", `"length" is ${F.length}; the film is 20 s`);
out.fix = [12.1, 13.1].map(t => { const s = shows(t, P.Cape); return { t, wide: Math.round(s.wide), x: s.x && Math.round(s.x[0]), y: s.x && Math.round(s.x[1]) }; });
done();
