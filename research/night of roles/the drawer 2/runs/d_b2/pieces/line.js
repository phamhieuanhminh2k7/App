KINDS["line"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const geo = p => {
    const pts = (p.points || []).map(a => [Number(a[0]), Number(a[1])]).sort((a, b) => a[0] - b[0]);
    if (!pts.length) pts.push([0, 0]);
    const last = pts[pts.length - 1], v = last[1];
    const text = (v < 0 ? "-" : "") + String(p.unit || "") + Math.abs(v).toLocaleString("en-US", { maximumFractionDigits: 2 });
    const tw = Math.min(p.w * 0.3, text.length * 40);
    const left = p.x - p.w / 2, top = p.y - p.h / 2, axis = left + 30, floor = top + p.h - 100;
    const x0 = axis + 50, x1 = left + p.w - Math.max(70, tw + 55);
    const lo = Math.min(0, ...pts.map(q => q[1])), hi = Math.max(0, ...pts.map(q => q[1]));
    const ya = pts[0][0], yb = last[0];
    const X = y => x0 + (yb > ya ? (y - ya) / (yb - ya) : 1) * (x1 - x0);
    const Y = val => floor - (val - lo) / ((hi - lo) || 1) * (floor - top - 120);
    const s = clamp(p.s, 0, 3);
    const year = s < 1 ? lerp(ya, (ya + yb) / 2, ease(s)) : lerp((ya + yb) / 2, yb, ease(s - 1));
    const path = [[X(ya), Y(pts[0][1])]];
    for (let i = 1; i < pts.length && s > 0; i++) {
      const a = pts[i - 1], b = pts[i];
      if (b[0] <= year) path.push([X(b[0]), Y(b[1])]);
      else {
        const f = clamp((year - a[0]) / ((b[0] - a[0]) || 1), 0, 1);
        path.push([X(year), Y(lerp(a[1], b[1], f))]);
        break;
      }
    }
    return { left, top, axis, floor, x0, x1, ya, yb, path, text, tw, end: [X(yb), Y(v)], s };
  };
  return {
    draw(c, p) {
      const G = geo(p), col = p.col;
      c.save();
      c.strokeStyle = col.paper; c.lineWidth = 7; c.lineCap = "round"; c.lineJoin = "round";
      c.beginPath(); c.moveTo(G.axis, G.top + 20); c.lineTo(G.axis, G.floor); c.lineTo(G.left + p.w - 10, G.floor); c.stroke();
      c.beginPath();
      [G.x0, G.x1].forEach(x => { c.moveTo(x, G.floor); c.lineTo(x, G.floor + 14); });
      c.stroke();
      c.fillStyle = col.paper; c.font = "bold 48px Arial"; c.textAlign = "center"; c.textBaseline = "top";
      c.fillText(String(G.ya), G.x0, G.floor + 28);
      c.fillText(String(G.yb), G.x1, G.floor + 28);
      if (G.path.length > 1) {
        c.strokeStyle = col.accent; c.lineWidth = 14;
        c.beginPath();
        G.path.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
        c.stroke();
      }
      const t = clamp(G.s - 2, 0, 1);
      if (t > 0) {
        const fall = ease(t * 1.6);
        c.globalAlpha = clamp(t * 4, 0, 1); c.fillStyle = col.accent;
        c.beginPath(); c.arc(G.end[0], G.end[1] - 90 * (1 - fall), 28 * ease(t * 2), 0, Math.PI * 2); c.fill();
        c.globalAlpha = ease(t * 2 - 1); c.fillStyle = col.paper;
        c.font = "bold 72px Arial"; c.textAlign = "left"; c.textBaseline = "middle";
        c.fillText(G.text, G.end[0] + 42, Math.min(G.end[1], G.floor - 46), G.left + p.w - G.end[0] - 46);
      }
      c.restore();
    },
    box(p) {
      const G = geo(p);
      let y0 = G.top + 16;
      if (G.s > 2) y0 = Math.min(y0, G.end[1] - 120);
      return [G.axis - 4, Math.max(G.top, y0), G.left + p.w - 6, G.floor + 76];
    },
    report(p) {
      const G = geo(p), tip = G.path[G.path.length - 1];
      return { state: ["axes", "half", "full", "marked"][Math.round(G.s)], anchors: { tip: [tip[0], tip[1]], end: G.end } };
    }
  };
})();
