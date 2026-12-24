KINDS["reefmap"] = (function(){
  const names = ["reef", "places", "route", "back"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const font = s => "bold " + s + "px Arial";
  function fit(c, text, maxW, maxH, size) {
    for (let s = size; ; s -= 2) {
      s = Math.max(s, 40);
      c.font = font(s);
      const lines = [];
      let ok = true;
      for (const word of String(text).split(/\s+/).filter(Boolean)) {
        const t = lines.length ? lines[lines.length - 1] + " " + word : word;
        if (lines.length && c.measureText(t).width <= maxW) lines[lines.length - 1] = t;
        else lines.push(word);
        if (c.measureText(word).width > maxW) ok = false;
      }
      if (s === 40 || (ok && lines.length * s * 1.15 <= maxH)) return { s, lines };
    }
  }
  function geo(p) {
    const at = (fx, fy) => [p.x + p.w * fx, p.y + p.h * fy];
    return { at, boat: at(0, 0.27), spots: [at(-0.26, -0.04), at(0, -0.24), at(0.26, -0.04)] };
  }
  function label(c, p, text, x, y, maxW, maxH, side) {
    const f = fit(c, text, maxW - 36, maxH - 24, 52);
    c.font = font(f.s);
    const lh = f.s * 1.15, h = f.lines.length * lh + 24;
    const w = Math.max(...f.lines.map(l => c.measureText(l).width), 0) + 36;
    const top = side < 0 ? y - h : side > 0 ? y : y - h / 2;
    c.fillStyle = p.col.paper;
    c.beginPath(); c.roundRect(x - w / 2, top, w, h, 20); c.fill();
    c.fillStyle = p.col.ink;
    c.textAlign = "center";
    c.textBaseline = "middle";
    f.lines.forEach((l, i) => c.fillText(l, x, top + 12 + lh * (i + 0.5)));
  }
  function blob(c, cx, cy, rx, ry, k) {
    const r = [1, 0.9, 0.96, 0.86, 0.94, 0.88, 1, 0.9, 0.95, 0.87, 0.93, 0.89, 1, 0.91, 0.96, 0.88];
    const n = r.length;
    const pts = [];
    for (let i = 0; i <= 96; i++) {
      const u = i / 96 * n, j = Math.floor(u) % n, t = u - Math.floor(u);
      const m = r[j] + (r[(j + 1) % n] - r[j]) * t, a = i / 96 * Math.PI * 2;
      pts.push([cx + Math.cos(a) * rx * m * k, cy + Math.sin(a) * ry * m * k]);
    }
    c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    c.closePath();
  }
  function dots(c, pts, dist) {
    let next = 0, done = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]);
      while (next <= done + d && next <= dist) {
        const k = (next - done) / d;
        c.beginPath(); c.arc(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, 10, 0, 7); c.fill();
        next += 34;
      }
      done += d;
    }
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 3);
      const cx = p.x, cy = p.y - p.h * 0.09, rx = p.w * 0.49, ry = p.h * 0.40;
      c.save();
      c.fillStyle = col.second;
      c.save(); c.globalAlpha *= 0.45; blob(c, cx, cy, rx, ry, 1); c.fill(); c.restore();
      c.save(); c.globalAlpha *= 0.6; blob(c, cx, cy, rx, ry, 0.72); c.fill(); c.restore();
      c.strokeStyle = col.paper;
      c.lineWidth = 5;
      for (let i = 0; i < 14; i++) {
        const a = i * 2.4, m = 0.25 + (i % 5) * 0.12;
        c.beginPath();
        c.arc(cx + Math.cos(a) * rx * m, cy + Math.sin(a) * ry * m, 14 + (i % 3) * 7, Math.PI, Math.PI * 1.8);
        c.stroke();
      }
      const path = [g.boat, g.spots[0], g.spots[1], g.spots[2], g.boat];
      const len = i => Math.hypot(path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1]);
      const out = len(0) + len(1) + len(2);
      if (s > 1) {
        c.fillStyle = col.accent;
        dots(c, path, out * clamp(s - 1, 0, 1) + len(3) * clamp(s - 2, 0, 1));
      }
      const b = g.boat, bob = Math.sin((p.t || 0) * 2) * 4, u = Math.min(p.w / 960, p.h / 1100);
      c.save();
      c.translate(b[0], b[1] + bob);
      c.scale(u, u);
      c.fillStyle = col.paper;
      c.beginPath();
      c.moveTo(-100, -20);
      c.quadraticCurveTo(30, -70, 110, 0);
      c.quadraticCurveTo(30, 70, -100, 20);
      c.closePath(); c.fill();
      c.fillStyle = col.accent;
      c.beginPath(); c.roundRect(-55, -20, 75, 40, 10); c.fill();
      c.restore();
      const back = clamp(s - 2, 0, 1);
      if (back > 0) {
        c.save();
        c.globalAlpha *= back;
        c.strokeStyle = col.accent;
        c.lineWidth = 12;
        c.beginPath(); c.arc(b[0], b[1], u * (130 + 60 * (1 - back)), 0, 7); c.stroke();
        c.restore();
      }
      label(c, p, p.boat, p.x, p.y + p.h * 0.42, p.w * 0.9, p.h * 0.14, 0);
      const show = clamp(s, 0, 1);
      if (show > 0) {
        g.spots.forEach((q, i) => {
          c.save();
          c.globalAlpha *= clamp(show * 2 - i * 0.4, 0, 1);
          c.fillStyle = col.accent;
          c.strokeStyle = col.paper;
          c.lineWidth = 6;
          c.beginPath(); c.arc(q[0], q[1], 22, 0, 7); c.fill(); c.stroke();
          const up = i === 1;
          label(c, p, (p.places || [])[i] || "", q[0], q[1] + (up ? -36 : 36), p.w * 0.42, p.h * (up ? 0.21 : 0.22), up ? -1 : 1);
          c.restore();
        });
      }
      c.restore();
    },
    box(p) { return [p.x - p.w * 0.49, p.y - p.h * 0.49, p.x + p.w * 0.49, p.y + p.h * 0.49]; },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: { boat: g.boat, first: g.spots[0], second: g.spots[1], third: g.spots[2] } };
    }
  };
})();
