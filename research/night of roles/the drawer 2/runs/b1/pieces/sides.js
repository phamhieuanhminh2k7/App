KINDS["sides"] = (function(){
  const names = ["plain", "first", "both", "counted"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t * t * (3 - 2 * t);
  const hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  function geo(p) {
    const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2, top = Math.min(270, p.h * 0.27);
    return { x0, y0, top, mx: x0 + 10, my: y0 + top, mw: p.w - 20, mh: p.h - top - 10 };
  }
  const points = (p, g) => (p.places || []).map(q => ({ name: String(q[0]), side: q[3] ? 1 : 0, x: g.mx + g.mw * (0.08 + 0.84 * clamp(q[1], 0, 1)), y: g.my + g.mh * (0.08 + 0.84 * clamp(q[2], 0, 1)) }));
  function outline(g) {
    const out = [], n = 48;
    for (let i = 0; i < n; i++) {
      const t = i / n * Math.PI * 2, cs = Math.cos(t), sn = Math.sin(t);
      out.push([g.mx + g.mw / 2 + g.mw / 2 * Math.sign(cs) * Math.pow(Math.abs(cs), 0.4), g.my + g.mh / 2 + g.mh / 2 * Math.sign(sn) * Math.pow(Math.abs(sn), 0.4)]);
    }
    return out;
  }
  function clipHalf(poly, a, b) {
    const nx = b.x - a.x, ny = b.y - a.y, mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    const d = q => (q[0] - mx) * nx + (q[1] - my) * ny, out = [];
    for (let i = 0; i < poly.length; i++) {
      const P = poly[i], Q = poly[(i + 1) % poly.length], dp = d(P), dq = d(Q);
      if (dp <= 0) out.push(P);
      if ((dp <= 0) !== (dq <= 0)) { const k = dp / (dp - dq); out.push([P[0] + (Q[0] - P[0]) * k, P[1] + (Q[1] - P[1]) * k]); }
    }
    return out;
  }
  const trace = (c, poly) => { c.beginPath(); poly.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); };
  return {
    draw(c, p) {
      const col = p.col, s = clamp(p.s, 0, 3), g = geo(p), pts = points(p, g), base = outline(g);
      c.save();
      c.lineJoin = "round";
      const cells = pts.map((a, i) => pts.reduce((poly, b, j) => i === j ? poly : clipHalf(poly, a, b), base));
      cells.forEach((cell, i) => {
        if (!cell.length) return;
        const q = pts[i], f = ease(clamp(s - q.side, 0, 1));
        c.save();
        trace(c, cell); c.fillStyle = col.paper; c.fill(); c.clip();
        if (f > 0) {
          const r = Math.max(...cell.map(v => Math.hypot(v[0] - q.x, v[1] - q.y))) + 2;
          c.fillStyle = q.side ? col.second : col.accent; c.beginPath(); c.arc(q.x, q.y, r * f, 0, 7); c.fill();
        }
        c.restore();
      });
      c.strokeStyle = col.ink; c.lineWidth = 6;
      for (const cell of cells) if (cell.length) { trace(c, cell); c.stroke(); }
      c.textAlign = "center"; c.textBaseline = "middle";
      const used = [], size = pts.length > 8 ? 40 : 48;
      for (const q of pts) {
        c.font = "bold " + size + "px Arial";
        const w = Math.min(c.measureText(q.name).width, g.mw * 0.3) + 24, h = size + 16;
        let best = null, score = 1e9;
        for (const k of [[0, 0], [0, -1], [0, 1], [-0.6, 0], [0.6, 0], [0, -2], [0, 2], [-1, -1], [1, 1], [1, -1], [-1, 1], [0, -3], [0, 3]]) {
          const cx = clamp(q.x + k[0] * w, g.mx + w / 2, g.mx + g.mw - w / 2), cy = clamp(q.y + k[1] * (h + 4), g.my + h / 2, g.my + g.mh - h / 2);
          const b = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], n = used.filter(u => hit(u, b)).length;
          if (n < score) { score = n; best = b; }
          if (!n) break;
        }
        used.push(best);
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(best[0], best[1], w, h, 14); c.fill();
        c.fillStyle = col.ink; c.fillText(q.name, best[0] + w / 2, best[1] + h / 2 + 2, w - 20);
      }
      const u = clamp(s - 2, 0, 1);
      if (u > 0) {
        c.globalAlpha = clamp(u * 3, 0, 1);
        const cw = p.w / 2 - 20, ch = g.top - 24, rise = (1 - ease(u)) * 12;
        for (let side = 0; side < 2; side++) {
          const x = g.x0 + 10 + side * (p.w / 2), cx = x + cw / 2, n = pts.filter(q => q.side === side).length;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(x, g.y0 + 4, cw, ch, 24); c.fill();
          c.fillStyle = side ? col.second : col.accent; c.beginPath(); c.roundRect(x, g.y0 + 4, cw, 20, [24, 24, 0, 0]); c.fill();
          c.fillStyle = col.ink;
          c.font = "bold " + Math.floor(Math.min(150, ch * 0.6)) + "px Arial";
          c.fillText(String(Math.round(n * ease(u))), cx, g.y0 + 24 + ch * 0.34 + rise);
          c.font = "bold 44px Arial";
          c.fillText(String((p.sideNames || [])[side] || ""), cx, g.y0 + ch - 34 + rise, cw - 30);
        }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [g.mx - 3, p.s > 2 ? g.y0 + 4 : g.my - 3, g.mx + g.mw + 3, g.my + g.mh + 3];
    },
    report(p) {
      const anchors = {};
      for (const q of points(p, geo(p))) anchors[q.name] = [q.x, q.y];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
