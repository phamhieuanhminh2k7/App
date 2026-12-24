KINDS["route"] = (function(){
  const names = ["land", "named", "route", "arrived"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const geo = p => {
    const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2;
    const pts = (p.places || []).map(q => ({ name: String(q[0]), x: x0 + 110 + clamp(q[1], 0, 1) * (p.w - 220), y: y0 + 140 + clamp(q[2], 0, 1) * (p.h - 250) }));
    return { x0, y0, x1: x0 + p.w, y1: y0 + p.h, pts };
  };
  const hit = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  function layout(items, B, obstacles) {
    const used = obstacles.slice();
    return items.map(it => {
      let best = null, score = Infinity;
      for (const e of [0, 30, 70, 120, 180, 250, 330]) {
        const dx = it.w / 2 + 28 + e, dy = it.h / 2 + 24 + e;
        for (const d of [[dx, 0], [-dx, 0], [0, dy], [0, -dy], [dx * 0.8, dy], [-dx * 0.8, dy], [dx * 0.8, -dy], [-dx * 0.8, -dy]]) {
          const cx = clamp(it.x + d[0], B[0] + it.w / 2, B[2] - it.w / 2), cy = clamp(it.y + d[1], B[1] + it.h / 2, B[3] - it.h / 2);
          const r = [cx - it.w / 2 - 4, cy - it.h / 2 - 4, cx + it.w / 2 + 4, cy + it.h / 2 + 4];
          const s = used.reduce((t, u) => t + hit(r, u), 0);
          if (s < score) { score = s; best = { cx, cy, r }; }
          if (s === 0) break;
        }
        if (score === 0) break;
      }
      used.push(best.r);
      return best;
    });
  }
  function coast(c, g) {
    const x0 = g.x0 + 34, y0 = g.y0 + 34, x1 = g.x1 - 34, y1 = g.y1 - 34, n = 12, pts = [];
    const wob = i => 16 * Math.sin(i * 2.3) + 8 * Math.sin(i * 5.1);
    for (let i = 0; i < n; i++) pts.push([x0 + (x1 - x0) * i / n, y0 + wob(i)]);
    for (let i = 0; i < n; i++) pts.push([x1 + wob(i + 12), y0 + (y1 - y0) * i / n]);
    for (let i = 0; i < n; i++) pts.push([x1 - (x1 - x0) * i / n, y1 + wob(i + 24)]);
    for (let i = 0; i < n; i++) pts.push([x0 + wob(i + 36), y1 - (y1 - y0) * i / n]);
    c.beginPath();
    const L = pts.length, mid = i => [(pts[i % L][0] + pts[(i + 1) % L][0]) / 2, (pts[i % L][1] + pts[(i + 1) % L][1]) / 2];
    c.moveTo(...mid(L - 1));
    for (let i = 0; i < L; i++) c.quadraticCurveTo(pts[i][0], pts[i][1], ...mid(i));
    c.closePath();
  }
  function along(pts, f) {
    const len = [];
    let total = 0;
    for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); len.push(l); total += l; }
    let d = clamp(f, 0, 1) * total;
    const path = [pts[0]];
    for (let i = 0; i < len.length; i++) {
      if (d <= len[i]) {
        const k = len[i] ? d / len[i] : 0, a = pts[i], b = pts[i + 1];
        path.push({ x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k });
        return { path, end: path[path.length - 1], dx: b.x - a.x };
      }
      d -= len[i]; path.push(pts[i + 1]);
    }
    const n = pts.length;
    return { path, end: pts[n - 1], dx: n > 1 ? pts[n - 1].x - pts[n - 2].x : 1 };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 3), t = p.t || 0;
      c.save();
      c.beginPath(); c.roundRect(g.x0, g.y0, p.w, p.h, 36); c.clip();
      c.fillStyle = "#4f93c4"; c.fillRect(g.x0, g.y0, p.w, p.h);
      c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 4; c.lineCap = "round";
      for (let i = 0; i < 16; i++) {
        const top = i < 8, x = g.x0 + 40 + (i % 8) * (p.w - 110) / 7 + 6 * Math.sin(t * 1.5 + i), y = top ? g.y0 + 12 : g.y1 - 12;
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 14, y - 7, x + 28, y); c.stroke();
      }
      coast(c, g); c.strokeStyle = "#e8d9a8"; c.lineWidth = 18; c.stroke(); c.fillStyle = "#a9c983"; c.fill();
      c.save(); coast(c, g); c.clip(); c.fillStyle = "rgba(60,110,50,0.18)";
      for (let i = 0; i < 14; i++) { c.beginPath(); c.ellipse(g.x0 + p.w * ((i * 0.618) % 1), g.y0 + p.h * ((i * 0.377 + 0.11) % 1), 62, 30, 0, 0, 7); c.fill(); }
      c.restore();
      const pts = g.pts, n = pts.length, draw = ease(s - 1);
      if (n > 1 && draw > 0) {
        const a = along(pts, draw);
        c.lineJoin = "round";
        const stroke = (w, colr) => { c.strokeStyle = colr; c.lineWidth = w; c.beginPath(); a.path.forEach((q, i) => i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y)); c.stroke(); };
        stroke(26, col.paper); stroke(15, col.accent);
      }
      for (const q of pts) { c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, 18, 0, 7); c.fill(); c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, 7, 0, 7); c.fill(); }
      const tk = clamp((s - 2) / 0.15, 0, 1);
      if (n && tk > 0) {
        const a = along(pts, ease(s - 2)), dir = a.dx < 0 ? -1 : 1;
        c.save(); c.translate(a.end.x, a.end.y - 8 + Math.sin(t * 8) * 1.5); c.scale(dir * tk, tk); c.globalAlpha = tk;
        c.fillStyle = col.second; c.strokeStyle = col.ink; c.lineWidth = 5;
        c.beginPath(); c.roundRect(-56, -66, 70, 52, 8); c.fill(); c.stroke();
        c.beginPath(); c.roundRect(14, -50, 42, 36, [4, 18, 6, 4]); c.fill(); c.stroke();
        c.fillStyle = col.paper; c.fillRect(24, -43, 20, 14);
        for (const x of [-34, 32]) { c.fillStyle = col.ink; c.beginPath(); c.arc(x, -11, 14, 0, 7); c.fill(); c.fillStyle = col.paper; c.beginPath(); c.arc(x, -11, 5, 0, 7); c.fill(); }
        c.restore();
      }
      c.font = "bold 46px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      const items = pts.map(q => ({ x: q.x, y: q.y, w: Math.min(c.measureText(q.name).width, 300) + 28, h: 62 }));
      const obs = pts.map(q => [q.x - 22, q.y - 22, q.x + 22, q.y + 22]);
      if (n) obs.push([pts[n - 1].x - 64, pts[n - 1].y - 80, pts[n - 1].x + 64, pts[n - 1].y + 8]);
      const lab = layout(items, [g.x0 + 10, g.y0 + 10, g.x1 - 10, g.y1 - 10], obs);
      lab.forEach((l, i) => {
        const k = ease(s * 1.4 - 0.4 * i / Math.max(1, n - 1));
        if (k <= 0) return;
        const y = l.cy + (1 - k) * 8;
        c.globalAlpha = k;
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(l.cx - items[i].w / 2, y - 31, items[i].w, 62, 14); c.fill();
        c.fillStyle = col.ink; c.fillText(pts[i].name, l.cx, y + 2, 300);
      });
      c.restore();
    },
    box(p) { const g = geo(p); return [g.x0, g.y0, g.x1, g.y1]; },
    report(p) {
      const anchors = {};
      for (const q of geo(p).pts) anchors[q.name] = [q.x, q.y];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
