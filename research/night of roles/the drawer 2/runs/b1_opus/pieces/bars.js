KINDS["bars"] = (function(){
  const names = ["axis", "grown", "biggest", "alone"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mixN = (a, b, u) => a + (b - a) * u;
  const ease = u => u * u * (3 - 2 * u);
  const seg = (s, a, b) => ease(clamp((s - a) / (b - a), 0, 1));
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) || 0); };
  const mix = (a, b, u) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(mixN(v, B[i], u))).join(",") + ")"; };
  const lum = h => { const v = rgb(h); return v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11; };
  const front = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  let mc;
  const wide = (t, size) => {
    if (mc === undefined) { try { mc = document.createElement("canvas").getContext("2d"); } catch (e) { mc = null; } }
    if (!mc) return t.length * size * 0.6;
    mc.font = "bold 100px Arial"; return mc.measureText(t).width * size / 100;
  };
  const fit = (texts, w, max) => Math.min(max, Math.floor(100 * w / Math.max(1, ...texts.map(t => wide(t, 100)))));
  const cut = (t, w, size) => { if (wide(t, size) <= w) return t; while (t.length > 1 && wide(t + "…", size) > w) t = t.slice(0, -1); return t.trim() + "…"; };
  const decOf = v => Math.min(2, (String(v).split(".")[1] || "").length);
  const form = (v, mode) => {
    if (mode === 0) return { div: 1, suf: "", dec: decOf(v) };
    const a = Math.abs(v), div = a >= 1e9 ? 1e9 : a >= 1e6 ? 1e6 : a >= 1e3 ? 1e3 : 1, suf = div === 1e9 ? "B" : div === 1e6 ? "M" : div === 1e3 ? "K" : "";
    return { div, suf, dec: mode === 1 && (a / div).toFixed(1).slice(-1) !== "0" ? 1 : 0 };
  };
  const write = (v, f, unit) => (v < 0 ? "-" : "") + unit + (Math.abs(v) / f.div).toFixed(f.dec).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + f.suf;
  const geo = p => {
    const s = clamp(p.s, 0, 3), unit = String(p.unit || "");
    const items = (p.items || []).map(a => ({ name: String(a[0]), v: Number(a[1]) || 0 })), n = Math.max(1, items.length);
    const x0 = p.x - p.w * 0.49, x1 = p.x + p.w * 0.49, y0 = p.y - p.h * 0.49, y1 = p.y + p.h * 0.49, cw = (x1 - x0) / n;
    // names: one row if they fit, else staggered over two or three rows
    let k = 1, nw = cw * 0.92, ns = fit(items.map(i => i.name), nw, 60);
    while (ns < 42 && k < Math.min(3, n)) { k++; nw = cw * (2 * k + 1) / 3 * 0.94; ns = fit(items.map(i => i.name), nw, 48); }
    ns = Math.max(42, ns);
    const floor = y1 - k * ns * 1.2 - 16;
    // values: written in full if they fit, else shortened
    const vw = cw * 0.96;
    let mode = 0, vs = 0;
    for (; mode < 3; mode++) { vs = fit(items.map(i => write(i.v, form(i.v, mode), unit)), vw, 68); if (vs >= 42) break; }
    mode = Math.min(mode, 2); vs = Math.max(42, vs);
    let best = 0;
    items.forEach((it, i) => { if (it.v > items[best].v) best = i; });
    const top = items.length ? Math.max(0, items[best].v) : 0, m = top || 1;
    const second = Math.max(0, ...items.filter((_, i) => i !== best).map(i => i.v)) / m;
    const bigText = items.length ? write(items[best].v, form(items[best].v, mode), unit) : "";
    const bs = Math.max(vs, fit([bigText], x1 - x0, Math.floor(p.h * 0.17)));
    const H1 = floor - y0 - 14 - 0.95 * vs, lift = Math.max(0, 0.95 * vs + 8 - 0.6 * H1 * (1 - second));
    const H3 = H1 - lift - 0.95 * (bs - vs), r = seg(s, 2, 2.5), grow = seg(s, 2.4, 3), H = mixN(H1, H3, r);
    const bw = Math.min(cw * 0.66, 240);
    const bars = items.map((it, i) => {
      const a = 0.4 * i / n, g = seg(s, a, a + 0.6), cx = x0 + cw * (i + 0.5), h = H * Math.max(0, it.v) / m * g, isBest = i === best;
      const size = isBest ? mixN(vs, bs, grow) : vs, text = write(it.v * g, form(it.v, mode), unit), room = isBest ? mixN(vw, x1 - x0, grow) : vw;
      const tw = Math.min(room, wide(text, size)), base = floor - h - 14 - size * 0.15 - (isBest ? lift * r : 0);
      const name = cut(it.name, nw, ns), hw = Math.min(nw, wide(name, ns)) / 2;
      return { cx, h, isBest, size, text, room, base, on: clamp((s - a) / 0.25, 0, 1),
        tx: clamp(cx, x0 + tw / 2, x1 - tw / 2), name, nx: clamp(cx, x0 + hw, x1 - hw), ny: floor + 14 + ns * 0.95 + (i % k) * ns * 1.2 };
    });
    return { s, x0, x1, y0, floor, bw, bars, best, ns, nw, bottom: floor + 16 + k * ns * 1.2 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = front(col), hot = seg(g.s, 1, 2), dim = seg(g.s, 2, 2.8);
      c.save();
      c.textAlign = "center"; c.textBaseline = "alphabetic";
      g.bars.forEach(b => {
        const x = b.cx - g.bw / 2, y = g.floor - b.h, fade = b.isBest ? 1 : 1 - 0.74 * dim;
        if (b.h > 0.5) {
          const r = Math.min(16, b.h / 2, g.bw / 4);
          c.globalAlpha = fade;
          c.fillStyle = b.isBest ? mix(col.second, col.accent, hot) : col.second;
          c.beginPath(); c.roundRect(x, y, g.bw, b.h, [r, r, 0, 0]); c.fill();
          c.save(); c.clip();
          c.fillStyle = "rgba(0,0,0,0.14)"; c.fillRect(x + g.bw * 0.82, y, g.bw * 0.18, b.h);
          c.fillStyle = "rgba(255,255,255," + (0.2 + (b.isBest ? hot * 0.08 * Math.sin((p.t || 0) * 2) : 0)) + ")";
          c.fillRect(x + g.bw * 0.08, y, g.bw * 0.07, b.h);
          c.restore();
        }
        if (b.on > 0) {
          c.globalAlpha = b.on * (b.isBest ? 1 : 1 - 0.6 * dim);
          c.fillStyle = fg; c.font = "bold " + b.size + "px Arial";
          c.fillText(b.text, b.tx, b.base, b.room);
        }
        c.globalAlpha = b.isBest ? 1 : 1 - 0.5 * dim;
        c.fillStyle = fg; c.font = "bold " + g.ns + "px Arial";
        c.fillText(b.name, b.nx, b.ny, g.nw);
      });
      c.globalAlpha = 1; c.fillStyle = fg;
      c.beginPath(); c.roundRect(g.x0, g.floor - 4, g.x1 - g.x0, 8, 4); c.fill();
      c.restore();
    },
    box(p) {
      const g = geo(p);
      const top = Math.min(g.floor - 4, ...g.bars.filter(b => b.on > 0).map(b => b.base - b.size * 0.8));
      return [g.x0, top, g.x1, g.bottom];
    },
    report(p) {
      const g = geo(p), b = g.bars[g.best], anchors = { floor: [p.x, g.floor] };
      if (b) { anchors.biggest = [b.cx, g.floor - b.h]; anchors.value = [b.tx, b.base - b.size * 0.36]; }
      return { state: names[Math.round(g.s)], anchors };
    }
  };
})();
