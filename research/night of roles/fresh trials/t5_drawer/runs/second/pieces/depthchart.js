KINDS["depthchart"] = (function(){
  const names = ["axes", "down", "stop", "surfaced"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const font = s => "bold " + s + "px Arial";
  // each chunk (a number with its unit) stays on one line; it is split into words only if too wide even at 40 px
  function fit(c, chunks, maxW, maxH, size) {
    for (let s = size; ; s -= 2) {
      s = Math.max(s, 40);
      c.font = font(s);
      let parts = chunks.map(t => String(t).trim()).filter(Boolean);
      if (s === 40) parts = parts.flatMap(t => c.measureText(t).width > maxW ? t.split(/\s+/) : [t]);
      const lines = [];
      let ok = true;
      for (const part of parts) {
        const t = lines.length ? lines[lines.length - 1] + " " + part : part;
        if (lines.length && c.measureText(t).width <= maxW) lines[lines.length - 1] = t;
        else lines.push(part);
        if (c.measureText(part).width > maxW) ok = false;
      }
      if (s === 40 || (ok && lines.length * s * 1.15 <= maxH)) return { s, lines };
    }
  }
  function write(c, f, x, y) {
    c.font = font(f.s);
    f.lines.forEach((l, i) => c.fillText(l, x, y + i * f.s * 1.15));
  }
  function geo(p) {
    const L = p.x - p.w / 2 + 20, R = p.x + p.w / 2 - 20;
    const x0 = L + 10, surf = p.y - p.h / 2 + 160, y1 = p.y + p.h / 2 - 20, yb = y1 - 180;
    const X = f => x0 + (R - x0) * f;
    const ratio = clamp((Number(p.stop) || 0) / (Number(p.bottom) || 1), 0.2, 0.6);
    const ys = surf + (yb - surf) * ratio;
    const pts = [[X(0), surf], [X(0.18), yb], [X(0.46), yb], [X(0.58), ys], [X(0.84), ys], [X(0.95), surf]];
    return { L, R, x0, surf, y1, yb, ys, X, pts };
  }
  function trace(c, pts, from, to, t) {
    const len = [];
    let total = 0;
    for (let i = from; i < to; i++) {
      const d = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      len.push(d);
      total += d;
    }
    let left = total * t, end = pts[from];
    for (let i = from; i < to && left > 0; i++) {
      const k = Math.min(1, left / (len[i - from] || 1)), a = pts[i], b = pts[i + 1];
      end = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
      c.lineTo(end[0], end[1]);
      left -= len[i - from];
    }
    return end;
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 3);
      c.save();
      c.lineCap = "round";
      c.lineJoin = "round";
      c.strokeStyle = col.paper;
      c.lineWidth = 6;
      c.beginPath();
      c.moveTo(g.x0, g.surf); c.lineTo(g.x0, g.y1); c.lineTo(g.R, g.y1);
      c.stroke();
      c.strokeStyle = col.second;
      c.lineWidth = 8;
      c.beginPath();
      for (let x = g.x0; x <= g.R; x += 6) {
        const y = g.surf + 5 * Math.sin((x - g.x0) / 24 + (p.t || 0) * 2);
        if (x === g.x0) c.moveTo(x, y); else c.lineTo(x, y);
      }
      c.stroke();
      c.fillStyle = col.paper;
      c.textBaseline = "middle";
      c.textAlign = "left";
      write(c, fit(c, ["0 " + p.unit], (g.R - g.x0) * 0.7, 115, 96), g.x0 + 24, g.surf - 70);
      if (s > 0) {
        const parts = [[0, 1, clamp(s, 0, 1)], [1, 4, clamp(s - 1, 0, 1)], [4, 5, clamp(s - 2, 0, 1)]];
        c.strokeStyle = col.accent;
        c.lineWidth = 14;
        c.beginPath();
        c.moveTo(g.pts[0][0], g.pts[0][1]);
        let end = g.pts[0];
        for (const [a, b, t] of parts) if (t > 0) end = trace(c, g.pts, a, b, t);
        c.stroke();
        c.fillStyle = col.accent;
        c.beginPath(); c.arc(end[0], end[1], 16, 0, 7); c.fill();
      }
      c.fillStyle = col.paper;
      c.textBaseline = "top";
      const a1 = clamp((s - 0.6) / 0.4, 0, 1);
      if (a1 > 0) {
        c.save();
        c.globalAlpha *= a1;
        c.textAlign = "center";
        write(c, fit(c, [p.bottom + " " + p.unit], g.X(0.5) - g.X(0.02), 150, 128), g.X(0.27), g.yb + 34);
        c.restore();
      }
      const a2 = clamp((s - 1.6) / 0.4, 0, 1);
      if (a2 > 0) {
        c.save();
        c.globalAlpha *= a2;
        c.textAlign = "left";
        const x = g.X(0.56);
        write(c, fit(c, [p.minutes + " min", "at " + p.stop + " " + p.unit], g.R - x, g.y1 - g.ys - 60, 112), x, g.ys + 40);
        c.restore();
      }
      const tick = clamp((s - 2.6) / 0.4, 0, 1);
      if (tick > 0) {
        const r = Math.min(52, (g.ys - g.surf) * 0.32), x = g.X(0.71), y = g.ys - r * 0.6 - 24;
        c.globalAlpha *= tick;
        c.strokeStyle = col.paper;
        c.lineWidth = 14;
        c.beginPath();
        c.moveTo(x - r, y); c.lineTo(x - r * 0.3, y + r * 0.6); c.lineTo(x + r, y - r * 0.7);
        c.stroke();
      }
      c.restore();
    },
    box(p) { const g = geo(p); return [g.x0 - (p.s > 0 ? 16 : 3), g.surf - 105, g.R + 4, g.y1 + 4]; },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: { bottom: [g.X(0.32), g.yb], stop: [g.X(0.71), g.ys], surface: g.pts[5] } };
    }
  };
})();
