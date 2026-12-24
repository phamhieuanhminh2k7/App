KINDS["bars"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.split("").map(x => x + x).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(",") + ")"; };
  const dec = v => Number.isInteger(v) ? 0 : (Math.abs(v * 10 - Math.round(v * 10)) < 1e-6 ? 1 : 2);
  const full = (u, v, d) => (v < 0 ? "-" : "") + u + Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
  const short = (u, v, d) => {
    const a = Math.abs(v), units = [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e3, "K"]];
    for (const [n, k] of units) if (a >= n) { const q = a / n; return (v < 0 ? "-" : "") + u + (q < 10 ? Math.round(q * 10) / 10 : Math.round(q)) + k; }
    return full(u, v, d);
  };
  const geo = p => {
    const items = (p.items || []).map(a => [String(a[0]), Number(a[1]) || 0]);
    const left = p.x - p.w / 2, top = p.y - p.h / 2, floor = top + p.h - 115, plotTop = top + 240;
    const n = Math.max(1, items.length), step = (p.w - 20) / n, bw = Math.min(step * 0.68, 210);
    let max = 0, big = 0;
    items.forEach((it, i) => { if (it[1] > items[big][1]) big = i; max = Math.max(max, it[1]); });
    const H = Math.max(10, floor - plotTop), g = ease(p.s);
    const bars = items.map((it, i) => ({ name: it[0], v: it[1], x: left + 10 + step * (i + 0.5), h: max > 0 ? Math.max(0, it[1]) / max * H * g : 0 }));
    return { left, top, floor, step, bw, big, bars, g };
  };
  const nameLines = (c, s, room) => {
    const words = s.split(/\s+/);
    if (c.measureText(s).width <= room || words.length < 2) return [s];
    let best = null, bw = Infinity;
    for (let i = 1; i < words.length; i++) {
      const a = words.slice(0, i).join(" "), b = words.slice(i).join(" ");
      const w = Math.max(c.measureText(a).width, c.measureText(b).width);
      if (w < bw) { bw = w; best = [a, b]; }
    }
    return best;
  };
  return {
    draw(c, p) {
      const G = geo(p), col = p.col, unit = String(p.unit || "");
      const t2 = ease(p.s - 1), t3 = clamp(p.s - 2, 0, 1), room = G.step - 10;
      c.save();
      c.textAlign = "center";
      G.bars.forEach((b, i) => {
        const isBig = i === G.big;
        c.globalAlpha = isBig ? 1 : 1 - 0.75 * ease(t3);
        if (b.h > 0.5) {
          c.fillStyle = isBig ? mix(col.second, col.accent, t2) : col.second;
          const r = Math.min(16, b.h / 2, G.bw / 2);
          c.beginPath(); c.roundRect(b.x - G.bw / 2, G.floor - b.h, G.bw, b.h, [r, r, 0, 0]); c.fill();
        }
        c.fillStyle = col.paper;
        c.font = "bold 42px Arial"; c.textBaseline = "top";
        nameLines(c, b.name, room).forEach((ln, k) => c.fillText(ln, b.x, G.floor + 20 + k * 46, room));
      });
      c.fillStyle = col.paper; c.fillRect(G.left + 8, G.floor - 3, p.w - 16, 7);
      c.textBaseline = "alphabetic";
      G.bars.forEach((b, i) => {
        const isBig = i === G.big, a = clamp(G.g * 4, 0, 1);
        if (a <= 0) return;
        const d = dec(b.v), shown = G.g >= 1 ? b.v : Number((b.v * G.g).toFixed(d));
        c.font = "bold 40px Arial";
        const compact = c.measureText(full(unit, b.v, d)).width > room;
        const text = compact ? short(unit, shown, d) : full(unit, shown, d);
        c.globalAlpha = a * (isBig ? 1 : 1 - 0.75 * ease(t3));
        const y0 = G.floor - b.h - 16;
        if (!isBig || t3 <= 0) { c.fillStyle = col.paper; c.fillText(text, b.x, y0, room); return; }
        const up = ease(t3 * 2), grow = ease(t3 * 2 - 1);
        const whole = full(unit, b.v, d);
        c.font = "bold 100px Arial";
        const large = Math.min(140, 100 * (p.w - 40) / Math.max(1, c.measureText(whole).width));
        const size = lerp(40, large, grow);
        c.font = "bold " + size + "px Arial";
        const out = grow > 0 ? whole : text;
        const tw = c.measureText(out).width, max = lerp(room, p.w - 40, grow), w = Math.min(tw, max);
        const x = clamp(b.x, G.left + 10 + w / 2, G.left + p.w - 10 - w / 2);
        c.fillStyle = mix(col.paper, col.accent, ease(t3));
        c.fillText(out, lerp(b.x, x, grow), lerp(y0, G.top + 140, up), max);
      });
      c.restore();
    },
    box(p) {
      const G = geo(p);
      let y0 = G.floor - 3;
      if (G.g > 0) G.bars.forEach(b => { y0 = Math.min(y0, G.floor - b.h - 46); });
      const t3 = clamp(p.s - 2, 0, 1);
      if (t3 > 0 && G.bars.length) y0 = Math.min(y0, lerp(G.floor - G.bars[G.big].h - 46, G.top + 40, ease(t3 * 2)));
      return [G.left + 8, y0, G.left + p.w - 8, G.floor + 112];
    },
    report(p) {
      const G = geo(p), b = G.bars[G.big];
      return { state: ["axis", "grown", "biggest", "alone"][Math.round(clamp(p.s, 0, 3))], anchors: b ? { biggest: [b.x, G.floor - b.h] } : {} };
    }
  };
})();
