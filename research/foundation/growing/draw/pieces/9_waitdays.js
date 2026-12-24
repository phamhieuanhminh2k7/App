KINDS["waitdays"] = (function(){
  const names = ["start", "counting", "decided"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const on = (fill, col) => lum(fill) > 130 ? col.ink : col.paper;
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
  const wrap = (text, max, room, high) => {
    const words = String(text == null ? "" : text).toLowerCase().split(/\s+/).filter(Boolean);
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
  const write = (c, f, x, y, colour, a) => {
    if (a <= 0) return;
    c.save();
    c.globalAlpha *= a;
    c.fillStyle = colour;
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
    c.restore();
  };
  const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); };

  const geo = p => {
    const s = clamp(p.s, 0, 2), w = p.w, h = p.h, T = p.y - h / 2;
    const days = Math.max(1, Math.round(Number(p.days) || 1));
    const cw = Math.min(w * 0.74, h * 0.68);
    const grow = ease(ramp(s, 1.15, 1.6));
    const top = T + h * lerp(0.27, 0.11, grow);
    const bottom = T + h * 0.85;
    const head = h * 0.13;
    const ring = h * 0.022;
    const bodyTop = top + head, bodyH = bottom - bodyTop;

    const u = ramp(s, 0, 1) * (days - 1);
    let k = Math.floor(u + 1e-6);
    let f = clamp(u - k, 0, 1);
    if (f < 1e-5) f = 0;
    if (k >= days - 1) { k = days - 1; f = 0; }

    const numMax = Math.min(bodyH * 0.72, cw * 0.6);
    const number = n => wrap(String(n), numMax, cw - 60, bodyH * 0.85);

    let fall = null;
    if (f > 0) {
      const dir = k % 2 ? -1 : 1;
      const angle = dir * 0.2 * ease(f);
      const si = Math.abs(Math.sin(angle)), co = Math.cos(angle);
      const ex = cw / 2 * co + bodyH / 2 * si + EDGE;
      const ey = cw / 2 * si + bodyH / 2 * co + EDGE;
      const cy0 = bodyTop + bodyH / 2;
      const x = p.x + dir * clamp(w / 2 - ex, 0, w * 0.06) * ease(f);
      const y = cy0 + clamp(T + h - cy0 - ey, 0, h * 0.14) * f * f;
      fall = { x, y, angle, ex, ey, a: 1 - ramp(f, 0.5, 1), text: number(k + 1), textA: 1 - ramp(f, 0, 0.3) };
    }

    const label = wrap(p.label, h * 0.1, w * 0.92, h * 0.16);
    const labelA = 1 - ramp(s, 1.05, 1.35);
    const labelY = T + h * 0.115;

    const word = wrap("day", head * 0.62, cw - 60, head * 0.8);

    const under = {
      text: number(f > 0 ? k + 2 : k + 1),
      a: (f > 0 ? ramp(f, 0.3, 0.6) : 1) * (1 - ramp(s, 1.05, 1.3))
    };

    const land = ramp(s, 1.4, 1.75);
    const size = Math.min(cw * 0.52, bodyH * 0.46);
    const tick = { x: p.x, y: bodyTop + bodyH * 0.3, size, scale: lerp(1.45, 1, ease(land)), a: ramp(s, 1.4, 1.55) };
    const verdict = wrap(p.verdict, h * 0.12, cw - 60, bodyH * 0.38);
    const verdictY = bodyTop + bodyH * 0.76;
    const verdictA = ramp(s, 1.72, 1.95);

    return {
      s, T, w, h, cw, top, bottom, head, ring, bodyTop, bodyH, fall, label, labelA, labelY, under, tick, verdict, verdictY, verdictA,
      word, wordA: 1 - ramp(s, 1.05, 1.3)
    };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      const left = p.x - g.cw / 2;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      write(c, g.label, p.x, g.labelY, col.paper, g.labelA);

      const page = () => rr(c, left, g.top, g.cw, g.bottom - g.top, 30);
      const rings = [-1, 1].map(d => () => rr(c, p.x + d * g.cw * 0.27 - 18, g.top - g.ring, 36, g.ring * 2.8, 18));
      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      for (const path of [page, ...rings]) { path(); c.stroke(); }
      c.fillStyle = col.third; page(); c.fill();
      c.save(); page(); c.clip();
      c.fillStyle = col.accent; c.fillRect(left, g.top, g.cw, g.head);
      c.restore();

      write(c, g.under.text, p.x, g.bodyTop + g.bodyH / 2, on(col.third, col), g.under.a);

      if (g.fall && g.fall.a > 0) {
        const f = g.fall;
        c.save();
        c.globalAlpha *= f.a;
        c.translate(f.x, f.y);
        c.rotate(f.angle);
        const sheet = () => rr(c, -g.cw / 2, -g.bodyH / 2, g.cw, g.bodyH, 24);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; sheet(); c.stroke();
        c.fillStyle = col.third; sheet(); c.fill();
        write(c, f.text, 0, 0, on(col.third, col), f.textA);
        c.restore();
      }

      c.fillStyle = col.paper;
      for (const path of rings) { path(); c.fill(); }
      const headY = g.top + g.head * 0.58;
      write(c, g.word, p.x, headY, on(col.accent, col), g.wordA);

      const t = g.tick;
      if (t.a > 0) {
        const z = t.size * t.scale;
        c.save();
        c.globalAlpha *= t.a;
        const mark = () => {
          c.beginPath();
          c.moveTo(t.x - z * 0.42, t.y + z * 0.02);
          c.lineTo(t.x - z * 0.12, t.y + z * 0.3);
          c.lineTo(t.x + z * 0.42, t.y - z * 0.3);
        };
        mark(); c.strokeStyle = col.paper; c.lineWidth = z * 0.2 + 2 * EDGE; c.stroke();
        mark(); c.strokeStyle = col.accent; c.lineWidth = z * 0.2; c.stroke();
        c.restore();
      }

      write(c, g.verdict, p.x, g.verdictY, on(col.third, col), g.verdictA);
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = p.x - g.cw / 2 - EDGE, y0 = g.top - g.ring - EDGE, x1 = p.x + g.cw / 2 + EDGE, y1 = g.bottom + EDGE;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      if (g.labelA > 0 && g.label.lines.length) add(p.x - g.label.wide / 2, g.labelY - g.label.high / 2, p.x + g.label.wide / 2, g.labelY + g.label.high / 2);
      const f = g.fall;
      if (f && f.a > 0) add(f.x - f.ex, f.y - f.ey, f.x + f.ex, f.y + f.ey);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          label: [p.x, g.labelY],
          page: [p.x, g.bodyTop + g.bodyH / 2],
          header: [p.x, g.top + g.head / 2],
          tick: [g.tick.x, g.tick.y],
          verdict: [p.x, g.verdictY]
        }
      };
    }
  };
})();
