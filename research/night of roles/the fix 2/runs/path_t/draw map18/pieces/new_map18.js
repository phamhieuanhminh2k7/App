KINDS["new_map18"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => v * v * (3 - 2 * v);
  const geo = p => ({ u: Math.min(p.w / 940, p.h / 880), s: clamp(p.s || 0, 0, 1) });
  const BASE = 380, LINE = 8;

  function mountain(c, col, fill, x0, x1, px, py) {
    c.beginPath();
    c.moveTo(x0, BASE); c.lineTo(px, py); c.lineTo(x1, BASE); c.closePath();
    c.fillStyle = fill; c.fill();
    // snow cap, its corners lie on the two slopes
    const k = 0.27;
    const lx = px + (x0 - px) * k, rx = px + (x1 - px) * k, y = py + (BASE - py) * k;
    c.beginPath();
    c.moveTo(px, py); c.lineTo(rx, y);
    c.lineTo(px + (rx - px) * 0.45, y - 28);
    c.lineTo(px, y + 14);
    c.lineTo(px + (lx - px) * 0.5, y - 26);
    c.lineTo(lx, y); c.closePath();
    c.fillStyle = col.paper; c.fill();
    c.beginPath();
    c.moveTo(x0, BASE); c.lineTo(px, py); c.lineTo(x1, BASE); c.closePath();
    c.strokeStyle = col.paper; c.lineWidth = LINE; c.lineJoin = "round"; c.stroke();
  }

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, m = ease(g.s);
      const cx = -240 + 250 * m, cy = -300;
      c.save();
      c.translate(p.x, p.y);
      c.scale(g.u, g.u);

      mountain(c, col, col.third, -450, 110, -180, -130);
      mountain(c, col, col.third, -80, 450, 215, -100);
      mountain(c, col, col.second, -300, 330, 15, -200);

      // rain: streaks reach further down as the cloud arrives
      const grow = clamp((g.s - 0.2) / 0.8, 0, 1);
      if (grow > 0) {
        const top = cy + 105, span = 360 * grow, len = 48 * grow;
        const t = p.t || 0;
        c.save();
        c.globalAlpha *= Math.min(1, grow * 2);
        c.strokeStyle = col.accent; c.lineWidth = 13; c.lineCap = "round";
        for (let i = 0; i < 7; i++) {
          for (let j = 0; j < 3; j++) {
            const f = (j / 3 + i * 0.37 + t * 0.8) % 1;
            const x = cx - 140 + i * 48, y = top + f * span;
            c.beginPath(); c.moveTo(x, y); c.lineTo(x - len * 0.2, y + len); c.stroke();
          }
        }
        c.restore();
      }

      // cloud
      c.fillStyle = col.paper;
      c.beginPath();
      [[-120, 20, 70], [-30, -30, 100], [80, -10, 85], [150, 35, 55]].forEach(q => {
        c.moveTo(cx + q[0] + q[2], cy + q[1]);
        c.arc(cx + q[0], cy + q[1], q[2], 0, Math.PI * 2);
      });
      c.rect(cx - 120, cy + 20, 270, 70);
      c.fill();
      c.restore();
    },
    box(p) {
      const u = geo(p).u, edge = 450 + LINE / 2;
      return [p.x - edge * u, p.y - 430 * u, p.x + edge * u, p.y + (BASE + LINE / 2) * u];
    },
    report(p) {
      const g = geo(p);
      return {
        state: g.s < 0.5 ? "first" : "second",
        anchors: { peak: [p.x + 15 * g.u, p.y - 200 * g.u] }
      };
    }
  };
})();