KINDS["debtcard"] = (function(){
  const names = ["charged", "interest", "later"];
  const EDGE = 14, RING = 26;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.33 : /[A-Z]/.test(ch) ? 0.75 : 0.62), 0);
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
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const cw = Math.min(w - 100, h * 0.8);
    const ch = Math.min(cw * 0.62, h * 0.36);
    const load = ease(ramp(s, 0.65, 1));
    const sag = h * 0.04 * load;
    const top = lerp(T + h * 0.32, T + h * 0.29, ease(ramp(s, 0, 0.6))) + h * 0.01 * load;
    const bot = top + ch;
    const r = Math.min(56, ch * 0.14);

    const amount = wrap(p.amount, Math.min(130, ch * 0.32), cw * 0.76, ch * 0.38);
    const label = {
      f: amount,
      x: p.x - cw * 0.05 * (1 - ease(ramp(s, 0, 0.35))),
      y: top + ch * 0.54 + sag * 0.5,
      w: Math.min(cw * 0.86, Math.max(cw * 0.5, amount.wide + 60)),
      h: Math.max(ch * 0.3, amount.high + 24)
    };

    const rate = wrap(p.rate, Math.min(68, h * 0.062), cw * 0.72, h * 0.12);
    const v = ramp(s, 0.15, 0.8);
    const tag = {
      f: rate,
      w: Math.min(cw * 0.84, Math.max(280, rate.wide + 70)),
      h: Math.max(100, rate.high + 44),
      y: bot + sag + 18 + h * 0.08 * (1 - ease(v)),
      a: ramp(v, 0, 0.35)
    };

    const calH = h * 0.22;
    const later = wrap(p.later, Math.min(82, h * 0.072), w * 0.74, calH * 0.6);
    const cal = {
      f: later,
      w: Math.min(w * 0.84, Math.max(w * 0.44, later.wide + 70)),
      h: Math.max(calH, later.high / 0.66 + 16),
      y: T + EDGE + RING + 4 - 0 * h,
      a: ramp(s, 1.05, 1.3),
      flip: ease(ramp(s, 1.3, 1.65)),
      text: ramp(s, 1.6, 1.85)
    };

    const still = wrap(p.still, Math.min(72, h * 0.064), w * 0.74, h * 0.11);
    const land = ramp(s, 1.45, 1.95);
    const sh = still.high + 44;
    const strip = {
      f: still,
      w: Math.min(w * 0.84, Math.max(w * 0.6, still.wide + 80)),
      h: sh,
      y: T + h - sh * 0.55 - EDGE - 2 - 40 * (1 - ease(land)),
      k: 1 + 0.1 * (1 - ease(land)),
      a: ramp(land, 0, 0.5)
    };
    return { s, cw, ch, top, bot, sag, r, label, tag, cal, strip };
  };
  const cardPath = (c, x, g) => {
    const L = x - g.cw / 2, R = x + g.cw / 2, r = g.r;
    c.beginPath();
    c.moveTo(L + r, g.top); c.lineTo(R - r, g.top); c.quadraticCurveTo(R, g.top, R, g.top + r);
    c.lineTo(R, g.bot - r); c.quadraticCurveTo(R, g.bot, R - r, g.bot);
    c.quadraticCurveTo(x, g.bot + 2 * g.sag, L + r, g.bot);
    c.quadraticCurveTo(L, g.bot, L, g.bot - r);
    c.lineTo(L, g.top + r); c.quadraticCurveTo(L, g.top, L + r, g.top);
    c.closePath();
  };
  const block = (c, col, fill, x, y, w, h, r) => {
    c.beginPath(); c.roundRect(x, y, w, h, r);
    c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; c.stroke();
    c.fillStyle = fill; c.fill();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, x = p.x, cw = g.cw, ch = g.ch;
      c.save();
      c.setLineDash([]); c.lineJoin = "round"; c.lineCap = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; cardPath(c, x, g); c.stroke();
      c.fillStyle = col.second; cardPath(c, x, g); c.fill();
      c.fillStyle = col.accent;
      c.beginPath(); c.roundRect(x - cw * 0.41, g.top + ch * 0.1, cw * 0.14, ch * 0.17, 14); c.fill();
      c.fillStyle = col.paper;
      for (let i = 0; i < 4; i++) {
        c.beginPath(); c.roundRect(x - cw * 0.41 + i * cw * 0.215, g.top + ch * 0.8 + g.sag * 0.7, cw * 0.175, ch * 0.055, ch * 0.025); c.fill();
      }
      const l = g.label;
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 22); c.fill();
      c.fillStyle = col.ink; write(c, l.f, l.x, l.y);

      const q = g.tag;
      if (q.a > 0) {
        c.save(); c.globalAlpha *= q.a;
        block(c, col, col.paper, x - q.w / 2, q.y, q.w, q.h, 24);
        c.fillStyle = col.ink; write(c, q.f, x, q.y + 28 + (q.h - 36) / 2);
        block(c, col, col.accent, x - 30, q.y - 58, 60, 82, 16);
        c.fillStyle = col.ink; c.beginPath(); c.roundRect(x - 9, q.y - 40, 18, 46, 9); c.fill();
        c.restore();
      }

      const k = g.cal;
      if (k.a > 0) {
        c.save(); c.globalAlpha *= k.a;
        const L = x - k.w / 2, head = k.h * 0.26;
        block(c, col, col.paper, L, k.y, k.w, k.h, 28);
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(L, k.y, k.w, head, [28, 28, 0, 0]); c.fill();
        if (k.text > 0) {
          c.save(); c.globalAlpha *= k.text;
          c.fillStyle = col.ink; write(c, k.f, x, k.y + head + (k.h - head) / 2);
          c.restore();
        }
        if (k.flip < 1) {
          const ph = (k.h - head) * (1 - k.flip);
          c.fillStyle = col.paper; c.beginPath(); c.roundRect(L, k.y + head, k.w, ph, [0, 0, 28, 28]); c.fill();
          c.fillStyle = col.ink;
          for (let row = 0; row < 2; row++) for (let i = 0; i < 5; i++) {
            c.beginPath(); c.roundRect(L + k.w * (0.12 + i * 0.165), k.y + head + ph * (0.2 + row * 0.38), k.w * 0.1, ph * 0.22, 6); c.fill();
          }
          c.strokeStyle = col.ink; c.lineWidth = 6;
          c.beginPath(); c.moveTo(L, k.y + head + ph); c.lineTo(L + k.w, k.y + head + ph); c.stroke();
        }
        for (const dx of [-0.26, 0.26]) block(c, col, col.second, x + k.w * dx - 13, k.y - RING, 26, RING + 30, 13);
        c.restore();
      }

      const st = g.strip;
      if (st.a > 0) {
        c.save(); c.globalAlpha *= st.a;
        c.translate(x, st.y); c.scale(st.k, st.k);
        block(c, col, col.paper, -st.w / 2, -st.h / 2, st.w, st.h, 16);
        c.fillStyle = col.accent;
        c.fillRect(-st.w / 2 + 14, -st.h / 2 + 12, 14, st.h - 24);
        c.fillRect(st.w / 2 - 28, -st.h / 2 + 12, 14, st.h - 24);
        c.fillStyle = col.ink; write(c, st.f, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = p.x - g.cw / 2 - EDGE, x1 = p.x + g.cw / 2 + EDGE, y0 = g.top - EDGE, y1 = g.bot + g.sag + EDGE;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      const q = g.tag, k = g.cal, st = g.strip;
      if (q.a > 0) add(p.x - q.w / 2 - EDGE, q.y - 58 - EDGE, p.x + q.w / 2 + EDGE, q.y + q.h + EDGE);
      if (k.a > 0) add(p.x - k.w / 2 - EDGE, k.y - RING - EDGE, p.x + k.w / 2 + EDGE, k.y + k.h + EDGE);
      if (st.a > 0) {
        const hw = (st.w / 2 + EDGE) * st.k, hh = (st.h / 2 + EDGE) * st.k;
        add(p.x - hw, st.y - hh, p.x + hw, st.y + hh);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { card: [p.x, g.top + g.ch / 2], amount: [g.label.x, g.label.y], rate: [p.x, g.tag.y + g.tag.h / 2], calendar: [p.x, g.cal.y + g.cal.h / 2], strip: [p.x, g.strip.y] } };
    }
  };
})();
