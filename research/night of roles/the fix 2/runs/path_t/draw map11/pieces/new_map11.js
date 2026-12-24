KINDS["new_map11"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const BLUE = "#00209F", WHITE = "#FFFFFF", GREEN = "#009543", BLACK = "#000000";

  const geo = p => {
    const u = Math.min(p.w / 960, p.h / 1100);
    const s = clamp(p.s || 0, 0, 1);
    const px = p.x - 293 * u;
    const top = p.y - 503 * u;
    const bot = top + 1000 * u;
    const W = 640 * u, H = W * 2 / 3;
    const fx = px + 8 * u;
    const fy = top + 40 * u + (1 - s) * 260 * u;
    return { u, s, px, top, bot, W, H, fx, fy };
  };

  return {
    draw(c, p) {
      const g = geo(p), u = g.u, col = p.col;
      const phase = g.s * 4 + (p.t || 0) * 2.2;
      const at = (a, b) => [
        g.fx + a * g.W,
        g.fy + b * g.H + 24 * u * a * Math.sin(a * 7.5 - phase)
      ];
      const move = (a, b) => { const q = at(a, b); c.moveTo(q[0], q[1]); };
      const line = (a, b) => { const q = at(a, b); c.lineTo(q[0], q[1]); };
      const band = (b0, b1) => {
        c.beginPath();
        move(0, b0);
        for (let i = 1; i <= 48; i++) line(i / 48, b0);
        for (let i = 48; i >= 0; i--) line(i / 48, b1);
        c.closePath();
      };
      const shape = pts => {
        c.beginPath();
        move(pts[0][0], pts[0][1]);
        for (let i = 1; i < pts.length; i++) line(pts[i][0], pts[i][1]);
        c.closePath();
      };

      c.save();
      c.lineJoin = "round";
      c.lineCap = "round";

      c.fillStyle = col.paper;
      c.beginPath();
      c.roundRect(g.px - 70 * u, g.bot, 140 * u, 30 * u, 12 * u);
      c.fill();
      c.beginPath();
      c.roundRect(g.px - 9 * u, g.top, 18 * u, g.bot - g.top, 9 * u);
      c.fill();
      c.fillStyle = col.accent;
      c.beginPath();
      c.arc(g.px, g.top, 24 * u, 0, Math.PI * 2);
      c.fill();

      c.fillStyle = WHITE; band(0, 1); c.fill();
      c.fillStyle = BLUE; band(0, 0.3); c.fill();
      c.fillStyle = GREEN; band(0.7, 1); c.fill();

      // mokorotlo hat
      c.fillStyle = BLACK;
      shape([
        [0.5, 0.395], [0.522, 0.43], [0.537, 0.49], [0.557, 0.55], [0.585, 0.59],
        [0.615, 0.615], [0.608, 0.66], [0.56, 0.645], [0.5, 0.64], [0.44, 0.645],
        [0.392, 0.66], [0.385, 0.615], [0.415, 0.59], [0.443, 0.55], [0.463, 0.49],
        [0.478, 0.43]
      ]);
      c.fill();
      c.strokeStyle = BLACK;
      c.lineWidth = 9 * u;
      shape([[0.5, 0.405], [0.473, 0.385], [0.47, 0.355], [0.487, 0.345], [0.5, 0.375],
             [0.513, 0.345], [0.53, 0.355], [0.527, 0.385]]);
      c.stroke();
      shape([[0.5, 0.405], [0.488, 0.34], [0.5, 0.32], [0.512, 0.34]]);
      c.stroke();
      c.strokeStyle = WHITE;
      c.lineWidth = 6 * u;
      c.beginPath();
      move(0.45, 0.565);
      for (let i = 1; i <= 8; i++) line(0.45 + i * 0.0125, i % 2 ? 0.535 : 0.565);
      c.stroke();

      c.strokeStyle = col.paper;
      c.lineWidth = 6 * u;
      band(0, 1);
      c.stroke();

      c.restore();
    },
    box(p) {
      const g = geo(p), u = g.u;
      return [g.px - 70 * u, g.top - 24 * u, g.fx + g.W + 3 * u, g.bot + 30 * u];
    },
    report(p) {
      const g = geo(p);
      return {
        state: g.s < 0.5 ? "first" : "second",
        anchors: { top: [g.px, g.top - 24 * g.u], flag: [g.fx + g.W / 2, g.fy + g.H / 2] }
      };
    }
  };
})();