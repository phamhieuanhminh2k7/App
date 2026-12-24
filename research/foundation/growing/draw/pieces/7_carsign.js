KINDS["carsign"] = (function(){
  const names = ["plain", "asking", "claimed", "real"];
  const EDGE = 14, TILT = -0.035;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const on = (fill, col) => lum(fill) > 120 ? col.ink : col.paper;
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
  const split = text => String(text == null ? "" : text).split(/\s+/).filter(Boolean);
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
  const money = (text, max, room, high) => {
    const words = split(text);
    let parts;
    if (words.length > 1 && /\d/.test(words[0])) {
      const head = wrap(words[0], max, room, high * 0.64);
      parts = [head, wrap(words.slice(1).join(" "), head.z * 0.52, room, high - head.z * 1.1)];
    } else parts = [wrap(text, max * 0.8, room, high)];
    const out = [];
    for (const f of parts) for (const t of f.lines) out.push({ t, z: f.z });
    return out;
  };
  const write = (c, lines, x, y) => {
    c.textAlign = "center"; c.textBaseline = "middle";
    let at = y - lines.reduce((n, l) => n + l.z * 1.1, 0) / 2;
    for (const l of lines) {
      c.font = "bold " + l.z + "px Arial";
      c.fillText(l.t, x, at + l.z * 0.55);
      at += l.z * 1.1;
    }
  };

  const geo = p => {
    const s = clamp(p.s, 0, 3), w = p.w, h = p.h, T = p.y - h / 2;
    const dip = h * 0.055 * ease(ramp(s, 2.45, 2.95));
    const idle = Math.sin((p.t || 0) * 2) * h * 0.002;
    const by0 = T + dip + idle;

    const land = ramp(s, 0.1, 0.8);
    const flip = ramp(s, 2.2, 2.8), grow = ease(flip);
    const aw = w * 0.52, ah = h * 0.22, rw = w * 0.73, rh = h * 0.36;
    const back = flip >= 0.5;
    const card = {
      a: ramp(s, 0.08, 0.35),
      k: 1 + 0.22 * (1 - land * land),
      x: p.x,
      y: lerp(T + h * 0.25, T + h * 0.31, grow) - h * 0.07 * (1 - land * land) + dip + idle,
      w: lerp(aw, rw, grow), h: lerp(ah, rh, grow),
      sx: Math.max(0.04, Math.abs(Math.cos(Math.PI * flip))),
      back,
      textA: back ? ramp(s, 2.8, 2.95) : 1 - ramp(s, 2.05, 2.2),
      text: back ? money(p.real, h * 0.18, rw - 60, rh - 52) : money(p.asking, h * 0.12, aw - 50, ah - 34)
    };

    const lw = w * 0.64, lh = h * 0.13;
    const slide = ease(ramp(s, 1.1, 1.85));
    const label = {
      w: lw, h: lh,
      x: p.x + (1 - slide) * Math.max(0, (w - lw) / 2 - EDGE),
      y: T + h * 0.46 + dip + idle,
      a: ramp(s, 1.08, 1.4) * (1 - ramp(s, 2.0, 2.3)),
      text: wrap(p.by, h * 0.072, lw - 56, lh - 22)
    };
    return { s, T, w, h, by0, dip, card, label };
  };

  const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
  const trap = (c, x, top, bot, tw, bw, r) => {
    c.beginPath();
    c.moveTo(x - tw / 2 + r, top);
    c.lineTo(x + tw / 2 - r, top);
    c.quadraticCurveTo(x + tw / 2, top, x + tw / 2 + r * 0.25, top + r);
    c.lineTo(x + bw / 2, bot);
    c.lineTo(x - bw / 2, bot);
    c.lineTo(x - tw / 2 - r * 0.25, top + r);
    c.quadraticCurveTo(x - tw / 2, top, x - tw / 2 + r, top);
    c.closePath();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, w = g.w, h = g.h, T = g.T, y = g.by0, x = p.x;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      const wheels = [-1, 1].map(d => () => rr(c, x + d * w * 0.31 - w * 0.075, T + h * 0.72, w * 0.15, h * 0.23, w * 0.035));
      const mirrors = [-1, 1].map(d => () => rr(c, x + d * w * 0.415 - w * 0.055, y + h * 0.50, w * 0.11, h * 0.07, h * 0.025));
      const cabin = () => trap(c, x, y + h * 0.08, y + h * 0.62, w * 0.63, w * 0.77, w * 0.07);
      const body = () => rr(c, x - w * 0.43, y + h * 0.56, w * 0.86, h * 0.29, h * 0.07);

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      for (const path of [...wheels, ...mirrors, cabin, body]) { path(); c.stroke(); }
      c.fillStyle = col.ink;
      for (const path of wheels) { path(); c.fill(); }
      c.fillStyle = col.accent;
      for (const path of [...mirrors, cabin, body]) { path(); c.fill(); }

      c.fillStyle = mix(col.third, col.ink, 0.45);
      trap(c, x, y + h * 0.115, y + h * 0.545, w * 0.575, w * 0.695, w * 0.045); c.fill();

      c.strokeStyle = mix(col.accent, col.ink, 0.4); c.lineWidth = 8;
      c.beginPath(); c.moveTo(x - w * 0.36, y + h * 0.63); c.lineTo(x + w * 0.36, y + h * 0.63); c.stroke();
      c.fillStyle = col.paper;
      for (const d of [-1, 1]) { rr(c, x + d * w * 0.32 - w * 0.065, y + h * 0.675, w * 0.13, h * 0.045, 10); c.fill(); }
      rr(c, x - w * 0.11, y + h * 0.745, w * 0.22, h * 0.065, 10); c.fill();

      const m = g.card;
      if (m.a > 0) {
        c.save(); c.globalAlpha *= m.a;
        c.translate(m.x, m.y); c.rotate(TILT); c.scale(m.k, m.k);
        const fill = m.back ? col.second : col.paper;
        c.save(); c.scale(m.sx, 1);
        rr(c, -m.w / 2, -m.h / 2, m.w, m.h, 28);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; c.stroke();
        c.fillStyle = fill; c.fill();
        c.restore();
        if (m.textA > 0) {
          c.globalAlpha *= m.textA;
          c.fillStyle = m.back ? on(col.second, col) : col.ink;
          write(c, m.text, 0, 0);
        }
        c.restore();
      }

      const l = g.label;
      if (l.a > 0) {
        c.save(); c.globalAlpha *= l.a;
        rr(c, l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 26);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; c.stroke();
        c.fillStyle = col.third; c.fill();
        c.fillStyle = on(col.third, col);
        write(c, l.text.lines.map(t => ({ t, z: l.text.z })), l.x, l.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), w = g.w, h = g.h;
      let x0 = p.x - w * 0.47 - EDGE, y0 = g.by0 + h * 0.08 - EDGE, x1 = p.x + w * 0.47 + EDGE, y1 = g.T + h * 0.95 + EDGE;
      const add = (x, y) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); };
      const m = g.card, l = g.label;
      if (m.a > 0) {
        const hw = (m.w / 2 * m.sx + EDGE) * m.k, hh = (m.h / 2 + EDGE) * m.k;
        for (const [u, v] of [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]])
          add(m.x + u * Math.cos(TILT) - v * Math.sin(TILT), m.y + u * Math.sin(TILT) + v * Math.cos(TILT));
      }
      if (l.a > 0) {
        add(l.x - l.w / 2 - EDGE, l.y - l.h / 2 - EDGE);
        add(l.x + l.w / 2 + EDGE, l.y + l.h / 2 + EDGE);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          car: [p.x, g.by0 + g.h * 0.7],
          card: [g.card.x, g.card.y],
          by: [g.label.x, g.label.y]
        }
      };
    }
  };
})();
