// The page of a "studio" film (engine/flow_tools_studio.py): boxes with keys, drawn picture by picture. It decides nothing: every place, size and second comes from the
// Python side in window.SCENE. seek(f) shows picture f (from 1). keys: {prop: [[picture, value, ease], ...]}: between two keys the value glides with the ease of the later one.
(() => {
  const S = window.SCENE, E = {
    line: t => t, out: t => 1 - Math.pow(1 - t, 3), hard: t => 1 - Math.pow(1 - t, 5), in: t => t * t * t, both: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
    back: t => { const c = 1.35; return 1 + (c + 1) * Math.pow(t - 1, 3) + c * Math.pow(t - 1, 2); }, hold: t => t < 1 ? 0 : 1 };
  const val = (K, f) => { if (f <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (f <= K[i][0]) { const [a, u] = K[i - 1], [b, v, e] = K[i]; return u + (v - u) * E[e || "out"]((f - a) / Math.max(1, b - a)); } return K[K.length - 1][1]; };
  const by = {}, stage = document.getElementById("stage"), M = S.moments.map(m => { const g = document.createElement("div"); g.className = "moment " + m.ground; g.innerHTML = '<div class="cam"></div>'; stage.appendChild(g); return { ...m, el: g, cam: g.firstChild, on: null }; });
  const N = S.nodes.map(n => { const e = document.createElement("div"); e.className = "n " + (n.cls || ""); e.style.cssText = n.css || ""; e.innerHTML = n.html || ""; if (n.z != null) e.style.zIndex = n.z; by[n.id] = e; (n.parent ? by[n.parent] : n.top ? M[n.m].el : M[n.m].cam).appendChild(e);
    const o = { ...n, e, path: e.querySelectorAll("[data-draw]"), num: e.querySelector("[data-num]"), bar: e.querySelector("[data-bar]") }; o.path.forEach(p => { p._l = p.getTotalLength(); p.style.strokeDasharray = p._l + " " + p._l; }); return o; });
  window.seek = f => {
    for (const m of M) { const on = f >= m.a && f <= m.b; if (m.on !== on) { m.el.style.display = on ? "block" : "none"; m.on = on; } if (on) { const s = val(m.zoom, f), x = val(m.pan, f), b = val(m.blur, f); m.cam.style.transform = `translate(${x}px,0) scale(${s})`; m.cam.style.filter = b > .3 ? `blur(${b}px)` : "none"; } }
    for (const n of N) { const m = M[n.m]; if (!(f >= m.a && f <= m.b)) continue; const K = n.keys, g = (k, d) => K[k] ? val(K[k], f) : d, o = f < n.a || f > n.b ? 0 : g("o", 1), e = n.e; e.style.display = o > .004 ? "" : "none"; if (o <= .004) continue;
      const b = g("bl", 0), sx = g("sx", 1), sy = g("sy", 1), s = g("s", 1); e.style.opacity = o; e.style.transform = `translate(${g("x", 0)}px,${g("y", 0)}px) translate(-50%,-50%) rotate(${g("r", 0)}deg) scale(${s * sx},${s * sy})`; e.style.filter = b > .3 ? `blur(${b}px)` : "none";
      if (n.path.length) { const p = g("part", 1); n.path.forEach((q, i) => { const L = n.path.length, u = Math.max(0, Math.min(1, p * L - i)); q.style.strokeDashoffset = q._l * (1 - u); q.style.visibility = u > .001 ? "visible" : "hidden"; }); }
      if (n.num) n.num.textContent = (n.pre || "") + Math.round(g("num", 0)).toLocaleString("en-US") + (n.suf || ""); if (n.bar) n.bar.style.width = Math.max(0, g("bar", 1)) * 100 + "%"; }
    return f; };
  window.ready = (async () => { await Promise.all([...document.fonts].map(f => f.load())); await Promise.all([...document.images].map(i => i.decode().catch(() => { throw Error("a picture is not there: " + i.src); }))); seek(1); return S.n; })();
})();
