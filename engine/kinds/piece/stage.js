// The stage every agent's layer stands on (28 December 2026). Written by the app, the same for all: LAYER, seek, the places of everything that has a data-name.
const STAGE = { layers: [], ready: [], Z: window.LAYERS_Z || {} };
function LAYER(id, make, z) {
  const box = document.createElement("div"); box.dataset.layer = id; box.style.cssText = `position:absolute;left:0;top:0;width:1280px;height:720px;z-index:${z ?? STAGE.Z[id] ?? 50};`;
  document.getElementById("stage").appendChild(box);
  try { const draw = make(box, window.K || (typeof K !== "undefined" ? K : {})); STAGE.ready.push(Promise.resolve(draw).then(d => STAGE.layers.push({ id, box, draw: d }), e => console.error(`layer ${id}: ${e.stack || e}`))); }
  catch (e) { console.error(`layer ${id}: ${e.message} ${(e.stack || "").split("\n")[1] || ""}`); }
}
window.addEventListener("error", e => console.error(`file ${(e.filename || "").split("/").pop()}: ${e.message} (line ${e.lineno})`));
const told = new Set();
async function seek(t) {
  await Promise.all(STAGE.ready);
  for (const l of STAGE.layers) if (typeof l.draw === "function") try { await l.draw(t); } catch (e) { const m = `layer ${l.id}: ${e.message} ${(e.stack || "").split("\n")[1] || ""}`; if (!told.has(m)) { told.add(m); console.error(m + ` at ${t.toFixed(2)} s`); } }
}
// where everything with a name stands at second t, in points of the picture
async function measure(t) {
  await seek(t); const out = [];
  for (const l of STAGE.layers) for (const e of l.box.querySelectorAll("[data-name]")) {
    let o = 1; for (let q = e; q && q !== document.body; q = q.parentElement) { const s = getComputedStyle(q); if (s.display === "none" || s.visibility === "hidden") { o = 0; break; } o *= +s.opacity; }
    if (o < .25) continue; const b = e.getBoundingClientRect(); if (b.width < 3 || b.height < 3 || b.right < 0 || b.bottom < 0 || b.left > 1280 || b.top > 720) continue;
    out.push({ layer: l.id, name: e.dataset.name, x0: Math.round(b.left), y0: Math.round(b.top), x1: Math.round(b.right), y1: Math.round(b.bottom), text: (e.dataset.text || e.innerText || "").trim().slice(0, 60), z: +l.box.style.zIndex, o: +o.toFixed(2) });
  }
  return out;
}
window.ready = Promise.resolve().then(() => Promise.all(STAGE.ready));
