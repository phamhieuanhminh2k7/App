KINDS["weekjar"] = (function(){
  const names = ["empty", "weekly", "filling", "full", "carded"];
  const EDGE = 14, TICKS = 8;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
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
    c.font = font(f.z); c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 4);
    const grow = ease(ramp(s, 2.55, 3)), low = ease(ramp(s, 3, 3.5));
    const jb = T + h - EDGE - 4;
    const jt = T + h * lerp(lerp(0.39, 0.22, grow), 0.48, low);
    const H = jb - jt;
    const jw = Math.min(w * lerp(lerp(0.68, 0.8, grow), 0.62, low), H * 1.05);
    const lidH = Math.min(h * 0.045, jw * 0.08);
    const level = s <= 1 ? 0.18 * ease(ramp(s, 0.45, 1))
      : s <= 2 ? lerp(0.18, 0.58, ramp(s, 1, 2))
      : lerp(0.58, 1, ease(ramp(s, 2, 2.75)));

    const pill = (text, max, cy, a, extra) => {
      const f = wrap(text, Math.min(max, h * max / 1100), w * 0.82, h * 0.1);
      const pw = clamp(f.wide + 72, extra ? Math.min(w * 0.5, 420) : 0, w - 2 * EDGE);
      return { f, x: p.x, y: T + h * cy + 24 * (1 - a), w: pw, h: f.high + 36 + extra, a };
    };
    const start = pill(p.start, 76, 0.255, 1 - ramp(s, 0.15, 0.45), 0);
    const weekly = pill(p.weekly, 72, 0.255, ramp(s, 0.5, 0.85) * (1 - ramp(s, 2.25, 2.55)), 0);
    const time = pill(p.time, 60, 0.09, ramp(s, 1.25, 1.7) * (1 - ramp(s, 2.25, 2.55)), 34);
    const ticks = ramp(s, 1.4, 2.5) * TICKS;

    const land = ramp(s, 2.65, 3);
    const tf = wrap(p.total, Math.min(170, jw * 0.2), jw * 0.72, H * 0.45);
    const total = {
      f: tf, a: ramp(land, 0, 0.5), k: 1 + 0.12 * (1 - ease(land)),
      x: p.x, y: jt + H * 0.58 - 40 * (1 - ease(land)),
      w: Math.min(jw * 0.86, tf.wide + 56), h: tf.high + 40
    };

    const come = ease(ramp(s, 3.35, 3.9));
    const cw = w * 0.86, ch = h * 0.34;
    const card = {
      x: p.x, y: T + h * 0.21, w: cw, h: ch, kx: lerp(0.7, 1, come), ky: lerp(0.2, 1, come), a: ramp(s, 3.35, 3.6),
      f: wrap(p.card, Math.min(100, h * 0.09), cw - 80, ch * 0.5)
    };
    return { s, jx: p.x, jt, jb, H, jw, lidH, level, start, weekly, time, ticks, total, card };
  };
  const sticker = (c, col, fill, path) => {
    c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
    c.fillStyle = fill; path(); c.fill();
  };
  const jarPath = (c, g) => {
    const a = g.jx - g.jw / 2, b = g.jx + g.jw / 2, H = g.H, n = g.jw * 0.34, sh = g.jt + H * 0.2, r = g.jw * 0.13;
    c.beginPath(); c.moveTo(g.jx - n, g.jt); c.lineTo(g.jx - n, g.jt + H * 0.05);
    c.quadraticCurveTo(a, g.jt + H * 0.08, a, sh); c.lineTo(a, g.jb - r); c.quadraticCurveTo(a, g.jb, a + r, g.jb);
    c.lineTo(b - r, g.jb); c.quadraticCurveTo(b, g.jb, b, g.jb - r); c.lineTo(b, sh);
    c.quadraticCurveTo(b, g.jt + H * 0.08, g.jx + n, g.jt + H * 0.05); c.lineTo(g.jx + n, g.jt);
    c.closePath();
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      sticker(c, col, mix(col.ground, col.paper, 0.14), () => jarPath(c, g));
      if (g.level > 0) {
        c.save(); jarPath(c, g); c.clip();
        const top = g.jb - g.H * 0.94 * g.level;
        c.fillStyle = col.accent; c.fillRect(g.jx - g.jw / 2, top, g.jw, g.jb - top);
        c.restore();
      }
      sticker(c, col, col.second, () => { c.beginPath(); c.roundRect(g.jx - g.jw * 0.39, g.jt - g.lidH, g.jw * 0.78, g.lidH, g.lidH * 0.4); });

      for (const q of [g.start, g.weekly, g.time]) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        const top = q.y - q.h / 2;
        sticker(c, col, col.paper, () => { c.beginPath(); c.roundRect(q.x - q.w / 2, top, q.w, q.h, 28); });
        c.fillStyle = col.ink; write(c, q.f, q.x, top + 18 + q.f.high / 2);
        if (q === g.time) {
          const room = q.w - 56, step = room / TICKS, y = top + q.h - 38;
          for (let i = 0; i < TICKS; i++) {
            const x = q.x - room / 2 + i * step + 4, lit = clamp(g.ticks - i, 0, 1);
            c.fillStyle = mix(col.paper, col.ink, 0.22); c.fillRect(x, y, step - 8, 20);
            if (lit > 0) { c.fillStyle = col.accent; c.fillRect(x, y, (step - 8) * lit, 20); }
          }
        }
        c.restore();
      }

      const t = g.total;
      if (t.a > 0) {
        c.save(); c.globalAlpha *= t.a;
        c.translate(t.x, t.y); c.scale(t.k, t.k);
        sticker(c, col, col.paper, () => { c.beginPath(); c.roundRect(-t.w / 2, -t.h / 2, t.w, t.h, 28); });
        c.fillStyle = col.ink; write(c, t.f, 0, 0);
        c.restore();
      }

      const d = g.card;
      if (d.a > 0) {
        c.save(); c.globalAlpha *= d.a;
        c.translate(d.x, d.y); c.scale(d.kx, d.ky);
        sticker(c, col, col.paper, () => { c.beginPath(); c.roundRect(-d.w / 2, -d.h / 2, d.w, d.h, 36); });
        const r = d.h * 0.12, cy = -d.h * 0.27;
        c.fillStyle = col.accent; c.beginPath(); c.arc(0, cy, r, 0, Math.PI * 2); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = r * 0.24;
        c.beginPath(); c.moveTo(-r * 0.48, cy); c.lineTo(-r * 0.12, cy + r * 0.36); c.lineTo(r * 0.5, cy - r * 0.34); c.stroke();
        c.fillStyle = col.ink; write(c, d.f, 0, d.h * 0.17);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.jx - g.jw / 2 - EDGE, y0 = g.jt - g.lidH - EDGE, x1 = g.jx + g.jw / 2 + EDGE, y1 = g.jb + EDGE;
      const add = (x, y, hw, hh) => { x0 = Math.min(x0, x - hw); y0 = Math.min(y0, y - hh); x1 = Math.max(x1, x + hw); y1 = Math.max(y1, y + hh); };
      for (const q of [g.start, g.weekly, g.time]) if (q.a > 0) add(q.x, q.y, q.w / 2 + EDGE, q.h / 2 + EDGE);
      const t = g.total, d = g.card;
      if (t.a > 0) add(t.x, t.y, (t.w / 2 + EDGE) * t.k, (t.h / 2 + EDGE) * t.k);
      if (d.a > 0) add(d.x, d.y, (d.w / 2 + EDGE) * d.kx, (d.h / 2 + EDGE) * d.ky);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { jar: [g.jx, g.jt], label: [g.weekly.x, g.weekly.y], time: [g.time.x, g.time.y], total: [g.total.x, g.total.y], card: [g.card.x, g.card.y] } };
    }
  };
})();
