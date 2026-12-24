KINDS["twojars"] = (function(){
  const names = ["monthly", "putin", "growing", "totals", "start"];
  const EDGE = 14;
  const LEVELS = [[0.09, 0.24, 0.9, 0.9, 0.9], [0.09, 0.18, 0.44, 0.44, 0.44]];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
  const split = text => String(text == null ? "" : text).split(/\s+/).filter(Boolean);
  const pair = text => String(text == null ? "" : text).split(/\s*(?:;|,(?!\d{3}(?!\d)))\s*/).filter(Boolean);
  const wrap = (text, max, room, high) => {
    const words = split(text);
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
  const block = parts => {
    const lines = [];
    parts.forEach((f, i) => f.lines.forEach(t => lines.push({ t, z: f.z, head: i === 0 })));
    return {
      lines,
      wide: Math.max(0, ...lines.map(l => em(l.t) * l.z)),
      high: lines.reduce((n, l) => n + l.z * 1.1, 0)
    };
  };
  const money = (text, max, room, high) => {
    const words = split(text);
    if (words.length > 1 && /\d/.test(words[0])) {
      const head = wrap(words[0], max, room, high * 0.6);
      return block([head, wrap(words.slice(1).join(" "), head.z * 0.56, room, high - head.z * 1.1)]);
    }
    return block([wrap(text, max * 0.75, room, high)]);
  };
  const write = (c, b, x, y, headColour, restColour) => {
    c.textAlign = "center"; c.textBaseline = "middle";
    let at = y - b.high / 2;
    for (const l of b.lines) {
      c.font = "bold " + l.z + "px Arial";
      c.fillStyle = l.head ? headColour : restColour;
      c.fillText(l.t, x, at + l.z * 0.55);
      at += l.z * 1.1;
    }
  };

  const geo = p => {
    const s = clamp(p.s, 0, 4), w = p.w, h = p.h, T = p.y - h / 2;
    const jw = Math.min(w * 0.39, h * 0.4);
    const jt = T + h * 0.4, jb = T + h * 0.855, jh = jb - jt;
    const xs = [p.x - w * 0.25, p.x + w * 0.25];
    const i = Math.min(3, Math.floor(s)), f = ease(s - i);
    const levels = LEVELS.map(l => lerp(l[i], l[i + 1], f));
    const who = pair(p.names), paid = pair(p.putin), sums = pair(p.totals);
    const nameText = [0, 1].map(n => block([wrap(who[n], h * 0.065, w * 0.45, h * 0.12)]));
    const labels = [];
    const shared = (text, a) => {
      if (a <= 0) return;
      const b = money(text, h * 0.15, w * 0.9, h * 0.3);
      labels.push({ b, a, x: p.x, y: T + h * 0.21 });
    };
    const each = (list, n, a, lift, max) => {
      if (a <= 0) return;
      const b = money(list[n], max, w * 0.45, h * 0.23);
      labels.push({ b, a, x: xs[n], y: jt - EDGE - h * 0.025 - b.high / 2 - lift });
    };
    shared(p.monthly, 1 - ramp(s, 0.05, 0.4));
    for (let n = 0; n < 2; n++) each(paid, n, ramp(s, 0.55, 0.95) * (1 - ramp(s, 1.05, 1.35)), 0, h * 0.085);
    shared(p.growth, ramp(s, 1.4, 1.75) * (1 - ramp(s, 2.02, 2.3)));
    [[2.35, 2.6], [2.72, 2.97]].forEach((r, n) => {
      const land = ramp(s, r[0], r[1]);
      each(sums, n, land * (1 - ramp(s, 3.05, 3.35)), h * 0.07 * (1 - ease(land)), h * 0.105);
    });

    const ca = ramp(s, 3.35, 3.6);
    const cw = w * 0.62, ch = h * 0.27, ring = h * 0.022;
    const cy = lerp(T + EDGE + ring + ch / 2, T + h * 0.21, ease(ramp(s, 3.35, 3.95)));
    const cal = { a: ca, w: cw, h: ch, ring, x: p.x, y: cy, text: block([wrap(p.start, h * 0.1, cw - 60, ch * 0.66)]) };
    return { s, T, w, h, jw, jt, jb, jh, xs, levels, nameText, ny: T + h * 0.933, labels, cal };
  };

  const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };

  const jar = (c, g, x, level, col) => {
    const jw = g.jw, jh = g.jh, t = g.jt;
    const lid = () => rr(c, x - jw * 0.37, t, jw * 0.74, jh * 0.1, jh * 0.025);
    const neck = () => rr(c, x - jw * 0.31, t + jh * 0.08, jw * 0.62, jh * 0.12, 6);
    const body = () => rr(c, x - jw / 2, t + jh * 0.16, jw, jh * 0.84, [jw * 0.22, jw * 0.22, jw * 0.14, jw * 0.14]);
    c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
    for (const path of [lid, neck, body]) { path(); c.stroke(); }
    const glass = mix(col.ground, col.paper, 0.18);
    c.fillStyle = glass;
    for (const path of [neck, body]) { path(); c.fill(); }
    c.save();
    body(); c.clip();
    const bottom = t + jh, inner = jh * 0.84;
    c.fillStyle = col.second;
    c.fillRect(x - jw / 2, bottom - inner * level, jw, inner * level);
    c.restore();
    c.fillStyle = col.accent; lid(); c.fill();
    c.strokeStyle = col.paper; c.lineWidth = 8;
    c.beginPath(); c.moveTo(x - jw * 0.31, t + jh * 0.13); c.lineTo(x + jw * 0.31, t + jh * 0.13); c.stroke();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      g.xs.forEach((x, n) => {
        jar(c, g, x, g.levels[n], col);
        write(c, g.nameText[n], x, g.ny, col.paper, col.paper);
      });

      for (const l of g.labels) {
        c.save(); c.globalAlpha *= l.a;
        write(c, l.b, l.x, l.y, col.accent, col.paper);
        c.restore();
      }

      const m = g.cal;
      if (m.a > 0) {
        c.save(); c.globalAlpha *= m.a;
        const left = m.x - m.w / 2, top = m.y - m.h / 2;
        const page = () => rr(c, left, top, m.w, m.h, 28);
        const rings = [-1, 1].map(d => () => rr(c, m.x + d * m.w * 0.27 - 17, top - m.ring, 34, m.ring * 2.6, 17));
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
        for (const path of [page, ...rings]) { path(); c.stroke(); }
        c.fillStyle = col.third; page(); c.fill();
        c.save(); page(); c.clip();
        c.fillStyle = col.accent; c.fillRect(left, top, m.w, m.h * 0.24);
        c.restore();
        c.fillStyle = col.paper;
        for (const path of rings) { path(); c.fill(); }
        const word = lum(col.third) > 130 ? col.ink : col.paper;
        write(c, m.text, m.x, top + m.h * 0.62, word, word);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.xs[0] - g.jw / 2 - EDGE, y0 = g.jt - EDGE, x1 = g.xs[1] + g.jw / 2 + EDGE, y1 = g.jb + EDGE;
      const add = (a, b, c, d) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, c); y1 = Math.max(y1, d); };
      const text = (b, x, y) => { if (b.lines.length) add(x - b.wide / 2, y - b.high / 2, x + b.wide / 2, y + b.high / 2); };
      g.nameText.forEach((b, n) => text(b, g.xs[n], g.ny));
      for (const l of g.labels) text(l.b, l.x, l.y);
      const m = g.cal;
      if (m.a > 0) add(m.x - m.w / 2 - EDGE, m.y - m.h / 2 - m.ring - EDGE, m.x + m.w / 2 + EDGE, m.y + m.h / 2 + EDGE);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          leftJar: [g.xs[0], g.jt + g.jh / 2],
          rightJar: [g.xs[1], g.jt + g.jh / 2],
          leftFill: [g.xs[0], g.jb - g.jh * 0.84 * g.levels[0]],
          rightFill: [g.xs[1], g.jb - g.jh * 0.84 * g.levels[1]],
          label: [p.x, g.T + g.h * 0.21],
          calendar: [g.cal.x, g.cal.y]
        }
      };
    }
  };
})();
