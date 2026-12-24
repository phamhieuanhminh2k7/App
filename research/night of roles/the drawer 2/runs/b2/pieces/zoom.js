KINDS["zoom"] = (function(){
  const names = ["whole", "pin", "near", "distance"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  const mix = (a, b, k) => a + (b - a) * k;
  const geo = (p, s) => {
    const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2;
    const world = (p.places || []).map(q => ({ name: String(q[0]), x: x0 + 120 + clamp(q[1], 0, 1) * (p.w - 240), y: y0 + 170 + clamp(q[2], 0, 1) * (p.h - 290) }));
    const f = world.find(q => q.name === String(p.focus)) || world[0] || { name: "", x: p.x, y: p.y };
    const o = world.find(q => q.name === String(p.other)) || world[1] || f;
    const fit = Math.min((p.w / 2 - 150) / Math.max(1, Math.abs(o.x - f.x)), (p.h / 2 - 170) / Math.max(1, Math.abs(o.y - f.y)));
    const near = 2.4, far = Math.min(near, fit);
    const a = ease(s - 1), b = ease(s - 2);
    const Z = mix(mix(1, near, a), far, b);
    const camX = mix(p.x, f.x, a), camY = mix(p.y, f.y, a);
    const at = q => ({ name: q.name, x: p.x + (q.x - camX) * Z, y: p.y + (q.y - camY) * Z });
    return { x0, y0, x1: x0 + p.w, y1: y0 + p.h, Z, camX, camY, pts: world.map(at), f: at(f), o: at(o) };
  };
  const hit = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  function place(x, y, w, h, B, used) {
    let best = null, score = Infinity;
    for (const e of [0, 30, 70, 130, 200, 280]) {
      const dx = w / 2 + 40 + e, dy = h / 2 + 34 + e;
      for (const d of [[0, dy], [dx, 0], [-dx, 0], [0, -dy], [dx * 0.8, dy], [-dx * 0.8, dy], [dx * 0.8, -dy], [-dx * 0.8, -dy]]) {
        const cx = clamp(x + d[0], B[0] + w / 2, B[2] - w / 2), cy = clamp(y + d[1], B[1] + h / 2, B[3] - h / 2);
        const r = [cx - w / 2 - 4, cy - h / 2 - 4, cx + w / 2 + 4, cy + h / 2 + 4], s = used.reduce((t, u) => t + hit(r, u), 0);
        if (s < score) { score = s; best = { cx, cy, dx: cx - x, dy: cy - y, r }; }
        if (!s) return best;
      }
    }
    used.push(best.r);
    return best;
  }
  function layout(g, widths, B, extra) {
    const used = g.pts.map(q => [q.x - 26, q.y - 26, q.x + 26, q.y + 26]).concat(extra);
    used.push([g.f.x - 48, g.f.y - 132, g.f.x + 48, g.f.y]);
    return g.pts.map((q, i) => { const l = place(q.x, q.y, widths[i], 62, B, used); used.push(l.r); return l; });
  }
  return {
    draw(c, p) {
      const s = clamp(p.s, 0, 3), g = geo(p, s), col = p.col, t = p.t || 0;
      const B = [g.x0 + 10, g.y0 + 10, g.x1 - 10, g.y1 - 10];
      c.save();
      c.beginPath(); c.roundRect(g.x0, g.y0, p.w, p.h, 36); c.clip();
      c.fillStyle = "#4f93c4"; c.fillRect(g.x0, g.y0, p.w, p.h);
      c.save();
      c.translate(p.x, p.y); c.scale(g.Z, g.Z); c.translate(-g.camX, -g.camY);
      c.beginPath();
      for (let i = 0; i <= 96; i++) {
        const a = i / 96 * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), w = 1 + 0.015 * Math.sin(a * 7) + 0.008 * Math.sin(a * 17);
        const x = p.x + Math.sign(ca) * Math.pow(Math.abs(ca), 0.3) * (p.w / 2 - 30) * w, y = p.y + Math.sign(sa) * Math.pow(Math.abs(sa), 0.3) * (p.h / 2 - 30) * w;
        i ? c.lineTo(x, y) : c.moveTo(x, y);
      }
      c.closePath();
      c.strokeStyle = "#e8d9a8"; c.lineWidth = 16; c.stroke(); c.fillStyle = "#a9c983"; c.fill();
      c.clip(); c.fillStyle = "rgba(60,110,50,0.2)";
      for (let i = 0; i < 24; i++) { c.beginPath(); c.ellipse(g.x0 + p.w * ((i * 0.618) % 1), g.y0 + p.h * ((i * 0.377 + 0.11) % 1), 44, 22, 0, 0, 7); c.fill(); }
      c.restore();
      const d = ease(s - 2), f = g.f, o = g.o;
      if (d > 0) {
        c.lineCap = "round"; c.setLineDash([26, 22]);
        for (const [w, colr] of [[18, col.paper], [9, col.ink]]) { c.strokeStyle = colr; c.lineWidth = w; c.beginPath(); c.moveTo(f.x, f.y); c.lineTo(mix(f.x, o.x, d), mix(f.y, o.y, d)); c.stroke(); }
        c.setLineDash([]);
      }
      const grow = ease(s - 1);
      for (const q of g.pts) {
        const r = q.name === f.name ? mix(18, 36, grow) : 18;
        c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, r, 0, 7); c.fill();
        c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, r * 0.4, 0, 7); c.fill();
      }
      const k = clamp(s, 0, 1);
      if (k > 0) {
        const drop = (1 - k * k) * 260, y = f.y - drop - (k >= 1 ? 3 + 3 * Math.sin(t * 3) : 0);
        c.globalAlpha = clamp(k * 4, 0, 1);
        c.fillStyle = col.accent; c.strokeStyle = col.ink; c.lineWidth = 5;
        c.beginPath(); c.moveTo(f.x, y); c.bezierCurveTo(f.x - 12, y - 40, f.x - 46, y - 56, f.x - 46, y - 84);
        c.arc(f.x, y - 84, 46, Math.PI, Math.PI * 2);
        c.bezierCurveTo(f.x + 46, y - 56, f.x + 12, y - 40, f.x, y); c.closePath(); c.fill(); c.stroke();
        c.fillStyle = col.paper; c.beginPath(); c.arc(f.x, y - 84, 18, 0, 7); c.fill();
        c.globalAlpha = 1;
      }
      c.textAlign = "center"; c.textBaseline = "middle"; c.font = "bold 46px Arial";
      const widths = g.pts.map(q => Math.min(c.measureText(q.name).width, 300) + 28);
      const g0 = geo(p, 0), g3 = geo(p, 3);
      const text = String(p.distance == null ? "" : p.distance), dw = Math.min(c.measureText(text).width, 320) + 36;
      const mx = (g3.f.x + g3.o.x) / 2, my = (g3.f.y + g3.o.y) / 2;
      const taken = g3.pts.map(q => [q.x - 26, q.y - 26, q.x + 26, q.y + 26]);
      taken.push([g3.f.x - 48, g3.f.y - 132, g3.f.x + 48, g3.f.y + 36]);
      const dl = place(mx, my, dw, 70, B, taken);
      const l0 = layout(g0, widths, B, []), l3 = layout(g3, widths, B, [dl.r]);
      g.pts.forEach((q, i) => {
        const inside = Math.min(q.x - g.x0, g.x1 - q.x, q.y - g.y0, g.y1 - q.y);
        const alpha = clamp(inside / 50, 0, 1);
        if (!alpha) return;
        const w = widths[i];
        const cx = clamp(q.x + mix(l0[i].dx, l3[i].dx, d), B[0] + w / 2, B[2] - w / 2), cy = clamp(q.y + mix(l0[i].dy, l3[i].dy, d), B[1] + 31, B[3] - 31);
        c.globalAlpha = alpha;
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(cx - w / 2, cy - 31, w, 62, 14); c.fill();
        c.fillStyle = col.ink; c.fillText(q.name, cx, cy + 2, 300);
      });
      const show = ease((s - 2.5) * 2);
      if (show > 0 && text) {
        c.globalAlpha = show;
        c.fillStyle = col.ink; c.beginPath(); c.roundRect(dl.cx - dw / 2, dl.cy - 35, dw, 70, 35); c.fill();
        c.fillStyle = col.paper; c.fillText(text, dl.cx, dl.cy + 2, 320);
      }
      c.restore();
    },
    box(p) { const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2; return [x0, y0, x0 + p.w, y0 + p.h]; },
    report(p) {
      const s = clamp(p.s, 0, 3), anchors = {};
      for (const q of geo(p, s).pts) anchors[q.name] = [q.x, q.y];
      return { state: names[Math.round(s)], anchors };
    }
  };
})();
