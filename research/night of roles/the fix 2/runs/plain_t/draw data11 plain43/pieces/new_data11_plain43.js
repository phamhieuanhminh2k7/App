KINDS["new_data11_plain43"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const em = t => Array.from(t).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.96 : /[A-Z]/.test(ch) ? 0.78 : /[ijlI .,:;'!|]/.test(ch) ? 0.34 : 0.64), 0);
  const wrap = (words, size, max) => {
    const lines = [];
    words.forEach(w => {
      const last = lines.length - 1;
      if (last >= 0 && em(lines[last] + " " + w) * size <= max) lines[last] += " " + w;
      else lines.push(w);
    });
    return lines;
  };
  const geo = p => {
    const words = String(p.label || "earn vs own").split(/\s+/).filter(Boolean);
    const W = p.w * 0.9, H = p.h * 0.84, max = W * 0.84;
    let size = 240, lines;
    for (;;) {
      lines = wrap(words, size, max);
      const wide = Math.max(...lines.map(l => em(l) * size));
      if ((wide <= max && lines.length * size * 1.15 <= H * 0.78) || size <= 40) break;
      size = Math.max(40, size - 4);
    }
    return { size, lines, W, H, x: p.x - W / 2, y: p.y - H / 2 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 1), e = s * s * (3 - 2 * s);
      c.save();
      c.fillStyle = col.paper;
      c.beginPath(); c.roundRect(g.x, g.y, g.W, g.H, Math.min(g.W, g.H) * 0.08); c.fill();
      c.fillStyle = col.ink;
      c.font = "bold " + g.size + "px Arial";
      c.textAlign = "center";
      c.textBaseline = "middle";
      const lh = g.size * 1.15;
      const top = g.y + g.H * 0.44 - (g.lines.length - 1) * lh / 2;
      g.lines.forEach((l, i) => c.fillText(l, p.x, top + i * lh));
      const full = g.W * 0.8, barW = full * (0.16 + 0.84 * e), barH = g.H * 0.05;
      c.fillStyle = col.accent;
      c.beginPath(); c.roundRect(p.x - full / 2, g.y + g.H * 0.88, barW, barH, barH / 2); c.fill();
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [g.x, g.y, g.x + g.W, g.y + g.H];
    },
    report(p) {
      const g = geo(p);
      return { state: p.s < 0.5 ? "first" : "second", anchors: { top: [p.x, g.y], left: [g.x, p.y], right: [g.x + g.W, p.y], bottom: [p.x, g.y + g.H] } };
    }
  };
})();