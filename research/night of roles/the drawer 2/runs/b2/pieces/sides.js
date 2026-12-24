KINDS["sides"] = (function(){
  const names = ["plain", "first", "both", "counted"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const geo = p => {
    const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2, top = y0 + 240, W = p.w - 20, H = p.h - 250;
    const pts = (p.places || []).map(q => ({ name: String(q[0]), side: q[3] ? 1 : 0, x: x0 + 10 + W * (0.08 + 0.84 * clamp(q[1], 0, 1)), y: top + H * (0.08 + 0.84 * clamp(q[2], 0, 1)) }));
    const land = [];
    for (let i = 0; i < 72; i++) {
      const a = i / 72 * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), w = 0.975 + 0.018 * Math.sin(a * 7) + 0.007 * Math.sin(a * 13 + 1);
      land.push([x0 + 10 + W / 2 + Math.sign(ca) * Math.pow(Math.abs(ca), 0.35) * W / 2 * w, top + H / 2 + Math.sign(sa) * Math.pow(Math.abs(sa), 0.35) * H / 2 * w]);
    }
    return { x0, y0, x1: x0 + p.w, y1: y0 + p.h, top, pts, land };
  };
  function cell(land, pts, i) {
    let poly = land;
    const a = pts[i];
    pts.forEach((b, j) => {
      if (j === i || !poly.length) return;
      const nx = b.x - a.x, ny = b.y - a.y, mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
      const f = q => (q[0] - mx) * nx + (q[1] - my) * ny, out = [];
      poly.forEach((q, k) => {
        const r = poly[(k + 1) % poly.length], fq = f(q), fr = f(r);
        if (fq <= 0) out.push(q);
        if ((fq <= 0) !== (fr <= 0)) { const u = fq / (fq - fr); out.push([q[0] + (r[0] - q[0]) * u, q[1] + (r[1] - q[1]) * u]); }
      });
      poly = out;
    });
    return poly;
  }
  const path = (c, poly) => { c.beginPath(); poly.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.closePath(); };
  const hit = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 3), t = p.t || 0;
      c.save();
      c.beginPath(); c.rect(g.x0, g.y0, p.w, p.h); c.clip();
      c.lineJoin = "round";
      g.pts.forEach((q, i) => {
        const poly = cell(g.land, g.pts, i);
        if (!poly.length) return;
        path(c, poly); c.fillStyle = col.paper; c.fill();
        const k = ease(q.side ? s - 1 : s);
        if (k > 0) {
          const R = Math.max(...poly.map(v => Math.hypot(v[0] - q.x, v[1] - q.y))) + 4;
          c.save(); path(c, poly); c.clip();
          c.fillStyle = q.side ? col.second : col.accent; c.beginPath(); c.arc(q.x, q.y, R * k, 0, 7); c.fill();
          c.restore();
        }
        path(c, poly); c.strokeStyle = col.ink; c.lineWidth = 6; c.stroke();
      });
      c.textAlign = "center"; c.textBaseline = "middle";
      c.font = "bold 46px Arial";
      const used = [];
      for (const q of g.pts) {
        const w = Math.min(c.measureText(q.name).width, 280) + 28;
        let best = null, score = Infinity;
        for (const d of [[0, 0], [0, -70], [0, 70], [-w / 2 - 20, 0], [w / 2 + 20, 0], [0, -140], [0, 140], [-w, -70], [w, 70], [w, -70], [-w, 70]]) {
          const cx = clamp(q.x + d[0], g.x0 + w / 2 + 4, g.x1 - w / 2 - 4), cy = clamp(q.y + d[1], g.top + 34, g.y1 - 34);
          const r = [cx - w / 2 - 4, cy - 35, cx + w / 2 + 4, cy + 35], sc = used.reduce((n, u) => n + hit(r, u), 0);
          if (sc < score) { score = sc; best = { cx, cy, r }; }
          if (!sc) break;
        }
        used.push(best.r);
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(best.cx - w / 2, best.cy - 31, w, 62, 14); c.fill();
        c.fillStyle = col.ink; c.fillText(q.name, best.cx, best.cy + 2, 280);
      }
      const k = ease((s - 2) / 0.5);
      if (k > 0) {
        const cw = Math.min(420, p.w / 2 - 30);
        for (let side = 0; side < 2; side++) {
          const cx = p.x + (side ? 1 : -1) * (cw / 2 + 15), y = g.y0 + 8 + (1 - k) * 30 + Math.sin(t * 2 + side * 2) * 2;
          const total = g.pts.filter(q => q.side === side).length;
          c.globalAlpha = k;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(cx - cw / 2, y, cw, 194, 28); c.fill();
          c.fillStyle = side ? col.second : col.accent; c.beginPath(); c.roundRect(cx - cw / 2 + 20, y + 14, cw - 40, 14, 7); c.fill();
          c.fillStyle = col.ink; c.font = "bold 110px Arial";
          c.fillText(String(Math.round(total * clamp((s - 2) / 0.9, 0, 1))), cx, y + 88);
          c.font = "bold 44px Arial";
          c.fillText(String((p.sideNames || [])[side] || ""), cx, y + 163, cw - 30);
        }
      }
      c.restore();
    },
    box(p) { const g = geo(p); return [g.x0 + 7, p.s > 2 ? g.y0 + 8 : g.top, g.x1 - 7, g.y1 - 7]; },
    report(p) {
      const anchors = {};
      for (const q of geo(p).pts) anchors[q.name] = [q.x, q.y];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
