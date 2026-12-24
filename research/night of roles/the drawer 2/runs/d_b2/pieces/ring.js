KINDS["ring"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const geo = p => {
    const share = clamp(Number(p.percent) || 0, 0, 100) / 100;
    const left = p.x - p.w / 2, top = p.y - p.h / 2;
    const R0 = Math.max(60, Math.min(p.w * 0.38, (p.h - 240) / 2.2));
    const cy0 = top + Math.max(0, (p.h - (2.18 * R0 + 230)) / 2) + R0 * 1.09;
    const R1 = Math.min(p.w * 0.19, p.h * 0.25);
    const cx1 = left + R1 * 1.09 + 10, cy1 = p.y - 30;
    const rl = cx1 + R1 * 1.09 + 30, room = left + p.w - 10 - rl, rx = rl + room / 2;
    const t1 = ease(p.s), t2 = ease(p.s - 1), t3 = ease(p.s - 2);
    const R = lerp(R0, R1, t3), cx = lerp(p.x, cx1, t3), cy = lerp(cy0, cy1, t3);
    const big = Math.min(240, room / 2.6), mid = Math.min(180, R0 * 1.46 * 0.8 / 2.6);
    const size = lerp(mid, big, t3);
    const tx = lerp(p.x, rx, t3), ty = lerp(cy0, cy1 - 40, t3);
    const ly = lerp(cy0 + R0 * 1.09 + 30, cy1 - 40 + big * 0.5 + 30, t3);
    const a0 = -Math.PI / 2, sweep = Math.PI * 2 * share * t1, am = a0 + Math.PI * share;
    const off = R * 0.09 * t2, dx = Math.cos(am) * off, dy = Math.sin(am) * off;
    return { R, cx, cy, size, tx, ty, ly, room, a0, sweep, dx, dy, t1 };
  };
  const wrap = (c, s, room) => {
    const lines = [];
    let cur = "";
    s.split(/\s+/).forEach(w => {
      const next = cur ? cur + " " + w : w;
      if (cur && c.measureText(next).width > room) { lines.push(cur); cur = w; } else cur = next;
    });
    if (cur) lines.push(cur);
    return lines;
  };
  const sector = (c, x, y, R, a, b) => {
    c.beginPath(); c.arc(x, y, R, a, b); c.arc(x, y, R * 0.73, b, a, true); c.closePath(); c.fill();
  };
  return {
    draw(c, p) {
      const G = geo(p), col = p.col;
      c.save();
      const full = Math.PI * 2;
      if (full - G.sweep > 0.0001) {
        c.globalAlpha = 0.25; c.fillStyle = col.paper;
        sector(c, G.cx, G.cy, G.R, G.a0 + G.sweep, G.a0 + full);
        c.globalAlpha = 1;
      }
      if (G.sweep > 0.0001) { c.fillStyle = col.accent; sector(c, G.cx + G.dx, G.cy + G.dy, G.R, G.a0, G.a0 + G.sweep); }
      c.textAlign = "center";
      const a = clamp(p.s * 4, 0, 1);
      if (a > 0) {
        const v = Number(p.percent) || 0, d = Number.isInteger(v) ? 0 : 1;
        c.globalAlpha = a; c.fillStyle = col.paper; c.textBaseline = "middle";
        c.font = "bold " + G.size + "px Arial";
        c.fillText((clamp(v, 0, 100) * G.t1).toFixed(d) + "%", G.tx, G.ty, G.size * 2.65);
        c.globalAlpha = 1;
      }
      const label = String(p.label || "");
      let size = 58, lines;
      for (;;) {
        c.font = "bold " + size + "px Arial";
        lines = wrap(c, label, G.room);
        if (size <= 40 || (lines.length <= 3 && lines.every(l => c.measureText(l).width <= G.room))) break;
        size -= 2;
      }
      if (lines.length > 3) lines = [lines[0], lines[1], lines.slice(2).join(" ")];
      c.fillStyle = col.paper; c.textBaseline = "top";
      lines.forEach((l, i) => c.fillText(l, G.tx, G.ly + i * size * 1.15, G.room));
      c.restore();
    },
    box(p) {
      const G = geo(p), n = String(p.label || "").length;
      const half = Math.min(G.room, n * 32) / 2, th = p.s > 0 ? G.size * 1.35 : 0;
      const rows = clamp(Math.ceil(n * 32 / G.room), 1, 3);
      return [
        Math.min(G.cx - G.R + Math.min(0, G.dx), G.tx - half, G.tx - th),
        G.cy - G.R + Math.min(0, G.dy),
        Math.max(G.cx + G.R + Math.max(0, G.dx), G.tx + half, G.tx + th),
        Math.max(G.cy + G.R + Math.max(0, G.dy), G.ly + rows * 66)
      ];
    },
    report(p) {
      const G = geo(p);
      return { state: ["empty", "filled", "apart", "beside"][Math.round(clamp(p.s, 0, 3))], anchors: { ring: [G.cx, G.cy], percent: [G.tx, G.ty] } };
    }
  };
})();
