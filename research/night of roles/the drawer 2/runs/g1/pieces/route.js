KINDS["route"] = (function(){
  const names = ["land", "named", "route", "arrived"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const points = p => (p.places || []).map(q => ({ name: String(q[0]), x: p.x - p.w / 2 + 130 + q[1] * (p.w - 260), y: p.y - p.h / 2 + 140 + q[2] * (p.h - 280) }));
  const font = s => "bold " + s + "px Arial";
  function labels(c, p, pts) {
    const S = [p.x - p.w / 2 + 8, p.y - p.h / 2 + 8, p.x + p.w / 2 - 8, p.y + p.h / 2 - 8];
    const used = pts.map(q => [q.x - 24, q.y - 24, q.x + 24, q.y + 24]);
    const last = pts[pts.length - 1];
    if (last) used.push([last.x - 58, last.y - 92, last.x + 58, last.y - 12]);
    return pts.map(q => {
      c.font = font(46);
      const tw = Math.min(c.measureText(q.name).width, p.w * 0.45), w = tw + 28, h = 62;
      let best = null, score = Infinity;
      [0, 34, 74].forEach((g, n) => {
        const r = 30 + g;
        [[r, -h / 2], [-r - w, -h / 2], [-w / 2, r], [-w / 2, -r - h], [r - 10, r - 12], [-r - w + 10, r - 12], [r - 10, -r - h + 12], [-r - w + 10, -r - h + 12]].forEach((o, i) => {
          const x = clamp(q.x + o[0], S[0], S[2] - w), y = clamp(q.y + o[1], S[1], S[3] - h), b = [x, y, x + w, y + h];
          let v = n * 60 + i + Math.hypot(x - q.x - o[0], y - q.y - o[1]) * 3;
          used.forEach(u => { v += over(b, u); });
          if (v < score) { score = v; best = b; }
        });
      });
      used.push(best);
      return { box: best, tw };
    });
  }
  function along(pts, f) {
    let total = 0;
    const len = pts.slice(1).map((q, i) => { const l = Math.hypot(q.x - pts[i].x, q.y - pts[i].y); total += l; return l; });
    let left = total * f;
    const path = [pts[0]];
    let dir = 1;
    for (let i = 0; i < len.length; i++) {
      const a = pts[i], b = pts[i + 1];
      if (Math.abs(b.x - a.x) > 1) dir = b.x > a.x ? 1 : -1;
      if (left <= len[i]) {
        const k = len[i] ? left / len[i] : 0, end = { x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k };
        path.push(end);
        return { path, end, dir };
      }
      left -= len[i];
      path.push(b);
    }
    return { path, end: path[path.length - 1], dir };
  }
  function truck(c, col, x, y, dir, k, bob) {
    c.save();
    c.globalAlpha = k;
    c.translate(x, y - 20 + bob);
    c.scale(dir * (0.6 + 0.4 * k), 0.6 + 0.4 * k);
    c.fillStyle = col.second; c.strokeStyle = col.ink; c.lineWidth = 5; c.lineJoin = "round";
    c.beginPath(); c.roundRect(-52, -62, 66, 48, 8); c.fill(); c.stroke();
    c.beginPath(); c.roundRect(14, -48, 38, 34, [6, 18, 6, 4]); c.fill(); c.stroke();
    c.fillStyle = col.paper; c.fillRect(24, -41, 18, 13);
    [-30, 30].forEach(wx => {
      c.fillStyle = col.ink; c.beginPath(); c.arc(wx, -10, 13, 0, 7); c.fill();
      c.fillStyle = col.paper; c.beginPath(); c.arc(wx, -10, 5, 0, 7); c.fill();
    });
    c.restore();
  }
  return {
    draw(c, p) {
      const col = p.col, x0 = p.x - p.w / 2, y0 = p.y - p.h / 2, pts = points(p);
      const named = clamp(p.s, 0, 1), route = clamp(p.s - 1, 0, 1), drive = clamp(p.s - 2, 0, 1);
      const land = "#b9d68f";
      c.save();
      c.beginPath(); c.roundRect(x0, y0, p.w, p.h, 40); c.clip();
      c.fillStyle = "#86c3e3"; c.fillRect(x0, y0, p.w, p.h);
      c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 5; c.lineCap = "round";
      for (let i = 0; i < 14; i++) {
        const wx = x0 + (i % 2 ? p.w - 45 : 20), wy = y0 + 50 + Math.floor(i / 2) * (p.h - 100) / 6 + Math.sin((p.t || 0) * 1.5 + i) * 4;
        c.beginPath(); c.moveTo(wx, wy); c.quadraticCurveTo(wx + 12, wy - 10, wx + 25, wy); c.stroke();
      }
      PARTS.land(c, x0 + 35, y0 + 35, x0 + p.w - 35, y0 + p.h - 35, land);
      c.fillStyle = land;
      pts.forEach(q => { c.beginPath(); c.arc(q.x, q.y, 55, 0, 7); c.fill(); });
      if (route > 0 && pts.length > 1) {
        const a = along(pts, route);
        c.lineCap = "round"; c.lineJoin = "round";
        [[26, col.paper], [16, col.accent]].forEach(st => {
          c.lineWidth = st[0]; c.strokeStyle = st[1]; c.beginPath();
          a.path.forEach((q, i) => i ? c.lineTo(q.x, q.y) : c.moveTo(q.x, q.y));
          c.stroke();
        });
      }
      pts.forEach(q => {
        c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, 22, 0, 7); c.fill();
        c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, 14, 0, 7); c.fill();
      });
      if (drive > 0 && pts.length) {
        const a = along(pts, drive);
        truck(c, col, a.end.x, a.end.y, a.dir, clamp(drive / 0.12, 0, 1), Math.sin((p.t || 0) * 6) * 1.5);
      }
      if (named > 0) {
        const L = labels(c, p, pts);
        c.globalAlpha = named;
        c.textAlign = "center"; c.textBaseline = "middle";
        pts.forEach((q, i) => {
          const b = L[i].box, dy = (1 - named) * 16;
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(b[0], b[1] + dy, b[2] - b[0], b[3] - b[1], 16); c.fill();
          c.font = font(46); c.fillStyle = col.ink;
          c.fillText(q.name, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2 + dy + 2, L[i].tw);
        });
      }
      c.restore();
    },
    box(p) { return [p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2]; },
    report(p) {
      const anchors = {};
      points(p).forEach(q => { anchors[q.name] = [q.x, q.y]; });
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
