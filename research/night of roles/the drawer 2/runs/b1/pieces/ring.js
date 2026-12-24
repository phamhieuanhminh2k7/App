KINDS["ring"] = (function(){
  const names = ["empty", "filled", "apart", "beside"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const seg = (s, i) => { const k = clamp(s - i, 0, 1); return k * k * (3 - 2 * k); };
  const est = (t, size) => { let n = 0; for (const ch of String(t)) n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[ilIjft.,:;'!| ()\-]/.test(ch) ? 0.37 : /[mwMW%@…]/.test(ch) ? 0.95 : /[A-Z]/.test(ch) ? 0.74 : 0.61; return n * size; };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); };
  const lum = h => { const v = rgb(h); return 0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2]; };
  const textCol = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  const wrap = (text, size, room) => {
    const out = []; let line = "";
    for (let w of String(text).split(/\s+/).filter(x => x)) {
      if (line && est(line + " " + w, size) <= room) { line += " " + w; continue; }
      if (line) out.push(line);
      while (est(w, size) > room && w.length > 1) {
        let n = w.length - 1; while (n > 1 && est(w.slice(0, n), size) > room) n--;
        out.push(w.slice(0, n)); w = w.slice(n);
      }
      line = w;
    }
    if (line) out.push(line);
    return out;
  };
  const geo = p => {
    const pct = clamp(+p.percent || 0, 0, 100), frac = pct / 100;
    const d = Math.min(1, (String(p.percent).split(".")[1] || "").length);
    const k1 = seg(p.s, 0), k2 = seg(p.s, 1), k3 = seg(p.s, 2);
    const R0 = Math.max(60, Math.min(p.w * 0.36, (p.h / 2 - 150) / 1.14)), cy0 = p.y - 65;
    const R1 = Math.min(p.w * 0.17, p.h * 0.25), cx1 = p.x - p.w / 2 + R1 * 1.14 + 10;
    const R = lerp(R0, R1, k3), cx = lerp(p.x, cx1, k3), cy = lerp(cy0, p.y, k3), T = R * 0.3;
    const mid = -Math.PI / 2 + Math.PI * frac, off = pct < 99.9 && pct > 0 ? R * 0.14 * k2 : 0;
    const rl = cx1 + R1 * 1.14 + 30, rr = p.x + p.w / 2 - 10, rw = rr - rl, rx = (rl + rr) / 2;
    const final = pct.toFixed(d) + "%";
    const s0 = Math.min(180, 2 * R0 * 0.7 * 0.84 / est(final, 1)), s1 = Math.min(280, rw / est(final, 1));
    const size = Math.max(40, lerp(s0, s1, k3));
    let ls = 58, lines = wrap(p.label || "", ls, rw);
    while (lines.length > 2 && ls > 40) { ls -= 2; lines = wrap(p.label || "", ls, rw); }
    if (lines.length > 3) { lines = lines.slice(0, 3); let t = lines[2]; while (t.length > 1 && est(t + "…", ls) > rw) t = t.slice(0, -1); lines[2] = t + "…"; }
    const nx = lerp(p.x, rx, k3), ny = lerp(cy0, p.y - 60, k3);
    const lx = nx, ly = lerp(cy0 + R0 * 1.14 + 24, p.y - 60 + s1 * 0.45 + 30, k3);
    const text = (pct * k1).toFixed(d) + "%";
    const lw = Math.min(rw, Math.max(0, ...lines.map(t => est(t, ls))));
    return { pct, frac, k1, k2, k3, R, T, cx, cy, ox: Math.cos(mid) * off, oy: Math.sin(mid) * off, size, nx, ny, lx, ly, ls, lines, lw, rw, text };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, ink = textCol(col);
      c.save();
      c.strokeStyle = ink; c.globalAlpha = 0.2; c.lineWidth = g.T; c.lineCap = "butt";
      c.beginPath(); c.arc(g.cx, g.cy, g.R - g.T / 2, 0, Math.PI * 2); c.stroke();
      c.globalAlpha = 1;
      const sweep = Math.PI * 2 * g.frac * g.k1;
      if (sweep > 0.001) {
        const a = -Math.PI / 2, x = g.cx + g.ox, y = g.cy + g.oy;
        c.fillStyle = col.accent; c.beginPath();
        c.arc(x, y, g.R, a, a + sweep);
        c.arc(x, y, g.R - g.T, a + sweep, a, true);
        c.closePath(); c.fill();
      }
      c.fillStyle = ink; c.textAlign = "center";
      if (g.k1 > 0) {
        c.globalAlpha = clamp(g.k1 * 3, 0, 1);
        c.textBaseline = "middle"; c.font = "bold " + g.size + "px Arial";
        c.fillText(g.text, g.nx, g.ny);
        c.globalAlpha = 1;
      }
      c.textBaseline = "top"; c.font = "bold " + g.ls + "px Arial";
      g.lines.forEach((t, i) => c.fillText(t, g.lx, g.ly + i * g.ls * 1.1, g.rw));
      c.restore();
    },
    box(p) {
      const g = geo(p), moved = g.k1 > 0 && g.k2 > 0;
      let x0 = g.cx - g.R + Math.min(0, moved ? g.ox : 0), x1 = g.cx + g.R + Math.max(0, moved ? g.ox : 0);
      let y0 = g.cy - g.R + Math.min(0, moved ? g.oy : 0), y1 = g.cy + g.R + Math.max(0, moved ? g.oy : 0);
      if (g.lines.length) { x0 = Math.min(x0, g.lx - g.lw / 2); x1 = Math.max(x1, g.lx + g.lw / 2); y1 = Math.max(y1, g.ly + g.lines.length * g.ls * 1.1); }
      if (g.k1 > 0) { const w = est(g.text, g.size) / 2; x0 = Math.min(x0, g.nx - w); x1 = Math.max(x1, g.nx + w); y0 = Math.min(y0, g.ny - g.size / 2); y1 = Math.max(y1, g.ny + g.size / 2); }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: { ring: [g.cx, g.cy], number: [g.nx, g.ny], label: [g.lx, g.ly] } };
    }
  };
})();
