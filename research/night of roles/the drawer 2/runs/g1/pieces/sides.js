KINDS["sides"] = (function(){
  const names = ["plain", "first", "both", "counted"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const map = p => ({ x0: p.x - p.w / 2 + 10, x1: p.x + p.w / 2 - 10, y0: p.y - p.h / 2 + p.h * 0.23, y1: p.y + p.h / 2 - 10 });
  const points = p => { const m = map(p); return (p.places || []).map(q => ({ name: String(q[0]), side: Number(q[3]), x: m.x0 + (0.08 + 0.84 * q[1]) * (m.x1 - m.x0), y: m.y0 + (0.08 + 0.84 * q[2]) * (m.y1 - m.y0) })); };
  function outline(m) {
    const out = [], cx = (m.x0 + m.x1) / 2, cy = (m.y0 + m.y1) / 2, rx = (m.x1 - m.x0) / 2, ry = (m.y1 - m.y0) / 2;
    for (let i = 0; i < 120; i++) {
      const a = i / 120 * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const k = 0.975 + 0.018 * Math.sin(a * 7 + 1) + 0.007 * Math.sin(a * 17);
      out.push([cx + rx * k * Math.sign(ca) * Math.pow(Math.abs(ca), 0.45), cy + ry * k * Math.sign(sa) * Math.pow(Math.abs(sa), 0.45)]);
    }
    return out;
  }
  function cell(poly, q, pts) {
    pts.forEach(o => {
      if (o === q || (o.x === q.x && o.y === q.y)) return;
      const nx = o.x - q.x, ny = o.y - q.y, mx = (o.x + q.x) / 2, my = (o.y + q.y) / 2;
      const d = v => (v[0] - mx) * nx + (v[1] - my) * ny, out = [];
      poly.forEach((a, i) => {
        const b = poly[(i + 1) % poly.length], da = d(a), db = d(b);
        if (da <= 0) out.push(a);
        if ((da <= 0) !== (db <= 0)) { const k = da / (da - db); out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]); }
      });
      poly = out;
    });
    return poly;
  }
  const trace = (c, poly) => { c.beginPath(); poly.forEach((v, i) => i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1])); c.closePath(); };
  const textOn = hex => {
    const n = parseInt(String(hex).slice(1), 16);
    return 0.299 * (n >> 16 & 255) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255) > 150 ? "#111111" : "#ffffff";
  };
  function fit(c, text, size, room) {
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > room) c.font = "bold " + Math.max(40, Math.floor(size * room / w)) + "px Arial";
  }
  return {
    draw(c, p) {
      const col = p.col, m = map(p), pts = points(p), edge = outline(m);
      const spread = [clamp(p.s, 0, 1), clamp(p.s - 1, 0, 1)], count = clamp(p.s - 2, 0, 1);
      const cells = pts.map(q => cell(edge, q, pts));
      c.save();
      pts.forEach((q, i) => {
        if (cells[i].length < 3) return;
        c.save();
        trace(c, cells[i]);
        c.fillStyle = col.paper; c.fill();
        c.fillStyle = "rgba(120,120,120,0.18)"; c.fill();
        const k = spread[q.side === 1 ? 1 : 0];
        if (k > 0) {
          c.clip();
          const R = Math.max(...cells[i].map(v => Math.hypot(v[0] - q.x, v[1] - q.y)));
          c.fillStyle = q.side === 1 ? col.second : col.accent;
          c.beginPath(); c.arc(q.x, q.y, R * k + 1, 0, 7); c.fill();
        }
        c.restore();
      });
      c.lineJoin = "round"; c.strokeStyle = col.ink; c.lineWidth = 6;
      cells.forEach(poly => { if (poly.length > 2) { trace(c, poly); c.stroke(); } });
      c.textAlign = "center"; c.textBaseline = "middle";
      const used = [];
      pts.forEach(q => {
        fit(c, q.name, 48, p.w * 0.36);
        const tw = Math.min(c.measureText(q.name).width, p.w * 0.36), w = tw + 26, h = 64;
        let best = null, score = Infinity;
        [[0, 0], [0, -70], [0, 70], [-90, 0], [90, 0], [0, -140], [0, 140], [-180, 0], [180, 0]].forEach((o, i) => {
          const x = clamp(q.x + o[0] - w / 2, m.x0, m.x1 - w), y = clamp(q.y + o[1] - h / 2, m.y0, m.y1 - h), b = [x, y, x + w, y + h];
          let v = i;
          used.forEach(u => { v += over(b, u) * 10; });
          if (v < score) { score = v; best = b; }
        });
        used.push(best);
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(best[0], best[1], w, h, 18); c.fill();
        c.fillStyle = col.ink; c.fillText(q.name, best[0] + w / 2, best[1] + h / 2 + 2, tw);
      });
      if (count > 0) {
        const H = p.h * 0.23 - 24, top = p.y - p.h / 2 + 6, W = p.w / 2 - 30;
        const big = Math.floor(Math.min(130, H - 80));
        c.globalAlpha = clamp(count * 4, 0, 1);
        [0, 1].forEach(side => {
          const cx = p.x + (side ? 1 : -1) * p.w / 4, y = top + (1 - clamp(count * 3, 0, 1)) * 14;
          const colour = side ? col.second : col.accent, total = pts.filter(q => q.side === side).length;
          const label = String((p.sideNames || [])[side] || "");
          c.fillStyle = colour; c.beginPath(); c.roundRect(cx - W / 2, y, W, H, 28); c.fill();
          c.fillStyle = textOn(colour);
          c.font = "bold " + Math.max(60, big) + "px Arial";
          c.fillText(String(Math.round(total * count)), cx, y + (H - 58) / 2 + 6);
          fit(c, label, 50, W - 30);
          c.fillText(label, cx, y + H - 36, W - 30);
        });
      }
      c.restore();
    },
    box(p) { const m = map(p); return [m.x0, p.s > 2 ? p.y - p.h / 2 + 6 : m.y0, m.x1, m.y1]; },
    report(p) {
      const anchors = {};
      points(p).forEach(q => { anchors[q.name] = [q.x, q.y]; });
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors };
    }
  };
})();
