KINDS["candle"] = (function(){
  const names = ["new", "lit", "half", "stub", "out"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const key = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  function geo(p) {
    const u = Math.min(p.w / 960, p.h / 1100), s = p.s;
    const h = key(s, [560, 560, 290, 90, 90]), top = 300 - h;
    const fs = Math.max(64, 40 / u), label = String(p.label || "");
    const pw = Math.min(900, Math.max(220, label.length * fs * 0.62 + 70));
    return { u, h, top, fs, label, pw,
      flame: key(s, [0, 1, 1, 0.6, 0]), pool: key(s, [0, 85, 150, 265, 265]),
      drip: key(s, [0, 0, 1, 1, 1]), smoke: key(s, [0, 0, 0, 0, 1]) };
  }
  const ell = (c, x, y, rx, ry, f) => { c.fillStyle = f; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fill(); };
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, top = g.top;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      if (g.flame > 0.001) {
        const r = 195 * Math.sqrt(g.flame), gy = top - 90;
        c.save(); c.globalAlpha *= 0.55 * g.flame;
        const gr = c.createRadialGradient(0, gy, 0, 0, gy, r);
        gr.addColorStop(0, col.accent); gr.addColorStop(1, "rgba(0,0,0,0)");
        ell(c, 0, gy, r, r, gr); c.restore();
      }
      ell(c, 0, 345, 300, 40, "rgba(0,0,0,0.25)");
      ell(c, 0, 320, 300, 55, col.third);
      ell(c, 0, 308, 275, 42, col.second);
      if (g.pool > 0.5) ell(c, 0, 306, g.pool, Math.min(36, g.pool * 0.2), col.paper);
      rr(c, -75, top, 150, g.h + 5, 14, col.paper);
      c.fillStyle = "rgba(0,0,0,0.14)"; c.fillRect(30, top + 8, 45, g.h - 8);
      ell(c, 0, top + 4, 75, 18, col.paper);
      ell(c, 0, top + 5, 55, 11, "rgba(0,0,0,0.12)");
      if (g.drip > 0.001) {
        [[-70, 0.75, 30], [-22, 0.4, 24], [62, 0.6, 32]].forEach(d => {
          const len = Math.max(0, (g.h - 10) * d[1] * g.drip), w = d[2] * Math.min(1, g.drip * 2);
          rr(c, d[0] - w / 2, top + 2, w, len + w, w / 2, col.paper);
          ell(c, d[0], top + len + w / 2, w * 0.65, w * 0.7, col.paper);
        });
      }
      c.strokeStyle = col.ink; c.lineWidth = 9; c.lineCap = "round";
      c.beginPath(); c.moveTo(0, top + 4); c.quadraticCurveTo(-3, top - 14, 6, top - 30); c.stroke();
      if (g.flame > 0.001) {
        const f = g.flame * (1 + 0.05 * Math.sin(t * 11) + 0.03 * Math.sin(t * 17)), lean = 8 * Math.sin(t * 7) * g.flame;
        const shape = (k, colr) => {
          const b = top - 22, H = 150 * f * k, W = 52 * f * k;
          c.fillStyle = colr; c.beginPath(); c.moveTo(lean, b - H);
          c.bezierCurveTo(W * 0.5, b - H * 0.65, W * 1.3, b, 0, b);
          c.bezierCurveTo(-W * 1.3, b, -W * 0.5, b - H * 0.65, lean, b - H); c.fill();
        };
        shape(1, col.accent); shape(0.55, col.paper);
      }
      if (g.smoke > 0.001) {
        c.save(); c.globalAlpha *= 0.7 * g.smoke; c.strokeStyle = col.paper; c.lineWidth = 16;
        c.beginPath();
        for (let i = 0; i <= 30; i++) {
          const k = i / 30, x = 6 + Math.sin(k * 9 - t * 3) * 45 * k, y = top - 34 - k * 330 * g.smoke;
          if (i) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.stroke(); c.restore();
      }
      if (g.label) {
        rr(c, -g.pw / 2, 470 - g.fs * 0.7, g.pw, g.fs * 1.4, 24, col.paper);
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.label, 0, 470, g.pw - 40);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let top = g.top - 34, half = 300;
      if (g.flame > 0.001) { top = Math.min(top, g.top - 90 - 195 * Math.sqrt(g.flame)); }
      if (g.smoke > 0.001) top = Math.min(top, g.top - 42 - 330 * g.smoke);
      if (g.label) half = Math.max(half, g.pw / 2);
      const bottom = g.label ? 470 + g.fs * 0.7 : 385;
      return [p.x - half * g.u, p.y + Math.max(-550, top) * g.u, p.x + half * g.u, p.y + bottom * g.u];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 4))], anchors: { top: [p.x, p.y + (g.top - 30) * g.u], base: [p.x, p.y + 320 * g.u] } };
    }
  };
})();
