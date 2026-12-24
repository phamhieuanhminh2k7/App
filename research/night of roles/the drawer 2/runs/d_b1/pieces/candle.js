KINDS["candle"] = (function(){
  const names = ["new", "lit", "half", "stub", "out"];
  const cl = (v, a, b) => Math.max(a, Math.min(b, v));
  const at = (s, v) => { s = cl(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const geo = p => {
    const k = Math.min(p.w / 960, p.h / 1100), h = at(p.s, [620, 620, 310, 100, 100]);
    return { k, h, top: 320 - h, f: at(p.s, [0, 1, 1, 0.6, 0]), pool: at(p.s, [0, 0, 130, 240, 240]), drip: at(p.s, [0, 0, 1, 1, 1]), smoke: cl(p.s - 3, 0, 1) };
  };
  const tag = (p, k) => {
    const text = String(p.label || ""), max = p.w * 0.84;
    let size = Math.max(40, Math.round(76 * k));
    size = Math.max(40, Math.min(size, Math.floor(max / Math.max(1, text.length * 0.62))));
    const w = Math.min(max, text.length * size * 0.62);
    return { text, size, max, w: w + size, h: size * 1.5, y: Math.min(p.y + 470 * k, p.y + p.h / 2 - size * 0.8) };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      c.save();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      const oval = (x, y, rx, ry, fill) => { c.fillStyle = fill; c.beginPath(); c.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); c.fill(); };
      const fy = g.top - 45;
      if (g.f > 0) {
        const R = 145 * g.f * (1 + 0.03 * Math.sin(t * 9));
        const gr = c.createRadialGradient(0, fy - 40 * g.f, 5, 0, fy - 40 * g.f, R);
        gr.addColorStop(0, "rgba(255,200,80,0.65)"); gr.addColorStop(1, "rgba(255,200,80,0)");
        oval(0, fy - 40 * g.f, R, R, gr);
      }
      oval(0, 372, 270, 34, "rgba(0,0,0,0.25)");
      oval(0, 340, 290, 62, col.third);
      oval(0, 327, 262, 47, "rgba(0,0,0,0.18)");
      if (g.pool > 0) oval(0, 325, Math.max(85, g.pool), 16 + g.pool * 0.11, col.paper);
      c.fillStyle = col.paper; c.fillRect(-85, g.top, 170, g.h);
      oval(0, 320, 85, 22, col.paper);
      c.fillStyle = "rgba(0,0,0,0.14)"; c.fillRect(40, g.top, 45, g.h);
      oval(0, g.top, 85, 22, col.paper);
      oval(0, g.top, 62, 13, "rgba(0,0,0,0.14)");
      if (g.drip > 0) {
        [[-70, 0.75, 30], [-22, 0.4, 24], [58, 0.6, 28]].forEach(d => {
          const len = Math.min(g.h - 5, d[1] * 260) * g.drip, w = d[2] * Math.min(1, g.drip * 2);
          c.strokeStyle = col.paper; c.lineWidth = w; c.lineCap = "round";
          c.beginPath(); c.moveTo(d[0], g.top + 14); c.lineTo(d[0], g.top + 14 + len); c.stroke();
          oval(d[0], g.top + 14 + len, w * 0.65, w * 0.75, col.paper);
        });
      }
      c.strokeStyle = "#2b211c"; c.lineWidth = 9; c.lineCap = "round";
      c.beginPath(); c.moveTo(0, g.top); c.quadraticCurveTo(-2, g.top - 24, 8, g.top - 40); c.stroke();
      if (g.f > 0) {
        const sway = 8 * Math.sin(t * 7) + 4 * Math.sin(t * 13);
        const flame = (s, fill) => {
          const b = g.top - 26, H = 140 * s, W = 46 * s;
          c.fillStyle = fill; c.beginPath(); c.moveTo(sway * s, b - H);
          c.bezierCurveTo(W * 0.4, b - H * 0.65, W * 1.3, b, 0, b);
          c.bezierCurveTo(-W * 1.3, b, -W * 0.4, b - H * 0.65, sway * s, b - H); c.fill();
        };
        flame(g.f, col.accent); flame(g.f * 0.55, "#fff3b0");
      }
      if (g.smoke > 0) {
        c.globalAlpha = g.smoke * 0.8; c.strokeStyle = col.paper; c.lineWidth = 14; c.beginPath();
        for (let i = 0; i <= 40; i++) {
          const u = i / 40, x = 8 + Math.sin(u * 10 - t * 2) * 55 * u, y = g.top - 45 - u * 330 * g.smoke;
          if (i) c.lineTo(x, y); else c.moveTo(x, y);
        }
        c.stroke();
      }
      c.restore();
      const l = tag(p, g.k);
      if (l.text) {
        c.save();
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 18); c.fill();
        c.fillStyle = col.ink; c.font = "bold " + l.size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(l.text, p.x, l.y, l.max);
        c.restore();
      }
    },
    box(p) {
      const g = geo(p), l = tag(p, g.k), half = Math.max(290 * g.k, l.text ? l.w / 2 : 0);
      let top = g.top - 45;
      if (g.f > 0) top = Math.min(top, g.top - 85 - 40 * 0 - 145 * g.f, g.top - 26 - 140 * g.f);
      if (g.smoke > 0) top = Math.min(top, g.top - 52 - 330 * g.smoke);
      return [p.x - half, p.y + top * g.k, p.x + half, l.text ? l.y + l.h / 2 : p.y + 406 * g.k];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(cl(p.s, 0, 4))], anchors: { wick: [p.x, p.y + (g.top - 40) * g.k], dish: [p.x, p.y + 340 * g.k] } };
    }
  };
})();
