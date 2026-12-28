// The stage of a film made by seats (29 December 2026). Written by the app, the same for every film. engine/seats.py lays window.FILM before it, the kit's pieces after it, and START() last.
// FILM: {w, h, fps, seconds, n, words: [[word, from, to]], windows: [{x, y, w, h, blur, dark, turn}] (shares of the film; the last is the main one), footage, fw, fh, person, cut: [numbers],
//        pictures: {name: file}, clips: {name: {folder, n, w, h}}, slots: [{id, kind, from, to}], views: {slot: [[part, x, y, zoom]]}, faces: [[t, [x, y, w, h]...]], calls: [{seat, id, piece, from, to, space, depth, o}]}
const F = window.FILM, PIECES = {}, STAGE = { ready: [], calls: [], windows: [], seat: "" };
const pics = new Map(), MOST = 30, five = n => String(n).padStart(5, "0"), cutouts = new Set(F.cut || []);
function load(src) {
  if (pics.has(src)) { const p = pics.get(src); pics.delete(src); pics.set(src, p); return p; }
  const p = new Promise(ok => { const i = new Image(); i.onload = () => i.decode().then(() => ok(i), () => ok(i)); i.onerror = () => { console.error("a picture is not there: " + src); ok(null); }; i.src = src; });
  pics.set(src, p); if (pics.size > MOST) pics.delete(pics.keys().next().value); return p;
}
function PIECE(name, make) { PIECES[name] = make; }
const number = t => Math.min(F.n, Math.max(1, Math.floor(t * F.fps + .5) + 1)), slotAt = t => F.slots.findLast(s => t >= s.from - 1e-4) ?? F.slots[0];
const E = { out: p => 1 - (1 - p) ** 3, in: p => p ** 3, both: p => p < .5 ? 4 * p ** 3 : 1 - (-2 * p + 2) ** 3 / 2, back: p => 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2, soft: p => p * p * (3 - 2 * p) };
/** what a piece draws with: its own space is w x h points, its own time begins at 0 */
function kit(w, h, c) {
  return {
    w, h, fps: F.fps, seconds: c.to - c.from, words: F.words.filter(x => x[1] >= c.from - .05 && x[1] < c.to).map(([a, b, d]) => [a, b - c.from, d - c.from]),
    el(parent, css = "", o = {}) { const e = document.createElement(o.tag || "div"); e.style.cssText = "position:absolute;" + css; if (o.name) e.dataset.name = o.name; if (o.html !== undefined) e.innerHTML = o.html; else if (o.text !== undefined) e.textContent = o.text; parent.appendChild(e); return e; },
    svg(parent, inner, css = "left:0;top:0;width:100%;height:100%", o = {}) { const e = document.createElement("div"); e.style.cssText = "position:absolute;" + css; if (o.name) e.dataset.name = o.name; e.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%" viewBox="${o.box || `0 0 ${w} ${h}`}">${inner}</svg>`; parent.appendChild(e); return e; },
    /** a picture or a clip that was given, by its name: fills its box (fit "cover" or "contain"); a clip plays from its beginning */
    picture(parent, name, css = "", o = {}) {
      const e = document.createElement("canvas"); e.dataset.name = o.name || name; const clip = F.clips[name], one = F.pictures[name]; if (!clip && !one) throw Error(`there is no picture "${name}"`);
      e.style.cssText = `position:absolute;object-fit:${o.fit || "cover"};` + css; parent.appendChild(e); const g = e.getContext("2d");
      const lay = i => { if (!i) return; if (e.width !== i.naturalWidth) { e.width = i.naturalWidth; e.height = i.naturalHeight; } g.clearRect(0, 0, e.width, e.height); g.drawImage(i, 0, 0); };
      if (one) STAGE.ready.push(load(one).then(lay)); else { let was = 0; c.each.push(async t => { const k = 1 + Math.floor(t * F.fps + .5) % clip.n; if (k !== was) { was = k; lay(await load(`${clip.folder}/f${five(k)}.${clip.ext || "jpg"}`)); } }); }
      return e;
    },
    part: (t, a, b) => b <= a ? +(t >= a) : Math.min(1, Math.max(0, (t - a) / (b - a))), mix: (a, b, p) => a + (b - a) * p, ease: E,
    random(seed) { let s = [...String(seed)].reduce((a, q) => (a * 31 + q.charCodeAt(0)) >>> 0, 7); return () => { s = (s + 0x6D2B79F5) >>> 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; },
  };
}
const wrong = (c, e) => console.error(`${c.seat}/${c.id} (${c.piece}): ${e.message} ${((e.stack || "").split("\n").find(l => /\.js:\d+/.test(l) && !/stage\.js/.test(l)) || "").trim()}`);
function lay(c, parent, w, h, main) {
  const b = document.createElement("div"); b.dataset.call = main ? `${c.seat}/${c.id}` : ""; b.style.cssText = `position:absolute;left:0;top:0;width:${w}px;height:${h}px;z-index:${c.depth};display:none;`; parent.appendChild(b); const one = { ...c, box: b, each: [], main };
  try { if (!PIECES[c.piece]) throw Error("this piece is not in the kit"); one.draw = PIECES[c.piece](b, kit(w, h, one), structuredClone(c.o)); if (typeof one.draw !== "function") throw Error("it gives back no function (t) => ..."); STAGE.calls.push(one); } catch (e) { wrong(c, e); }
}
/** where the footage lies in a window of w x h at t: the point (x, y) of the picture in the middle, no edge inside */
function view(t, w, h) {
  const s = slotAt(t), V = F.views[s.id] ?? [[0, .5, .5, 1]], p = Math.min(1, Math.max(0, (t - s.from) / Math.max(.01, s.to - s.from))); let k = V.findLastIndex(v => v[0] <= p); if (k < 0) k = 0; const a = V[k], b = V[k + 1] ?? a, q = b === a ? 0 : E.soft((p - a[0]) / Math.max(1e-6, b[0] - a[0])), m = i => a[i] + (b[i] - a[i]) * q;
  const z = Math.max(w / F.fw, h / F.fh) * Math.max(1, m(3)), W = F.fw * z, H = F.fh * z; return { x: Math.min(0, Math.max(w - W, w / 2 - m(1) * W)), y: Math.min(0, Math.max(h - H, h / 2 - m(2) * H)), z };
}
function START() {
  const stage = document.getElementById("stage"), W = F.windows, last = W[W.length - 1], mw = Math.round(last.w * F.w), mh = Math.round(last.h * F.h);
  W.forEach((q, k) => {
    const main = k === W.length - 1, w = Math.round(q.w * F.w), h = Math.round(q.h * F.h), z = Math.max(w / mw, h / mh), frame = document.createElement("div"), world = document.createElement("div"), blur = (q.blur || 0) * F.h;
    frame.style.cssText = `position:absolute;left:${Math.round(q.x * F.w)}px;top:${Math.round(q.y * F.h)}px;width:${w}px;height:${h}px;overflow:hidden;z-index:${k + 1};border-radius:${(q.round || 0) * F.w}px;`; world.style.cssText = `position:absolute;left:${(w - mw * z) / 2}px;top:${(h - mh * z) / 2}px;width:${mw}px;height:${mh}px;transform-origin:0 0;transform:scale(${z * (blur ? 1.08 : 1)})${blur ? ` translate(${-mw * .04}px,${-mh * .04}px)` : ""};${blur || q.dark ? `filter:blur(${blur / z}px) brightness(${1 - (q.dark || 0)});` : ""}`; frame.appendChild(world); stage.appendChild(frame);
    const canvas = z_ => { const c = document.createElement("canvas"); c.width = mw; c.height = mh; c.style.cssText = `position:absolute;left:0;top:0;z-index:${z_};`; world.appendChild(c); return { c, g: c.getContext("2d"), was: "" }; }; STAGE.windows.push({ main, film: F.footage ? canvas(0) : null, man: F.person && main ? canvas(20) : null });
    for (const c of F.calls) if (c.space === "window" && (main || c.seat === "animation")) lay(c, world, mw, mh, main);
  });
  const all = document.createElement("div"); all.style.cssText = `position:absolute;left:0;top:0;width:${F.w}px;height:${F.h}px;z-index:50;`; stage.appendChild(all); for (const c of F.calls) if (c.space === "film") lay(c, all, F.w, F.h, true);
  STAGE.mw = mw; STAGE.mh = mh; window.ready = Promise.all(STAGE.ready);
}
window.addEventListener("error", e => console.error(`file ${(e.filename || "").split("/").pop()}: ${e.message} (line ${e.lineno})`));
const told = new Set();
async function seek(t) {
  await Promise.all(STAGE.ready); const n = number(t), s = slotAt(t), film = s && s.kind !== "animation";
  for (const w of STAGE.windows) for (const [q, file] of [[w.film, film && `${F.footage}/f${five(n)}.jpg`], [w.man, film && cutouts.has(n) && `${F.person}/f${five(n)}.png`]]) {
    if (!q) continue; const v = view(t, STAGE.mw, STAGE.mh), key = file ? `${file} ${v.x} ${v.y} ${v.z}` : "none"; if (key === q.was) continue; q.was = key; const i = file ? await load(file) : null; q.g.clearRect(0, 0, STAGE.mw, STAGE.mh); if (i) q.g.drawImage(i, v.x, v.y, F.fw * v.z, F.fh * v.z);
  }
  for (const c of STAGE.calls) {
    const on = t >= c.from - 1e-4 && t < c.to - 1e-4; c.box.style.display = on ? "block" : "none"; if (!on) continue;
    try { for (const f of c.each) await f(t - c.from); await c.draw(t - c.from); } catch (e) { if (!told.has(c.id + e.message)) { told.add(c.id + e.message); wrong(c, e); } }
  }
}
/** where everything with a name stands at second t, in points of the film; and the faces of the footage */
async function measure(t) {
  await seek(t); const out = [], L = F.windows[F.windows.length - 1], wx = Math.round(L.x * F.w), wy = Math.round(L.y * F.h);
  for (const c of STAGE.calls) if (c.main && c.box.style.display !== "none") for (const e of c.box.querySelectorAll("[data-name]")) {
    let o = 1; for (let q = e; q && q !== document.body; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === "none" || s.visibility === "hidden") { o = 0; break; } o *= +s.opacity; }
    if (o < .25) continue; const b = e.getBoundingClientRect(), [x0, y0, x1, y1] = c.space === "window" ? [wx, wy, wx + STAGE.mw, wy + STAGE.mh] : [0, 0, F.w, F.h]; if (b.width < 3 || b.height < 3 || b.right < x0 || b.bottom < y0 || b.left > x1 || b.top > y1) continue;
    const text = (e.dataset.text || e.innerText || "").replace(/\s+/g, " ").trim().slice(0, 80), r = document.createRange(); let k = b; if (text && !e.dataset.text) { r.selectNodeContents(e); const q = r.getBoundingClientRect(); if (q.width > 2) k = q; }
    out.push({ seat: c.seat, id: c.id, name: e.dataset.name, x0: Math.round(k.left), y0: Math.round(k.top), x1: Math.round(k.right), y1: Math.round(k.bottom), text, o: +o.toFixed(2), room: [x0, y0, x1, y1] });
  }
  const s = slotAt(t), f = F.faces.find(q => Math.abs(q[0] - t) < .4); if (f && s.kind !== "animation") { const v = view(t, STAGE.mw, STAGE.mh); for (const b of f.slice(1)) out.push({ seat: "footage", id: "face", name: "face", x0: Math.round(wx + v.x + b[0] * v.z), y0: Math.round(wy + v.y + b[1] * v.z), x1: Math.round(wx + v.x + (b[0] + b[2]) * v.z), y1: Math.round(wy + v.y + (b[1] + b[3]) * v.z), text: "", o: 1, room: [0, 0, F.w, F.h] }); }
  return out;
}
