KINDS["zoom"] = (function(){
  const names = ["whole", "pin", "near", "distance"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t * t * (3 - 2 * t);
  const mix = (a, b, t) => a + (b - a) * t;
  const hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
  const pad = b => [b[0] - 18, b[1] - 18, b[2] + 18, b[3] + 18];
  const rect = p => [p.x - p.w / 2, p.y - p.h / 2, p.x + p.w / 2, p.y + p.h / 2];
  const places = p => (p.places || []).map(q => ({ name: String(q[0]), x: p.x + p.w * 0.72 * (clamp(q[1], 0, 1) - 0.5), y: p.y + p.h * 0.72 * (clamp(q[2], 0, 1) - 0.5) }));
  function view(p) {
    const pts = places(p), s = clamp(p.s, 0, 3);
    const F = pts.find(q => q.name === String(p.focus)) || pts[0] || { x: p.x, y: p.y, name: "" };
    const O = pts.find(q => q.name === String(p.other)) || F;
    const near = 2.5, far = Math.min(near, (p.w / 2 - 150) / Math.max(1, Math.abs(O.x - F.x)), (p.h / 2 - 150) / Math.max(1, Math.abs(O.y - F.y)));
    const a = ease(clamp(s - 1, 0, 1)), b = ease(clamp(s - 2, 0, 1));
    const z = s <= 2 ? mix(1, near, a) : mix(near, far, b), cx = mix(p.x, F.x, a), cy = mix(p.y, F.y, a);
    const map = q => ({ name: q.name, x: p.x + (q.x - cx) * z, y: p.y + (q.y - cy) * z });
    return { s, pts, F, O, z, cx, cy, a, b, map };
  }
  const pick = (cands, used, R, w, h) => {
    let best = null, score = 1e9;
    for (const k of cands) {
      const x = clamp(k[0], R[0] + 8, R[2] - 8 - w), y = clamp(k[1], R[1] + 8, R[3] - 8 - h);
      const box = [x, y, x + w, y + h], n = used.filter(u => hit(u, box)).length;
      if (n < score) { score = n; best = box; }
      if (!n) break;
    }
    return best;
  };
  const around = (x, y, w, h, below) => {
    const out = [];
    for (let i = 0; i < 6; i++) {
      const d = 34 + i * 44;
      const u = [x - w / 2, y + d], r = [x + d, y - h / 2], l = [x - d - w, y - h / 2], t = [x - w / 2, y - d - h];
      out.push(...(below ? [u, r, l, t] : [r, l, u, t]), [x + d, y + d], [x - d - w, y + d], [x + d, y - d - h], [x - d - w, y - d - h]);
    }
    return out;
  };
  function choose(c, p, V) {
    const R = rect(p), F = V.F, used = V.pts.map(q => [q.x - 22, q.y - 22, q.x + 22, q.y + 22]);
    used.push([F.x - 45, F.y - 120, F.x + 45, F.y]);
    const order = V.pts.slice().sort((m, n) => (n === F ? 2 : n === V.O ? 1 : 0) - (m === F ? 2 : m === V.O ? 1 : 0));
    return order.map(q => {
      c.font = "bold 46px Arial";
      const w = Math.min(c.measureText(q.name).width, p.w * 0.34) + 26, h = 62;
      const b = pick(around(q.x, q.y, w, h, q === F), used, R, w, h);
      used.push(pad(b));
      return { q, w, h, dx: b[0] - q.x, dy: b[1] - q.y };
    });
  }
  return {
    draw(c, p) {
      const col = p.col, R = rect(p), V = view(p), s = V.s, t = p.t || 0;
      c.save();
      c.beginPath(); c.roundRect(R[0], R[1], p.w, p.h, 36); c.clip();
      c.fillStyle = "#4f93c4"; c.fillRect(R[0], R[1], p.w, p.h);
      c.save();
      c.translate(p.x, p.y); c.scale(V.z, V.z); c.translate(-V.cx, -V.cy);
      const blob = grow => {
        c.beginPath();
        for (let i = 0; i <= 120; i++) {
          const a = i / 120 * Math.PI * 2, cs = Math.cos(a), sn = Math.sin(a), wob = 1 + 0.02 * Math.sin(a * 5 + 1) + 0.012 * Math.sin(a * 13);
          const x = p.x + (p.w * 0.46 + grow) * Math.sign(cs) * Math.pow(Math.abs(cs), 0.4) * wob, y = p.y + (p.h * 0.46 + grow) * Math.sign(sn) * Math.pow(Math.abs(sn), 0.4) * wob;
          i ? c.lineTo(x, y) : c.moveTo(x, y);
        }
        c.closePath();
      };
      blob(10); c.fillStyle = "#e8d9a8"; c.fill();
      blob(-3); c.fillStyle = "#a9c98a"; c.fill();
      c.fillStyle = "#8db872";
      for (let i = 0; i < 28; i++) {
        const x = p.x + p.w * 0.4 * Math.sin(i * 12.9), y = p.y + p.h * 0.4 * Math.sin(i * 7.3 + 2);
        c.beginPath(); c.arc(x, y, 9, 0, 7); c.arc(x + 12, y + 4, 7, 0, 7); c.fill();
      }
      c.restore();
      const F = V.map(V.F), O = V.map(V.O), grow = 1 + V.a * 0.8;
      const line = ease(clamp(V.b / 0.75, 0, 1));
      c.lineCap = "round";
      if (line > 0) {
        c.setLineDash([24, 22]);
        for (const st of [[18, col.paper], [9, col.ink]]) {
          c.strokeStyle = st[1]; c.lineWidth = st[0]; c.beginPath(); c.moveTo(F.x, F.y); c.lineTo(mix(F.x, O.x, line), mix(F.y, O.y, line)); c.stroke();
        }
        c.setLineDash([]);
      }
      for (const q0 of V.pts) {
        const q = V.map(q0), r = 18 * (q0 === V.F ? grow : 1);
        c.fillStyle = col.ink; c.beginPath(); c.arc(q.x, q.y, r, 0, 7); c.fill();
        c.fillStyle = col.paper; c.beginPath(); c.arc(q.x, q.y, r * 0.45, 0, 7); c.fill();
      }
      const drop = clamp(s, 0, 1);
      if (drop > 0) {
        const y = F.y - (1 - drop * drop) * 260 - (drop === 1 ? 3 + 3 * Math.sin(t * 3) : 0);
        c.save();
        c.globalAlpha = clamp(drop * 3, 0, 1); c.translate(F.x, y); c.scale(grow * 0.8, grow * 0.8);
        c.fillStyle = col.accent; c.strokeStyle = col.ink; c.lineWidth = 5;
        c.beginPath(); c.moveTo(0, -8); c.bezierCurveTo(-8, -40, -42, -55, -42, -92); c.arc(0, -92, 42, Math.PI, 0); c.bezierCurveTo(42, -55, 8, -40, 0, -8); c.fill(); c.stroke();
        c.fillStyle = col.paper; c.beginPath(); c.arc(0, -92, 16, 0, 7); c.fill();
        c.restore();
      }
      const L = choose(c, p, V), shown = [];
      const pill = (box, text, alpha, fill, ink, size) => {
        if (alpha <= 0) return;
        c.globalAlpha = alpha;
        c.fillStyle = fill; c.beginPath(); c.roundRect(box[0], box[1], box[2] - box[0], box[3] - box[1], 14); c.fill();
        c.fillStyle = ink; c.font = "bold " + size + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(text, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2 + 2, box[2] - box[0] - 20);
        c.globalAlpha = 1;
      };
      const inside = b => clamp(Math.min(b[0] - R[0], b[1] - R[1], R[2] - b[2], R[3] - b[3]) / 8, 0, 1);
      const gap = (a, b) => clamp(Math.max(a[0] - b[2], b[0] - a[2], a[1] - b[3], b[1] - a[3]) / 16, 0, 1);
      const boxes = L.map(l => {
        const q = V.map(l.q), extra = l.q === V.F ? (grow - 1) * 24 : 0;
        let x = q.x + l.dx, y = q.y + l.dy + (l.dy > 0 ? extra : 0);
        if (l.q === V.F || l.q === V.O) { x = clamp(x, R[0] + 8, R[2] - 8 - l.w); y = clamp(y, R[1] + 8, R[3] - 8 - l.h); }
        return [x, y, x + l.w, y + l.h];
      });
      let dist = null;
      const text = String(p.distance || "");
      if (V.b > 0) {
        c.font = "bold 58px Arial";
        const w = Math.min(c.measureText(text).width, p.w * 0.5) + 36, h = 80;
        const end = V.map(V.O), dx = end.x - F.x, dy = end.y - F.y, len = Math.hypot(dx, dy) || 1, nx = -dy / len, ny = dx / len;
        const cands = [];
        for (const off of [0, 80, -80, 150, -150, 230, -230]) for (const k of [0.5, 0.38, 0.62]) cands.push([F.x + dx * k + nx * off - w / 2, F.y + dy * k + ny * off - h / 2]);
        const used = [[F.x - 45 * grow, F.y - 115 * grow, F.x + 45 * grow, F.y + 36], [end.x - 24, end.y - 24, end.x + 24, end.y + 24]];
        L.forEach((l, i) => { if (l.q === V.F || l.q === V.O) used.push(pad(boxes[i])); });
        dist = pick(cands, used, R, w, h);
      }
      L.forEach((l, i) => {
        const b = boxes[i], main = l.q === V.F || l.q === V.O;
        let alpha = inside(b);
        for (const o of shown) alpha *= gap(b, o);
        if (dist && !main) alpha *= 1 - clamp(V.b * 2, 0, 1) * (1 - gap(b, dist));
        if (alpha > 0) shown.push(b);
        pill(b, l.q.name, alpha, col.paper, col.ink, 46);
      });
      if (dist) {
        let alpha = clamp((V.b - 0.6) / 0.4, 0, 1);
        for (const o of shown) alpha *= gap(dist, o);
        pill(dist, text, alpha, col.ink, col.paper, 58);
      }
      c.restore();
    },
    box(p) { return rect(p); },
    report(p) {
      const V = view(p), anchors = {};
      for (const q0 of V.pts) { const q = V.map(q0); anchors[q.name] = [q.x, q.y]; }
      return { state: names[Math.round(V.s)], anchors };
    }
  };
})();
