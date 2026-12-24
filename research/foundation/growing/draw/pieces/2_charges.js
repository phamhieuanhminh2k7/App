KINDS["charges"] = (function(){
  const names = ["hidden", "first", "second", "flagged"];
  const EDGE = 16;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const font = z => "bold " + z + "px Arial";
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const on = (col, fill) => { const v = rgb(fill); return v[0] * 0.299 + v[1] * 0.587 + v[2] * 0.114 > 140 ? col.ink : col.paper; };
  const geo = p => {
    const s = clamp(p.s, 0, 3);
    const tw = p.w - 2 * EDGE - 28, th = (p.h - 2 * EDGE) * 0.28, step = th + (p.h - 2 * EDGE) * 0.07;
    const tiles = [0, 1, 2].map(i => {
      const f = i < 2 ? ramp(s, i + 0.08, i + 0.85) : ramp(s, 2.02, 2.5);
      const sy = Math.max(0.03, Math.abs(Math.cos(Math.PI * ease(f))));
      return { x: p.x, y: p.y + (i - 1) * step, sy, open: ease(f) > 0.5 };
    });
    const r = Math.min(th * 0.23, tw * 0.09);
    return { s, tw, th, tiles, r, lift: ease(ramp(s, 2.45, 2.68)), stamp: ramp(s, 2.65, 3) };
  };
  const wrap = (c, text, max, room) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      c.font = font(z);
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && c.measureText(joined).width <= room) lines[last] = joined; else lines.push(word);
      }
      const wide = Math.max(0, ...lines.map(t => c.measureText(t).width));
      if (z <= 40 || (wide <= room && lines.length <= 1)) return { lines, z, wide };
      z = Math.max(40, z - 4);
    }
  };
  const fit = (c, name, amount, room, high, k) => {
    let a = 68 * k, b = 80 * k, n, m;
    for (;;) {
      n = wrap(c, name, a, room); m = wrap(c, amount, b, room);
      const tall = n.lines.length * n.z * 1.08 + m.lines.length * m.z * 1.08 + 8;
      if (tall <= high || (a <= 40 && b <= 40)) return { n, m, tall };
      a = Math.max(40, a - 4); b = Math.max(40, b - 4);
    }
  };
  const lines = (c, f, x, top) => {
    c.font = font(f.z);
    f.lines.forEach((t, i) => c.fillText(t, x, top + (i + 0.5) * f.z * 1.08));
  };
  const icon = (c, col, i, r) => {
    c.fillStyle = col.paper; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill();
    c.strokeStyle = col.ink; c.fillStyle = col.ink; c.lineWidth = r * 0.14; c.lineCap = "round"; c.lineJoin = "round";
    if (i === 0) {
      for (const a of [0, Math.PI]) {
        c.save(); c.rotate(a);
        c.beginPath(); c.arc(0, 0, r * 0.5, 0.25, 2.55); c.stroke();
        const x = Math.cos(2.55) * r * 0.5, y = Math.sin(2.55) * r * 0.5;
        c.beginPath(); c.moveTo(x - r * 0.22, y + r * 0.04); c.lineTo(x + r * 0.02, y - r * 0.24); c.lineTo(x + r * 0.2, y + r * 0.08); c.closePath(); c.fill();
        c.restore();
      }
    } else if (i === 1) {
      c.beginPath(); c.roundRect(-r * 0.52, -r * 0.42, r * 1.04, r * 0.94, r * 0.12); c.stroke();
      c.fillRect(-r * 0.52, -r * 0.42, r * 1.04, r * 0.26);
      c.beginPath(); c.moveTo(-r * 0.25, -r * 0.57); c.lineTo(-r * 0.25, -r * 0.36); c.moveTo(r * 0.25, -r * 0.57); c.lineTo(r * 0.25, -r * 0.36); c.stroke();
      c.beginPath(); c.arc(0, r * 0.16, r * 0.13, 0, 7); c.fill();
    } else {
      c.beginPath(); c.roundRect(-r * 0.6, -r * 0.4, r * 1.2, r * 0.8, r * 0.12); c.stroke();
      c.fillRect(-r * 0.6, -r * 0.2, r * 1.2, r * 0.18);
      c.fillRect(-r * 0.4, r * 0.12, r * 0.36, r * 0.12);
    }
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, tw = g.tw, th = g.th;
      c.save();
      c.textAlign = "center"; c.textBaseline = "middle"; c.setLineDash([]);
      g.tiles.forEach((q, i) => {
        const hh = th * q.sy, fill = q.open ? col.second : col.third;
        const path = () => { c.beginPath(); c.roundRect(q.x - tw / 2, q.y - hh / 2, tw, hh, Math.min(36, hh / 2)); };
        c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
        c.fillStyle = fill; path(); c.fill();
        c.save();
        c.translate(q.x, q.y); c.scale(1, q.sy);
        if (!q.open) {
          c.fillStyle = on(col, fill); c.font = font(Math.max(40, Math.round(th * 0.6)));
          c.fillText("?", 0, th * 0.03 + Math.sin(t * 2 + i * 1.4) * th * 0.02);
        } else {
          const lift = i === 2 ? g.lift : 0;
          const ix = -tw / 2 + 36 + g.r, left = ix + g.r + 28, room = tw / 2 - 28 - left, mid = left + room / 2;
          const f = fit(c, (p.names || [])[i], (p.amounts || [])[i], room, th * (i === 2 ? 0.54 : 0.86), 1);
          const cy = -th * 0.19 * lift;
          c.save(); c.translate(ix, cy); icon(c, col, i, g.r); c.restore();
          c.fillStyle = on(col, fill);
          const top = cy - f.tall / 2;
          lines(c, f.n, mid, top);
          lines(c, f.m, mid, top + f.n.lines.length * f.n.z * 1.08 + 8);
        }
        c.restore();
      });
      if (g.stamp > 0) {
        const q = g.tiles[2], f = wrap(c, p.flag, Math.min(72, th * 0.24), tw * 0.76);
        const bw = Math.min(tw * 0.84, f.wide + 72), bh = f.lines.length * f.z * 1.08 + 24;
        const k = 1 + 0.15 * (1 - ease(g.stamp));
        const path = () => { c.beginPath(); c.roundRect(-bw / 2, -bh / 2, bw, bh, 18); };
        c.save();
        c.globalAlpha *= ramp(g.stamp, 0, 0.6);
        c.translate(q.x, q.y + th * 0.27); c.rotate(-0.028); c.scale(k, k);
        c.lineJoin = "round"; c.strokeStyle = col.paper; c.lineWidth = 16; path(); c.stroke();
        c.fillStyle = col.accent; path(); c.fill();
        c.fillStyle = on(col, col.accent);
        lines(c, f, 0, -f.lines.length * f.z * 1.08 / 2);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), a = g.tiles[0], b = g.tiles[2];
      return [p.x - g.tw / 2 - EDGE, a.y - g.th * a.sy / 2 - EDGE, p.x + g.tw / 2 + EDGE, b.y + g.th * b.sy / 2 + EDGE];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { top: [p.x, g.tiles[0].y], middle: [p.x, g.tiles[1].y], bottom: [p.x, g.tiles[2].y], flag: [p.x, g.tiles[2].y + g.th * 0.27] } };
    }
  };
})();
