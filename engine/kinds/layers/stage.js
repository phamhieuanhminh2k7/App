// The stage of a film made of layers (28 December 2026). Written by the app, the same for every film: engine/layered.py lays window.FILM before it.
// FILM: {w, h, fps, seconds, words: [[word, from, to]], footage: folder or "", person: folder or "", cut: [picture numbers with a cut-out], pictures: {name: file}, clips: {name: {folder, n}}}
const F = window.FILM, STAGE = { layers: [], ready: [] };
const pics = new Map(), MOST = 24;
function load(src) {
  if (pics.has(src)) { const p = pics.get(src); pics.delete(src); pics.set(src, p); return p; }
  const p = new Promise(ok => { const i = new Image(); i.onload = () => i.decode().then(() => ok(i), () => ok(i)); i.onerror = () => { console.error("a picture is not there: " + src); ok(null); }; i.src = src; });
  pics.set(src, p); if (pics.size > MOST) pics.delete(pics.keys().next().value); return p;
}
const five = n => String(n).padStart(5, "0"), cutouts = new Set(F.cut || []);
function moving(parent, name, src, file, o) {
  const c = document.createElement("canvas"); c.dataset.name = name; if (src) c.dataset.src = src; c.width = o.w || F.w; c.height = o.h || F.h;
  c.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;" + (o.css || ""); parent.appendChild(c); let was = null; const g = c.getContext("2d");
  return { el: c, async at(t) { const s = file(t); if (s === was) return; was = s; const i = s ? await load(s) : null; if (was !== s) return; g.clearRect(0, 0, c.width, c.height); if (i) g.drawImage(i, 0, 0, c.width, c.height); } };
}
const K = {
  w: F.w, h: F.h, fps: F.fps, seconds: F.seconds, words: F.words,
  footage: (parent, o = {}) => moving(parent, o.name || "footage", "footage", t => F.footage ? `${F.footage}/f${five(Math.min(F.n, Math.max(1, Math.floor(t * F.fps + .5) + 1)))}.jpg` : "", o),
  person: (parent, o = {}) => moving(parent, o.name || "person", "person", t => { const n = Math.min(F.n, Math.max(1, Math.floor(t * F.fps + .5) + 1)); return cutouts.has(n) ? `${F.person}/f${five(n)}.png` : ""; }, o),
  clip: (parent, name, o = {}) => { const c = F.clips[name]; if (!c) throw Error(`there is no clip "${name}"; there are: ${Object.keys(F.clips).join(", ") || "none"}`); return moving(parent, o.name || name, "", t => `${c.folder}/f${five(1 + Math.max(0, Math.min(c.n - 1, Math.floor(t * F.fps + .5))))}.jpg`, { w: c.w, h: c.h, ...o }); },
  picture(parent, name, css = "") { const f = F.pictures[name]; if (!f) throw Error(`there is no picture "${name}"; there are: ${Object.keys(F.pictures).join(", ") || "none"}`); const i = document.createElement("img"); i.dataset.name = name; i.style.cssText = "position:absolute;object-fit:cover;" + css; STAGE.ready.push(new Promise(ok => { i.onload = i.onerror = ok; })); i.src = f; parent.appendChild(i); return i; },
  el(parent, css = "", o = {}) { const e = document.createElement(o.tag || "div"); e.style.cssText = "position:absolute;" + css; if (o.name) e.dataset.name = o.name; if (o.html !== undefined) e.innerHTML = o.html; else if (o.text !== undefined) e.textContent = o.text; parent.appendChild(e); return e; },
  svg(parent, inner, css = "", o = {}) { const e = document.createElement("div"); e.style.cssText = "position:absolute;" + css; if (o.name) e.dataset.name = o.name; e.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="${o.box || `0 0 ${F.w} ${F.h}`}">${inner}</svg>`; parent.appendChild(e); return e; },
  part: (t, a, b) => b <= a ? +(t >= a) : Math.min(1, Math.max(0, (t - a) / (b - a))),
  mix: (a, b, p) => a + (b - a) * p,
  ease: { out: p => 1 - (1 - p) ** 3, in: p => p ** 3, both: p => p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2, back: p => 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2, soft: p => p * p * (3 - 2 * p) },
  random(seed) { let s = [...String(seed)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7); return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; },
  said(text, after = 0) { const q = x => x.toLowerCase().replace(/[^\p{L}\p{N}]/gu, ""), want = text.split(/\s+/).map(q).filter(Boolean), W = F.words.filter(w => w[1] >= after - .01); for (let i = 0; i <= W.length - want.length; i++) if (want.every((x, k) => q(W[i + k][0]) === x)) return W[i][1]; throw Error(`the words "${text}" are not said after ${after} s`); },
};
function LAYER(id, make, z = 50) {
  const box = document.createElement("div"); box.dataset.layer = id; box.style.cssText = `position:absolute;left:0;top:0;width:${F.w}px;height:${F.h}px;z-index:${z};`; document.getElementById("stage").appendChild(box);
  const wrong = e => console.error(`layer ${id}: ${e.message} ${((e.stack || "").split("\n").find(l => /\.js:\d+/.test(l) && !/stage\.js/.test(l)) || "").trim()}`);
  try { STAGE.ready.push(Promise.resolve(make(box, K)).then(d => { STAGE.layers.push({ id, box, draw: d }); if (typeof d !== "function") console.error(`layer ${id}: it gives back no function (t) => ...`); }, wrong)); } catch (e) { wrong(e); }
}
window.addEventListener("error", e => console.error(`file ${(e.filename || "").split("/").pop()}: ${e.message} (line ${e.lineno})`));
const told = new Set();
async function seek(t) {
  await Promise.all(STAGE.ready);
  for (const l of STAGE.layers) if (typeof l.draw === "function") try { await l.draw(t); } catch (e) { const m = `layer ${l.id}: ${e.message} ${((e.stack || "").split("\n").find(x => /\.js:\d+/.test(x)) || "").trim()}`; if (!told.has(m)) { told.add(m); console.error(m + `, at ${t.toFixed(2)} s`); } }
}
// where everything with a name stands at second t, in points of the picture
async function measure(t) {
  await seek(t); const out = [];
  for (const l of STAGE.layers) for (const e of l.box.querySelectorAll("[data-name]")) {
    let o = 1; for (let q = e; q && q !== document.body; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === "none" || s.visibility === "hidden") { o = 0; break; } o *= +s.opacity; }
    if (o < .25) continue; const b = e.getBoundingClientRect(); if (b.width < 3 || b.height < 3 || b.right < 0 || b.bottom < 0 || b.left > F.w || b.top > F.h) continue;
    out.push({ layer: l.id, name: e.dataset.name, src: e.dataset.src || "", x0: Math.round(b.left), y0: Math.round(b.top), x1: Math.round(b.right), y1: Math.round(b.bottom), text: (e.dataset.text || e.innerText || "").replace(/\s+/g, " ").trim().slice(0, 80), z: +l.box.style.zIndex, o: +o.toFixed(2) });
  }
  return out;
}
window.ready = Promise.resolve().then(() => Promise.all(STAGE.ready));
