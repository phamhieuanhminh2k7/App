KINDS["new_map08_plain10"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => v * v * (3 - 2 * v);
  // Lesotho outline in a unit square (-0.5..0.5), north up
  const shape = [[-0.50,0.06],[-0.36,-0.10],[-0.24,-0.22],[-0.08,-0.36],[0.12,-0.46],[0.28,-0.38],[0.46,-0.20],[0.50,-0.04],[0.38,0.10],[0.30,0.28],[0.10,0.34],[-0.06,0.48],[-0.22,0.46],[-0.32,0.28],[-0.44,0.20]];
  const geo = p => {
    const u = Math.min(p.w / 960, p.h / 1100);
    return {
      u,
      X: x => p.x + x * u,
      Y: y => p.y + y * u,
      // water tunnel route, from the highland dam north across the border
      route: [[-40,330],[30,190],[-10,50],[70,-110],[30,-270],[60,-440]]
    };
  };
  // smooth samples along the route
  const samples = r => {
    const out = [];
    for (let i = 0; i < r.length - 1; i++) {
      const a = r[Math.max(i - 1, 0)], b = r[i], d = r[i + 1], e = r[Math.min(i + 2, r.length - 1)];
      for (let k = 0; k < 16; k++) {
        const t = k / 16, t2 = t * t, t3 = t2 * t;
        const f = j => 0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t2 + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t3);
        out.push([f(0), f(1)]);
      }
    }
    out.push(r[r.length - 1]);
    return out;
  };
  const path = (c, pts) => { c.beginPath(); pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); };
  const land = g => shape.map(q => [g.X(q[0] * 700), g.Y(200 + q[1] * 600)]);
  return {
    draw(c, p) {
      const g = geo(p), u = g.u, col = p.col, t = p.t || 0;
      const s = ease(clamp(p.s || 0, 0, 1));
      const all = samples(g.route).map(q => [g.X(q[0]), g.Y(q[1])]);
      const L = land(g);
      c.save();
      c.lineJoin = "round"; c.lineCap = "round";

      // country with a raised shadow
      c.save(); c.translate(0, 22 * u); path(c, L); c.closePath(); c.fillStyle = "rgba(0,0,0,0.35)"; c.fill(); c.restore();
      path(c, L); c.closePath(); c.fillStyle = col.second; c.fill();
      c.strokeStyle = col.paper; c.lineWidth = 10 * u; c.stroke();

      // mountains
      [[-220,230,70],[-140,260,52],[140,190,82],[220,230,56],[110,300,48]].forEach(m => {
        const x = g.X(m[0]), y = g.Y(m[1]), r = m[2] * u;
        path(c, [[x - r, y + r * 0.6], [x, y - r * 0.7], [x + r, y + r * 0.6]]); c.closePath();
        c.fillStyle = col.third; c.fill();
        path(c, [[x - r * 0.34, y - r * 0.26], [x, y - r * 0.7], [x + r * 0.34, y - r * 0.26], [x, y - r * 0.12]]); c.closePath();
        c.fillStyle = col.paper; c.fill();
      });

      // reservoir with ripples
      const dx = all[0][0], dy = all[0][1];
      c.fillStyle = col.paper; c.beginPath(); c.ellipse(dx, dy, 90 * u, 52 * u, 0, 0, 7); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 5 * u;
      for (let i = 0; i < 3; i++) {
        const k = (t * 0.6 + i / 3) % 1;
        c.save(); c.globalAlpha *= 1 - k;
        c.beginPath(); c.ellipse(dx, dy, (20 + 62 * k) * u, (10 + 36 * k) * u, 0, 0, 7); c.stroke();
        c.restore();
      }

      // dashed tunnel, whole route visible from the start
      c.save();
      c.strokeStyle = col.paper; c.lineWidth = 14 * u; c.setLineDash([22 * u, 30 * u]);
      path(c, all); c.stroke();
      c.restore();

      // red arrow growing north
      const n = all.length - 1;
      const f = (0.22 + 0.78 * s) * n;
      const i = Math.min(Math.floor(f), n - 1), k = f - i;
      const tip = [all[i][0] + (all[i + 1][0] - all[i][0]) * k, all[i][1] + (all[i + 1][1] - all[i][1]) * k];
      const body = all.slice(0, i + 1).concat([tip]);
      c.strokeStyle = col.paper; c.lineWidth = 66 * u; path(c, body); c.stroke();
      c.strokeStyle = col.accent; c.lineWidth = 46 * u; path(c, body); c.stroke();

      // water pulses running up the arrow
      c.save();
      c.strokeStyle = col.paper; c.lineWidth = 14 * u;
      c.setLineDash([26 * u, 64 * u]); c.lineDashOffset = -((t * 150) % 90) * u;
      path(c, body); c.stroke();
      c.restore();

      // arrow head
      const j = Math.max(i - 3, 0);
      const ang = Math.atan2(tip[1] - all[j][1], tip[0] - all[j][0]);
      const R = (1 + 0.05 * Math.sin(t * 5)) * u;
      c.save(); c.translate(tip[0], tip[1]); c.rotate(ang);
      path(c, [[90 * R, 0], [-30 * R, -74 * R], [-8 * R, 0], [-30 * R, 74 * R]]); c.closePath();
      c.strokeStyle = col.paper; c.lineWidth = 20 * u; c.stroke();
      c.fillStyle = col.accent; c.fill();
      c.restore();
      c.restore();
    },
    box(p) {
      const g = geo(p);
      // left and right: country; top: arrow head at full reach; bottom: country shadow
      const s = ease(clamp(p.s || 0, 0, 1));
      const all = samples(g.route);
      const tip = all[Math.round((0.22 + 0.78 * s) * (all.length - 1))];
      const top = Math.min(-445, tip[1] - 100);
      return [g.X(-355), g.Y(top), g.X(355), g.Y(510)];
    },
    report(p) {
      const g = geo(p);
      return { state: (p.s || 0) < 0.5 ? "first" : "second", anchors: { dam: [g.X(-40), g.Y(330)], north: [g.X(60), g.Y(-440)] } };
    }
  };
})();