KINDS["twobars"] = (function(){
  const names = ["first", "both"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.74 : 0.62), 0);
  const wrap = (text, max, room, high) => {
    const words = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let z = Math.max(40, Math.round(max)), lines;
    for (;;) {
      lines = [];
      for (const word of words) {
        const last = lines.length - 1, joined = last >= 0 ? lines[last] + " " + word : word;
        if (last >= 0 && em(joined) * z <= room) lines[last] = joined; else lines.push(word);
      }
      if (z <= 40 || (lines.every(t => em(t) * z <= room) && lines.length * z * 1.1 <= high)) break;
      z = Math.max(40, z - 2);
    }
    return { lines, z, wide: Math.max(0, ...lines.map(t => em(t) * z)), high: lines.length * z * 1.1 };
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const pair = (list, max, room, high) => {
    const a = list || [];
    const z = Math.min(...[0, 1].map(i => wrap(a[i], max, room, high).z));
    return [0, 1].map(i => wrap(a[i], z, room, high));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 1);
    const jt = T + h * 0.25, jb = T + h * 0.79, H = jb - jt, jw = w * 0.36;
    const values = pair(p.values, Math.min(150, h * 0.136), w * 0.45, h * 0.2);
    const labels = pair(p.names, Math.min(84, h * 0.076), w * 0.45, h * 0.17);
    const items = [0, 1].map(i => {
      const x = p.x + (i ? 1 : -1) * w * 0.25;
      const v = values[i], n = labels[i];
      return {
        x,
        level: i ? 0.36 * ease(ramp(s, 0.15, 0.85)) : 0.92,
        value: { f: v, y: jt - EDGE - 20 - v.high / 2, a: i ? ramp(s, 0.6, 0.95) : 1 },
        name: { f: n, y: jb + EDGE + 20 + n.high / 2, a: i ? ramp(s, 0, 0.35) : 1 }
      };
    });
    return { s, jt, jb, H, jw, items };
  };
  const jar = (c, g, x) => {
    const r = Math.min(44, g.jw * 0.14);
    c.beginPath(); c.roundRect(x - g.jw / 2, g.jt, g.jw, g.H, [16, 16, r, r]);
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";
      g.items.forEach((q, i) => {
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; jar(c, g, q.x); c.stroke();
        c.fillStyle = mix(col.ground, col.paper, 0.14); jar(c, g, q.x); c.fill();
        if (q.level > 0) {
          c.save(); jar(c, g, q.x); c.clip();
          const top = g.jb - g.H * q.level;
          c.fillStyle = i ? col.second : col.accent;
          c.fillRect(q.x - g.jw / 2, top, g.jw, g.jb - top);
          c.restore();
        }
        for (const t of [q.value, q.name]) {
          if (t.a <= 0) continue;
          c.save(); c.globalAlpha *= t.a;
          c.fillStyle = col.paper; write(c, t.f, q.x, t.y);
          c.restore();
        }
      });
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (x, y, hw, hh) => { x0 = Math.min(x0, x - hw); y0 = Math.min(y0, y - hh); x1 = Math.max(x1, x + hw); y1 = Math.max(y1, y + hh); };
      for (const q of g.items) {
        add(q.x, (g.jt + g.jb) / 2, g.jw / 2 + EDGE, g.H / 2 + EDGE);
        for (const t of [q.value, q.name]) if (t.a > 0 && t.f.lines.length) add(q.x, t.y, t.f.wide / 2, t.f.high / 2);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), a = g.items[0], b = g.items[1];
      return {
        state: names[Math.round(g.s)],
        anchors: {
          first: [a.x, g.jb - g.H * a.level],
          second: [b.x, g.jb - g.H * b.level],
          firstValue: [a.x, a.value.y],
          secondValue: [b.x, b.value.y],
          firstName: [a.x, a.name.y],
          secondName: [b.x, b.name.y]
        }
      };
    }
  };
})();
