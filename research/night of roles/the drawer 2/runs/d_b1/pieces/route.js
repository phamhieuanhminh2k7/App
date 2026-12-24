KINDS["route"] = (function(){
  const names = ["land", "named", "route", "arrived"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t * t * (3 - 2 * t);
  const hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  const rect = p => [p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2];
  const points = p => (p.places || []).map(q => ({ name: String(q[0]), x: p.x + p.w * 0.76 * (clamp(q[1], 0, 1) - 0.5), y: p.y + p.h * 0.76 * (clamp(q[2], 0, 1) - 0.5) }));
  function layout(c, p, pts) {
    const R = rect(p), used = pts.map(q => [q.x - 24, q.y - 24, q.x + 24, q.y + 24]);
    const last = pts[pts.length - 1];
    if (last) used.push([last.x - 70, last.y - 90, last.x + 70, last.y + 10]);
    let size = pts.length > 7 ? 40 : 50;
    return pts.map(q => {
      c.font = "bold " + size + "px Arial";
      const w = Math.min(c.measureText(q.name).width, p.w * 0.36) + 28, h = size + 18;
      let best = null, bestScore = 1e9;
      for (let ring = 0; ring < 6 && bestScore > 0; ring++) {
        const d = 30 + ring * 36;
        const cand = [[d, -h / 2], [-d - w, -h / 2], [-w / 2, d], [-w / 2, -d - h], [d, d * 0.6], [-d - w, d * 0.6], [d, -d - h * 0.6], [-d - w, -d - h * 0.6]];
        for (const k of cand) {
          const x = clamp(q.x + k[0], R[0] + 8, R[2] - 8 - w), y = clamp(q.y + k[1], R[1] + 8, R[3] - 8 - h);
          const b = [x, y, x + w, y + h], score = used.filter(u => hit(u, b)).length;
          if (score < bestScore) { bestScore = score; best = b; }
          if (!score) break;
        }
      }
      used.push(best);
      return { b: best, size };
    });
  }
  function land(c, p, grow) {
    const a = p.w * 0.46 + grow, b = p.h * 0.46 + grow;
    c.beginPath();
    for (let i = 0; i <= 120; i++) {
      const t = i / 120 * Math.PI * 2, cs = Math.cos(t), sn = Math.sin(t);
      const wob = 1 + 0.018 * Math.sin(t * 5 + 1) + 0.012 * Math.sin(t * 11 + 2);
      const x = p.x + a * Math.sign(cs) * Math.pow(Math.abs(cs), 0.35) * wob, y = p.y + b * Math.sign(sn) * Math.pow(Math.abs(sn), 0.35) * wob;
      i ? c.lineTo(x, y) : c.moveTo(x, y);
    }
    c.closePath();
  }
  function along(pts, f) {
    const L = [];
    let total = 0;
    for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y); L.push(d); total += d; }
    let left = total * f;
    const path = [pts[0]];
    let dir = 1;
    for (let i = 0; i < L.length; i++) {
      const A = pts[i], B = pts[i + 1];
      if (Math.abs(B.x - A.x) > 1) dir = B.x > A.x ? 1 : -1;
      if (left >= L[i]) { path.push(B); left -= L[i]; continue; }
      const k = L[i] ? left / L[i] : 0;
      path.push({ x: A.x + (B.x - A.x) * k, y: A.y + (B.y - A.y) * k });
      break;
    }
    return { path, end: path[path.length - 1], dir };
  }
  return {
    draw(c, p) {
      const col = p.col, s = clamp(p.s, 0, 3), R = rect(p), pts = points(p), t = p.t || 0;
      c.save();
      c.beginPath(); c.roundRect(R[0], R[1], p.w, p.h, 36); c.clip();
      c.fillStyle = "#4f93c4"; c.fillRect(R[0], R[1], p.w, p.h);
      c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 5; c.lineCap = "round"; c.lineJoin = "round";
      for (let i = 0; i < 12; i++) {
        const x = R[0] + p.w * ((i % 6) + 0.5) / 6 + 6 * Math.sin(t + i), y = i < 6 ? R[1] + 18 : R[3] - 18;
        c.beginPath(); c.moveTo(x - 22, y); c.quadraticCurveTo(x - 11, y - 10, x, y); c.quadraticCurveTo(x + 11, y + 10, x + 22, y); c.stroke();
      }
      land(c, p, 10); c.fillStyle = "#e8d9a8"; c.fill();
      land(c, p, -4); c.fillStyle = "#a9c98a"; c.fill();
      const f = ease(clamp(s - 1, 0, 1));
      if (f > 0 && pts.length > 1) {
        const a = along(pts, f).path;
        for (const st of [[30, col.paper], [18, col.accent]]) {
          c.lineWidth = st[0]; c.strokeStyle = st[1]; c.beginPath();
          a.forEach((q, i) => i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y));
          c.stroke();
        }
      }
      for (const q of pts) {
        c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, 20, 0, 7); c.fill();
        c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, 9, 0, 7); c.fill();
      }
      const u = clamp(s - 2, 0, 1);
      if (u > 0 && pts.length) {
        const m = along(pts, ease(clamp((u - 0.1) / 0.9, 0, 1))), k = clamp(u / 0.15, 0, 1);
        c.save();
        c.globalAlpha = k; c.translate(m.end.x, m.end.y - 4 + (u < 1 ? 2 * Math.sin(u * 60) : 0)); c.scale(m.dir * (0.6 + 0.4 * k), 0.6 + 0.4 * k);
        c.lineWidth = 5; c.strokeStyle = col.ink;
        c.fillStyle = col.second; c.beginPath(); c.roundRect(-60, -76, 76, 58, 8); c.fill(); c.stroke();
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(16, -60, 44, 42, [6, 20, 6, 6]); c.fill(); c.stroke();
        c.fillStyle = col.paper; c.fillRect(28, -52, 22, 16);
        for (const x of [-34, 36]) {
          c.fillStyle = col.ink; c.beginPath(); c.arc(x, -14, 15, 0, 7); c.fill();
          c.fillStyle = col.paper; c.beginPath(); c.arc(x, -14, 5, 0, 7); c.fill();
        }
        c.restore();
      }
      const n = clamp(s, 0, 1);
      if (n > 0) {
        const L = layout(c, p, pts);
        c.textAlign = "center"; c.textBaseline = "middle"; c.globalAlpha = n;
        pts.forEach((q, i) => {
          const b = L[i].b;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(b[0], b[1], b[2] - b[0], b[3] - b[1], 14); c.fill();
          c.fillStyle = col.ink; c.font = "bold " + L[i].size + "px Arial";
          c.fillText(q.name, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + 2, b[2] - b[0] - 24);
        });
      }
      c.restore();
    },
    box(p) { return rect(p); },
    report(p) {
      const anchors = {};
      for (const q of points(p)) anchors[q.name] = [q.x, q.y];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
