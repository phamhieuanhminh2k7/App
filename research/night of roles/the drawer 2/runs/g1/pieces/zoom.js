KINDS["zoom"] = (function(){
  const names = ["whole", "pin", "near", "distance"];
  const NEAR = 2.6;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const ease = t => t * t * (3 - 2 * t);
  const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const font = s => "bold " + s + "px Arial";
  const world = p => (p.places || []).map(q => ({ name: String(q[0]), x: p.x - p.w / 2 + 130 + q[1] * (p.w - 260), y: p.y - p.h / 2 + 150 + q[2] * (p.h - 300) }));
  function scene(p) {
    const pts = world(p);
    const f = pts.find(q => q.name === String(p.focus)) || pts[0] || { x: p.x, y: p.y, name: "" };
    const o = pts.find(q => q.name === String(p.other)) || pts[1] || f;
    const far = Math.min(NEAR, (p.w / 2 - 150) / Math.max(1, Math.abs(o.x - f.x)), (p.h / 2 - 170) / Math.max(1, Math.abs(o.y - f.y)));
    return { pts, f, o, far };
  }
  function view(p, sc) {
    const t = ease(clamp(p.s - 1, 0, 1)), d = ease(clamp((p.s - 2) * 2, 0, 1));
    return { z: mix(mix(1, NEAR, t), sc.far, d), lx: mix(p.x, sc.f.x, t), ly: mix(p.y, sc.f.y, t), t, d };
  }
  const project = (p, v, q) => ({ x: p.x + (q.x - v.lx) * v.z, y: p.y + (q.y - v.ly) * v.z, name: q.name });
  function layout(c, p, sc, v, pinSize, withDistance) {
    const S = [p.x - p.w / 2 + 10, p.y - p.h / 2 + 10, p.x + p.w / 2 - 10, p.y + p.h / 2 - 10];
    const at = sc.pts.map(q => project(p, v, q));
    const used = at.map(q => [q.x - 26, q.y - 26, q.x + 26, q.y + 26]);
    const F = project(p, v, sc.f), O = project(p, v, sc.o);
    if (pinSize) used.push([F.x - 45 * pinSize, F.y - 135 * pinSize, F.x + 45 * pinSize, F.y]);
    function place(q, w, h, offsets) {
      let best = null, score = Infinity;
      offsets.forEach((o, i) => {
        const x = q.x + o[0], y = q.y + o[1];
        const cx = clamp(x, S[0], S[2] - w), cy = clamp(y, S[1], S[3] - h), b = [cx, cy, cx + w, cy + h];
        let val = i * 3 + Math.hypot(cx - x, cy - y) * 3;
        used.forEach(u => { val += over(b, u); });
        if (withDistance) for (let k = 1; k < 20; k++) { const lx = mix(F.x, O.x, k / 20), ly = mix(F.y, O.y, k / 20); val += over(b, [lx - 10, ly - 10, lx + 10, ly + 10]); }
        if (val < score) { score = val; best = b; }
      });
      used.push(best);
      return { dx: best[0] - q.x, dy: best[1] - q.y, w, h };
    }
    c.font = font(54);
    const dw = Math.min(c.measureText(String(p.distance || "")).width, p.w * 0.5) + 32, dh = 72;
    const mid = { x: (F.x + O.x) / 2, y: (F.y + O.y) / 2 };
    const len = Math.hypot(O.x - F.x, O.y - F.y) || 1, nx = -(O.y - F.y) / len, ny = (O.x - F.x) / len;
    const dist = [];
    [1, -1, 1.8, -1.8, 2.8, -2.8].forEach(k => {
      const reach = Math.abs(nx) * dw / 2 + Math.abs(ny) * dh / 2 + 18;
      dist.push([nx * reach * k - dw / 2, ny * reach * k - dh / 2]);
    });
    const D = withDistance ? place(mid, dw, dh, dist) : null;
    const labels = at.map(q => {
      c.font = font(46);
      const w = Math.min(c.measureText(q.name).width, p.w * 0.42) + 28, h = 62;
      return place(q, w, h, [[-w / 2, 32], [32, -h / 2], [-w - 32, -h / 2], [-w / 2, -h - 32], [24, 24], [-w - 24, 24], [24, -h - 24], [-w - 24, -h - 24], [-w / 2, 90], [-w / 2, -h - 90]]);
    });
    return { labels, D };
  }
  function pill(c, col, q, L, text, size, alpha) {
    const x = q.x + L.dx, y = q.y + L.dy;
    const room = Math.min(x - (q.left), q.right - x - L.w, y - q.top, q.bottom - y - L.h);
    const a = alpha * clamp(room / 24, 0, 1);
    if (a <= 0) return;
    c.save();
    c.globalAlpha = a;
    c.fillStyle = col.paper; c.beginPath(); c.roundRect(x, y, L.w, L.h, 16); c.fill();
    c.fillStyle = col.ink; c.font = font(size); c.textAlign = "center"; c.textBaseline = "middle";
    c.fillText(text, x + L.w / 2, y + L.h / 2 + 2, L.w - 28);
    c.restore();
  }
  return {
    draw(c, p) {
      const col = p.col, x0 = p.x - p.w / 2, y0 = p.y - p.h / 2, sc = scene(p), v = view(p, sc);
      const drop = clamp(p.s, 0, 1), line = clamp((p.s - 2 - 0.4) / 0.6, 0, 1);
      const bounds = { left: x0, right: x0 + p.w, top: y0, bottom: y0 + p.h };
      const at = sc.pts.map(q => Object.assign(project(p, v, q), bounds));
      const F = project(p, v, sc.f), O = project(p, v, sc.o), land = "#b9d68f";
      c.save();
      c.beginPath(); c.roundRect(x0, y0, p.w, p.h, 40); c.clip();
      c.fillStyle = "#86c3e3"; c.fillRect(x0, y0, p.w, p.h);
      c.save();
      c.translate(p.x, p.y); c.scale(v.z, v.z); c.translate(-v.lx, -v.ly);
      PARTS.land(c, x0 + 35, y0 + 35, x0 + p.w - 35, y0 + p.h - 35, land);
      c.fillStyle = land;
      sc.pts.forEach(q => { c.beginPath(); c.arc(q.x, q.y, 55, 0, 7); c.fill(); });
      c.restore();
      if (line > 0) {
        c.strokeStyle = col.ink; c.lineWidth = 12; c.lineCap = "round"; c.setLineDash([28, 26]);
        c.beginPath(); c.moveTo(F.x, F.y); c.lineTo(mix(F.x, O.x, line), mix(F.y, O.y, line)); c.stroke();
        c.setLineDash([]);
      }
      at.forEach(q => {
        const big = q.name === sc.f.name ? 1 + 0.8 * v.t : 1 + 0.2 * v.t;
        c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, 22 * big, 0, 7); c.fill();
        c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, 14 * big, 0, 7); c.fill();
      });
      if (drop > 0) {
        const k = 1 + 0.6 * v.t, fall = (1 - drop * drop) * 260;
        c.save();
        c.globalAlpha = clamp(drop * 4, 0, 1);
        c.fillStyle = "rgba(0,0,0,0.25)"; c.beginPath(); c.ellipse(F.x, F.y + 6, 34 * k * drop, 10 * k * drop, 0, 0, 7); c.fill();
        c.translate(F.x, F.y - fall - 8 + Math.sin((p.t || 0) * 3) * 2 * drop);
        c.scale(k, k);
        c.fillStyle = col.accent; c.strokeStyle = col.paper; c.lineWidth = 6;
        c.beginPath(); c.moveTo(0, 0);
        c.bezierCurveTo(-10, -34, -42, -48, -42, -82);
        c.arc(0, -82, 42, Math.PI, 0);
        c.bezierCurveTo(42, -48, 10, -34, 0, 0);
        c.fill(); c.stroke();
        c.fillStyle = col.paper; c.beginPath(); c.arc(0, -82, 16, 0, 7); c.fill();
        c.restore();
      }
      const A = layout(c, p, sc, { z: 1, lx: p.x, ly: p.y }, 1, false);
      const B = layout(c, p, sc, { z: NEAR, lx: sc.f.x, ly: sc.f.y }, 1.6, false);
      const C = layout(c, p, sc, { z: sc.far, lx: sc.f.x, ly: sc.f.y }, 1.6, true);
      at.forEach((q, i) => {
        const a = A.labels[i], b = B.labels[i], e = C.labels[i];
        const L = { w: a.w, h: a.h, dx: mix(mix(a.dx, b.dx, v.t), e.dx, v.d), dy: mix(mix(a.dy, b.dy, v.t), e.dy, v.d) };
        pill(c, col, q, L, q.name, 46, 1);
      });
      const shown = clamp((line - 0.6) / 0.4, 0, 1);
      if (shown > 0) pill(c, col, Object.assign({ x: (F.x + O.x) / 2, y: (F.y + O.y) / 2 }, bounds), C.D, String(p.distance || ""), 54, shown);
      c.restore();
    },
    box(p) { return [p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2]; },
    report(p) {
      const sc = scene(p), v = view(p, sc), anchors = {};
      sc.pts.forEach(q => { const r = project(p, v, q); anchors[q.name] = [r.x, r.y]; });
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
