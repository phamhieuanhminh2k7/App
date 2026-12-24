KINDS["bars"] = (function(){
  const names = ["axis", "grown", "biggest", "alone"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const seg = (s, i) => { const k = clamp(s - i, 0, 1); return k * k * (3 - 2 * k); };
  const est = (t, size) => { let n = 0; for (const ch of String(t)) n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[ilIjft.,:;'!| ()\-]/.test(ch) ? 0.37 : /[mwMW%@…]/.test(ch) ? 0.95 : /[A-Z]/.test(ch) ? 0.74 : 0.61; return n * size; };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); };
  const mix = (a, b, k) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], k))).join(",") + ")"; };
  const lum = h => { const v = rgb(h); return 0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2]; };
  const textCol = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  const decs = v => Math.min(2, (String(v).split(".")[1] || "").length);
  const commas = (v, d) => { const a = Math.abs(v).toFixed(d).split("."); a[0] = a[0].replace(/\B(?=(\d{3})+(?!\d))/g, ","); return (v < 0 ? "-" : "") + a.join("."); };
  const fmt = (v, final, unit, mode) => {
    if (mode) {
      const m = Math.abs(final), u = m >= 1e12 ? [1e12, "T"] : m >= 1e9 ? [1e9, "B"] : m >= 1e6 ? [1e6, "M"] : m >= 1e3 ? [1e3, "K"] : null;
      if (u) return unit + commas(v / u[0], mode === 1 && final % u[0] !== 0 ? 1 : 0) + u[1];
    }
    return unit + commas(v, decs(final));
  };
  const wrap = (t, size, room) => {
    const lines = [];
    t.split(/\s+/).filter(x => x).forEach(w => {
      const last = lines.length - 1;
      if (last >= 0 && est(lines[last] + " " + w, size) <= room) lines[last] += " " + w;
      else lines.push(w);
    });
    return lines;
  };
  // null when the name cannot be written whole inside its column
  const nameLines = (t, room) => {
    for (let s = 48; s >= 40; s -= 2) if (est(t, s) <= room) return { size: s, lines: [t] };
    const lines = wrap(t, 40, room);
    return lines.length <= 2 && lines.every(l => est(l, 40) <= room) ? { size: 40, lines } : null;
  };
  // names too wide for their columns go on staggered rows, each whole
  const layNames = (p, texts, left, colW) => {
    const cxs = texts.map((t, i) => left + colW * (i + 0.5));
    const fitted = texts.map(t => nameLines(t, colW - 10));
    if (fitted.every(f => f)) return fitted.map((f, i) => Object.assign(f, { x: cxs[i], dy: 0, room: colW - 8, w: colW - 10 }));
    const lo = p.x - p.w / 2 + 4, hi = p.x + p.w / 2 - 4, placed = [];
    return texts.map((t, i) => {
      const longest = Math.max(0, ...t.split(/\s+/).map(w => est(w, 40)));
      const lines = wrap(t, 40, Math.min(hi - lo, Math.max(colW - 10, longest)));
      const w = Math.min(hi - lo, Math.max(0, ...lines.map(l => est(l, 40))));
      const x = clamp(cxs[i], lo + w / 2, hi - w / 2), tall = lines.length * 48;
      let dy = 0;
      while (placed.some(q => x - w / 2 < q.x1 + 12 && x + w / 2 > q.x0 - 12 && dy < q.y1 && dy + tall > q.y0)) dy += 48;
      placed.push({ x0: x - w / 2, x1: x + w / 2, y0: dy, y1: dy + tall });
      return { size: 40, lines, x, dy, room: hi - lo, w };
    });
  };
  const geo = p => {
    const items = p.items || [], n = Math.max(1, items.length), unit = String(p.unit || "");
    const left = p.x - p.w / 2 + 20, right = p.x + p.w / 2 - 20, colW = (right - left) / n;
    const labels = layNames(p, items.map(d => String(d[0])), left, colW);
    const under = Math.max(130, ...labels.map(l => l.dy + (l.lines.length - 1) * 48 + 74));
    const top = p.y - p.h / 2, floor = p.y + p.h / 2 - under, maxH = Math.max(40, floor - (top + 270));
    const max = Math.max(1e-9, ...items.map(d => +d[1] || 0));
    let big = 0; items.forEach((d, i) => { if (+d[1] > +items[big][1]) big = i; });
    const k1 = seg(p.s, 0), k2 = seg(p.s, 1), k3 = seg(p.s, 2);
    const bars = items.map((d, i) => {
      const v = +d[1] || 0, cx = left + colW * (i + 0.5), h = maxH * Math.max(0, v) / max * k1;
      let mode = 0, size = 0;
      for (mode = 0; mode < 3; mode++) { size = Math.min(52, (colW - 8) / est(fmt(v, v, unit, mode), 1)); if (size >= 40) break; }
      mode = Math.min(mode, 2); size = Math.max(40, size);
      return { v, cx, h, mode, size, bw: Math.min(170, colW * 0.68), name: labels[i] };
    });
    let big_ = null;
    if (bars.length) {
      const b = bars[big], full = fmt(b.v, b.v, unit, 0);
      const endSize = Math.max(40, Math.min(150, (p.w - 40) / est(full, 1)));
      const size = lerp(b.size, endSize, k3);
      const text = k3 > 0.5 ? full : fmt(b.v * k1, b.v, unit, b.mode);
      const room = k3 > 0.5 ? p.w - 40 : lerp(colW - 4, p.w - 40, k3);
      const tw = Math.min(room, est(text, size));
      const x = clamp(lerp(b.cx, p.x, k3), p.x - p.w / 2 + tw / 2, p.x + p.w / 2 - tw / 2);
      big_ = { x, y: lerp(floor - b.h - 14, top + 185, k3), size, text, room, tw };
    }
    return { items, unit, left, right, colW, top, floor, bars, big, label: big_, k1, k2, k3 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, ink = textCol(col);
      c.save();
      c.textAlign = "center"; c.textBaseline = "alphabetic";
      g.bars.forEach((b, i) => {
        const big = i === g.big, fade = big ? 1 : 1 - 0.72 * g.k3;
        c.globalAlpha = fade;
        if (b.h > 0.5) {
          c.fillStyle = big ? mix(col.second, col.accent, g.k2) : col.second;
          c.beginPath(); c.roundRect(b.cx - b.bw / 2, g.floor - b.h, b.bw, b.h, [Math.min(14, b.h), Math.min(14, b.h), 0, 0]); c.fill();
        }
        c.fillStyle = ink;
        c.font = "bold " + b.name.size + "px Arial";
        b.name.lines.forEach((t, j) => c.fillText(t, b.name.x, g.floor + 56 + b.name.dy + j * 48, b.name.room));
        if (!big && g.k1 > 0) {
          c.globalAlpha = fade * clamp(g.k1 * 3, 0, 1);
          c.font = "bold " + b.size + "px Arial";
          c.fillText(fmt(b.v * g.k1, b.v, g.unit, b.mode), b.cx, g.floor - b.h - 14, g.colW - 4);
        }
      });
      c.globalAlpha = 1;
      c.fillStyle = ink; c.fillRect(g.left, g.floor, g.right - g.left, 6);
      if (g.label && g.k1 > 0) {
        const l = g.label;
        c.globalAlpha = clamp(g.k1 * 3, 0, 1);
        c.font = "bold " + l.size + "px Arial";
        c.fillText(l.text, l.x, l.y, l.room);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let y0 = g.floor, y1 = g.floor + 6, x0 = g.left, x1 = g.right;
      g.bars.forEach(b => {
        const m = b.name;
        y1 = Math.max(y1, g.floor + 66 + m.dy + (m.lines.length - 1) * 48);
        x0 = Math.min(x0, m.x - m.w / 2); x1 = Math.max(x1, m.x + m.w / 2);
        if (g.k1 > 0) y0 = Math.min(y0, g.floor - b.h - 14 - b.size * 0.75);
      });
      if (g.label && g.k1 > 0) {
        const l = g.label;
        y0 = Math.min(y0, l.y - l.size * 0.75); x0 = Math.min(x0, l.x - l.tw / 2); x1 = Math.max(x1, l.x + l.tw / 2);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), b = g.bars[g.big];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: b ? { biggest: [b.cx, g.floor - b.h], value: [g.label.x, g.label.y - g.label.size * 0.4], floor: [p.x, g.floor] } : { floor: [p.x, g.floor] } };
    }
  };
})();
