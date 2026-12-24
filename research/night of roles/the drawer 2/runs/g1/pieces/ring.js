KINDS["ring"] = (function(){
  const names = ["empty", "filled", "apart", "beside"];
  const cl = v => Math.max(0, Math.min(1, v));
  const ease = t => t * t * (3 - 2 * t);
  const lerp = (a, b, t) => a + (b - a) * t;
  const rgb = h => { let s = String(h).replace("#", ""); if (s.length === 3) s = s.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(",") + ")"; };
  const lum = h => { const a = rgb(h); return a[0] * 0.3 + a[1] * 0.59 + a[2] * 0.11; };
  const fore = col => Math.abs(lum(col.ink) - lum(col.ground)) > Math.abs(lum(col.paper) - lum(col.ground)) ? col.ink : col.paper;
  const font = s => "bold " + s + "px Arial";
  const geo = p => {
    const t = ease(cl(p.s - 2)), L = p.x - p.w / 2, T = p.y - p.h / 2;
    const R0 = Math.min(p.w * 0.36, (p.h - 250) / 2.6), R1 = Math.min(R0, p.w * 0.17, p.h * 0.2);
    const R = lerp(R0, R1, t), cx = lerp(p.x, p.x - p.w * 0.27, t), cy = lerp(T + R0 * 1.3 + 6, p.y, t);
    const pct = Math.max(0, Math.min(100, Number(p.percent) || 0));
    return { t, L, T, R0, R, cx, cy, pct, fill: ease(cl(p.s)), apart: ease(cl(p.s - 1)) };
  };
  const wrap = (c, text, room) => {
    const lines = [];
    let cur = "";
    for (const word of text.split(/\s+/)) {
      const t = cur ? cur + " " + word : word;
      if (c.measureText(t).width <= room) { cur = t; continue; }
      if (cur) lines.push(cur);
      cur = "";
      for (const ch of word) {
        if (c.measureText(cur + ch).width > room && cur) { lines.push(cur); cur = ch; } else cur += ch;
      }
    }
    if (cur) lines.push(cur);
    return lines;
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = fore(col), R = g.R, th = R * 0.3;
      const a0 = -Math.PI / 2, sweep = Math.PI * 2 * g.pct / 100 * g.fill, a1 = a0 + sweep;
      const pale = mix(col.ground, fg, 0.18);
      const arc = (x, y, from, to, colour) => { c.strokeStyle = colour; c.lineWidth = th; c.beginPath(); c.arc(x, y, R, from, to); c.stroke(); };
      c.save();
      c.lineCap = "butt";
      arc(g.cx, g.cy, a1, a0 + Math.PI * 2, pale);
      if (sweep > 0.001) {
        c.globalAlpha = 1 - g.apart;
        arc(g.cx, g.cy, a0, a1, pale);
        c.globalAlpha = 1;
        const mid = a0 + Math.PI * g.pct / 100;
        const d = R * 0.13 * g.apart * (1 + 0.06 * Math.sin((p.t || 0) * 2));
        arc(g.cx + Math.cos(mid) * d, g.cy + Math.sin(mid) * d, a0, a1, col.accent);
      }
      c.textAlign = "center"; c.textBaseline = "middle"; c.fillStyle = fg;
      const rx = p.x + p.w * 0.23, room = p.w * 0.5;
      const full = Math.round(g.pct) + "%";
      c.font = font(200);
      const fullW = c.measureText(full).width;
      const inside = Math.max(40, Math.min(200, 200 * g.R0 * 1.4 / fullW));
      const huge = Math.max(40, Math.min(p.h * 0.25, 200 * room / fullW));
      const size = lerp(inside, huge, g.t * g.t);
      const px = lerp(g.cx, rx, g.t), py = lerp(g.cy, p.y - 70, g.t);
      if (g.fill > 0.001) {
        c.globalAlpha = cl(g.fill * 4);
        c.font = font(size);
        c.fillText(Math.round(g.pct * g.fill) + "%", px, py);
        c.globalAlpha = 1;
      }
      let ls = 62, lines;
      const text = String(p.label || "");
      for (;;) {
        c.font = font(ls);
        lines = wrap(c, text, room);
        if (lines.length <= 3 || ls <= 40) break;
        ls -= 2;
      }
      const lx = lerp(p.x, rx, g.t);
      const ly = lerp(g.T + g.R0 * 2.6 + 30 + ls / 2, p.y - 70 + huge / 2 + 30 + ls / 2, g.t);
      lines.forEach((line, i) => c.fillText(line, lx, ly + i * (ls + 8)));
      c.restore();
    },
    box(p) {
      const g = geo(p), out = g.R * 1.15, pull = g.R * 0.14 * g.apart;
      const ly = g.T + g.R0 * 2.6 + 30;
      const bottom = lerp(ly + 140, p.y + Math.min(p.h * 0.25, p.w * 0.22) / 2 + 180, g.t);
      return [Math.max(p.x - p.w / 2, g.cx - out - pull), g.cy - out - pull, lerp(g.cx + out + pull, p.x + p.w * 0.48, g.t), Math.min(p.y + p.h / 2, Math.max(bottom, g.cy + out + pull))];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(Math.max(0, Math.min(3, p.s)))], anchors: { centre: [g.cx, g.cy], top: [g.cx, g.cy - g.R * 1.15] } };
    }
  };
})();
