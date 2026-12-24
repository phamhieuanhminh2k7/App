KINDS["receipt"] = (function(){
  const names = ["header", "itemised", "totalled"];
  const GAP = 10, LINE = 16, EDGE = GAP + LINE;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); };
  const mix = (a, b, t) => a + (b - a) * t;
  const geo = p => {
    const top = p.y - p.h / 2 + p.h * 0.22, pw = Math.min(p.w * 0.8, 740), bw = Math.min(pw + 90, p.w - 2 * EDGE - 4);
    const sy = top + 68, L = p.y + p.h / 2 - EDGE - 2 - sy, s = clamp(p.s, 0, 2);
    const len = s <= 1 ? L * mix(0.31, 0.56, ease(s)) : L * mix(0.56, 1, ease((s - 1) / 0.5));
    return { top, pw, bw, sy, L, len, s };
  };
  const font = n => "bold " + n + "px 'Courier New', monospace";
  function fit(c, text, maxW, maxH, start) {
    const words = String(text == null ? "" : text).toLowerCase().split(/\s+/).filter(Boolean);
    let size = Math.max(40, Math.floor(start)), lines;
    for (;;) {
      c.font = font(size);
      lines = [];
      let cur = "", wide = false;
      for (const w of words) {
        if (c.measureText(w).width > maxW) wide = true;
        const next = cur ? cur + " " + w : w;
        if (cur && c.measureText(next).width > maxW) { lines.push(cur); cur = w; }
        else cur = next;
      }
      if (cur) lines.push(cur);
      if (size <= 40 || (!wide && lines.length * size * 1.12 <= maxH)) break;
      size = Math.max(40, size - 4);
    }
    return { size, lines, width: Math.max(0, ...lines.map(l => c.measureText(l).width)) };
  }
  function write(c, f, x, y) {
    c.font = font(f.size);
    f.lines.forEach((l, i) => c.fillText(l, x, y + (i - (f.lines.length - 1) / 2) * f.size * 1.12));
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, x = p.x, L = g.L, sy = g.sy, pw = g.pw;
      const left = x - pw / 2, right = x + pw / 2, end = sy + g.len;
      const housing = () => { c.beginPath(); c.roundRect(x - g.bw / 2, g.top + 28, g.bw, 74, 28); };
      const slot = () => { c.beginPath(); c.roundRect(left - 18, sy - 11, pw + 36, 22, 11); };
      const paper = () => {
        c.beginPath(); c.moveTo(left, sy); c.lineTo(right, sy); c.lineTo(right, end - 18);
        const teeth = 18, tw = pw / teeth;
        for (let i = 0; i < teeth; i++) {
          c.lineTo(right - (i + 0.5) * tw, end);
          c.lineTo(right - (i + 1) * tw, end - 18);
        }
        c.closePath();
      };
      c.save();
      c.lineJoin = "round"; c.setLineDash([]);
      // sticker outline: one cream line around the joined shape, set off by a flat gap
      for (const [colour, width] of [[col.paper, 2 * EDGE], [col.ground, 2 * GAP]]) {
        c.strokeStyle = colour; c.lineWidth = width;
        for (const shape of [housing, paper]) { shape(); c.stroke(); }
      }
      c.fillStyle = col.third; housing(); c.fill();
      c.fillStyle = col.ink; slot(); c.fill();
      c.fillStyle = col.paper; paper(); c.fill();

      c.textAlign = "center"; c.textBaseline = "middle";
      const shown = bottom => clamp((g.len - bottom * L) / (L * 0.04), 0, 1);
      const rule = at => {
        if (g.len < at * L + 22) return;
        c.save(); c.strokeStyle = col.ink; c.lineWidth = 5; c.setLineDash([18, 14]);
        c.beginPath(); c.moveTo(left + 45, sy + at * L); c.lineTo(right - 45, sy + at * L); c.stroke(); c.restore();
      };
      const words = (text, from, to, start, bottom) => {
        const f = fit(c, text, pw - 90, (to - from) * L, start);
        c.save(); c.globalAlpha *= shown(bottom); c.fillStyle = col.ink;
        write(c, f, x, sy + (from + to) / 2 * L); c.restore();
      };
      words(p.title, 0.055, 0.245, 88, 0.25);
      rule(0.27);
      words(p.line, 0.31, 0.50, 66, 0.50);
      rule(0.54);

      const t = clamp(g.s - 1, 0, 1);
      const a = ease((t - 0.36) / 0.3);
      if (a > 0) {
        const cy = sy + L * 0.76;
        const f = fit(c, p.total, pw * 0.68, L * 0.2, 170);
        const blockH = f.lines.length * f.size * 1.12;
        c.save();
        c.globalAlpha *= a;
        c.translate(x, cy - 45 * (1 - a));
        c.scale(1 + 0.25 * (1 - a), 1 + 0.25 * (1 - a));
        c.fillStyle = col.ink; write(c, f, 0, 0);
        c.restore();
        const q = ease((t - 0.66) / 0.34);
        if (q > 0) {
          const rx = Math.min(pw * 0.47, f.width * 0.63 + 35), ry = Math.min(L * 0.17, blockH * 0.7 + 18);
          c.strokeStyle = col.accent; c.lineWidth = 13; c.lineCap = "round";
          c.beginPath(); c.ellipse(x, cy, rx, ry, -0.035, -2.5, -2.5 + q * Math.PI * 2.08); c.stroke();
        }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [p.x - g.bw / 2 - EDGE, g.top + 28 - EDGE, p.x + g.bw / 2 + EDGE, g.sy + g.len + EDGE];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { slot: [p.x, g.sy], total: [p.x, g.sy + g.L * 0.76], end: [p.x, g.sy + g.len] } };
    }
  };
})();
