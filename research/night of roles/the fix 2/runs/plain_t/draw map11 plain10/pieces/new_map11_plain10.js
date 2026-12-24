KINDS["new_map11_plain10"] = (function(){
  const names = ["first", "second"];
  const N = 40;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const geo = p => {
    const s = clamp(p.s || 0, 0, 1), t = p.t || 0;
    const W = Math.min(p.w * 0.62, p.h * 0.62), H = W * 2 / 3;
    const pw = W * 0.035, bh = W * 0.11, baseH = W * 0.05, knob = W * 0.035;
    const px = p.x - (W + bh) / 2 + bh;
    const total = H * 1.9;
    const top = p.y - (total + baseH + knob) / 2 + knob, bot = top + total;
    const fy = top + H * (0.66 - 0.52 * s);
    const amp = H * (0.025 + 0.075 * s), phase = s * 4.2 + t * 1.8;
    const at = (u, v) => [
      px + u * W * (1 - 0.025 * s),
      fy + v * H + amp * u * Math.sin(u * Math.PI * 2.3 - phase)
    ];
    return { W, H, pw, bh, baseH, knob, px, top, bot, at };
  };
  const band = (c, g, v0, v1) => {
    c.beginPath();
    for (let i = 0; i <= N; i++) { const q = g.at(i / N, v0); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); }
    for (let i = N; i >= 0; i--) { const q = g.at(i / N, v1); c.lineTo(q[0], q[1]); }
    c.closePath();
  };
  const shape = (c, g, pts) => {
    c.beginPath();
    pts.forEach((d, i) => { const q = g.at(d[0], d[1]); if (i) c.lineTo(q[0], q[1]); else c.moveTo(q[0], q[1]); });
    c.closePath();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.lineJoin = "round";
      c.lineCap = "round";
      c.fillStyle = col.paper;
      c.fillRect(g.px - g.pw / 2, g.top, g.pw, g.bot - g.top);
      c.beginPath(); c.arc(g.px, g.top, g.knob, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.roundRect(g.px - g.bh, g.bot, g.bh * 2, g.baseH, g.baseH / 2); c.fill();

      c.fillStyle = "#00209F"; band(c, g, 0, 0.31); c.fill();
      c.fillStyle = "#009543"; band(c, g, 0.69, 1); c.fill();
      c.fillStyle = "#FFFFFF"; band(c, g, 0.3, 0.7); c.fill();

      c.fillStyle = col.ink;
      c.strokeStyle = col.ink;
      shape(c, g, [[0.495, 0.42], [0.505, 0.42], [0.535, 0.48], [0.575, 0.57], [0.635, 0.615], [0.62, 0.655], [0.5, 0.64], [0.38, 0.655], [0.365, 0.615], [0.425, 0.57], [0.465, 0.48]]);
      c.fill();
      c.lineWidth = g.W * 0.014;
      shape(c, g, [[0.5, 0.43], [0.468, 0.39], [0.475, 0.35], [0.5, 0.338], [0.525, 0.35], [0.532, 0.39]]);
      c.stroke();

      c.strokeStyle = col.paper;
      c.lineWidth = 6;
      band(c, g, 0, 1); c.stroke();
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x1 = g.px + g.knob, y0 = g.top - g.knob, y1 = g.bot + g.baseH;
      for (let i = 0; i <= N; i++) {
        const a = g.at(i / N, 0), b = g.at(i / N, 1);
        x1 = Math.max(x1, a[0] + 3);
        y0 = Math.min(y0, a[1] - 3);
        y1 = Math.max(y1, b[1] + 3);
      }
      return [g.px - g.bh, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s || 0, 0, 1))], anchors: { flag: g.at(0.5, 0.5), top: [g.px, g.top] } };
    }
  };
})();