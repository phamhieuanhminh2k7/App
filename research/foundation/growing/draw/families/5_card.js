KINDS["card"] = (function(){
  const names = ["front", "listed", "back"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.75 : 0.62), 0);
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
    return { lines, z };
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const s = clamp(p.s, 0, 2);
    const W = Math.min(p.w - 2 * EDGE - 4, (p.h - 2 * EDGE - 4) * 1.586);
    const H = W / 1.586;
    const turn = Math.cos(Math.PI * ease(ramp(s, 1, 2)));
    const sx = Math.abs(turn);
    const back = turn < 0;
    const wide = Math.max(10, W * sx);
    const top = p.y - H / 2;
    const left = p.x - W / 2;
    // Lettering is never squashed: it fades while the card is still wide enough to hold it.
    const a = ramp(sx, 0.86, 0.98);
    return { s, W, H, sx, back, wide, top, left, a };
  };

  const front = (p, g) => {
    const v = ease(ramp(g.s, 0, 0.4));
    const amount = {
      f: wrap(p.amount, lerp(g.H * 0.32, g.H * 0.19, v), g.W * lerp(0.86, 0.66, v), g.H * lerp(0.48, 0.25, v)),
      x: p.x + g.W * 0.11 * v,
      y: g.top + g.H * lerp(0.63, 0.19, v)
    };
    const list = (Array.isArray(p.lines) ? p.lines : []).filter(t => String(t == null ? "" : t).trim());
    const cols = list.length > 3 ? 2 : 1;
    const rows = Math.max(1, Math.ceil(list.length / cols));
    const rowH = g.H * 0.58 / Math.max(3, rows);
    const start = g.top + g.H * 0.36 + (g.H * 0.58 - rows * rowH) / 2;
    const step = 0.45 / Math.max(1, list.length);
    const items = list.map((t, i) => {
      const e = ease(ramp(g.s, 0.35 + i * step, 0.35 + i * step + Math.max(0.2, step)));
      const col = i % cols;
      return {
        f: wrap(t, Math.min(84, g.H * 0.14), g.W * (cols === 1 ? 0.84 : 0.42), rowH * 0.94),
        x: p.x + (cols === 1 ? 0 : (col - 0.5) * g.W * 0.46) + g.W * (cols === 1 ? 0.06 : 0.02) * (1 - e),
        y: start + (Math.floor(i / cols) + 0.5) * rowH,
        a: e
      };
    });
    return { amount, items };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      const left = p.x - g.wide / 2;
      const k = g.wide / g.W;
      const r = g.H * 0.08;
      const card = () => {
        c.beginPath();
        c.roundRect(left, g.top, g.wide, g.H, Math.min(r, g.wide / 2));
      };
      const lettering = lum(col.second) > 130 ? col.ink : col.paper;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; card(); c.stroke();
      c.fillStyle = col.second; card(); c.fill();

      if (g.back) {
        c.save(); card(); c.clip();
        c.fillStyle = col.ink;
        c.fillRect(left, g.top + g.H * 0.11, g.wide, g.H * 0.21);
        c.restore();
        if (g.a > 0) {
          const e = ease(ramp(g.s, 1.7, 2));
          c.save(); c.globalAlpha *= g.a;
          c.fillStyle = lettering;
          write(c, wrap(p.rate, g.H * 0.27, g.W * 0.84, g.H * 0.52), p.x + g.W * 0.05 * (1 - e), g.top + g.H * 0.65);
          c.restore();
        }
      } else {
        const x = left + g.W * 0.07 * k, y = g.top + g.H * 0.09;
        const cw = g.W * 0.14 * k, ch = g.H * 0.19;
        const chip = () => { c.beginPath(); c.roundRect(x, y, cw, ch, Math.min(ch * 0.2, cw / 2)); };
        c.fillStyle = col.accent; chip(); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 5 * k;
        c.beginPath();
        for (const q of [1 / 3, 2 / 3]) {
          c.moveTo(x, y + ch * q); c.lineTo(x + cw * 0.34, y + ch * q);
          c.moveTo(x + cw * 0.66, y + ch * q); c.lineTo(x + cw, y + ch * q);
        }
        for (const q of [0.34, 0.66]) { c.moveTo(x + cw * q, y); c.lineTo(x + cw * q, y + ch); }
        c.stroke();
        c.strokeStyle = col.paper; c.lineWidth = 6 * k; chip(); c.stroke();

        if (g.a > 0) {
          const f = front(p, g);
          c.save(); c.globalAlpha *= g.a;
          c.fillStyle = lettering;
          write(c, f.amount.f, f.amount.x, f.amount.y);
          for (const it of f.items) {
            if (it.a <= 0) continue;
            c.save(); c.globalAlpha *= it.a;
            write(c, it.f, it.x, it.y);
            c.restore();
          }
          c.restore();
        }
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      return [p.x - g.wide / 2 - EDGE, g.top - EDGE, p.x + g.wide / 2 + EDGE, g.top + g.H + EDGE];
    },
    report(p) {
      const g = geo(p), f = front(p, g);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          card: [p.x, p.y],
          amount: [f.amount.x, f.amount.y],
          lines: [p.x, g.top + g.H * 0.65],
          rate: [p.x, g.top + g.H * 0.65]
        }
      };
    }
  };
})();
