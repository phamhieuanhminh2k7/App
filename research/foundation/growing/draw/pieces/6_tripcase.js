KINDS["tripcase"] = (function(){
  const names = ["priced", "dated", "paid"];
  const EDGE = 14, BAR = 30, TILT = -0.14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(n + (y[i] - n) * v)).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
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
    const s = clamp(p.s, 0, 2), w = p.w, h = p.h, T = p.y - h / 2, t = p.t || 0;
    const scene = { x0: p.x - w / 2 + EDGE + 4, x1: p.x + w / 2 - EDGE - 4, sea: T + h * 0.40, sand: T + h * 0.55, bottom: T + h * 0.68, amp: h * 0.016 };
    const cw = w * 0.66, top = T + h * 0.17, ch = h * 0.42;
    const box = { x: p.x - cw / 2, y: top, w: cw, h: ch, r: Math.min(56, cw * 0.1) };
    const hand = { w: cw * 0.36, y: T + h * 0.08 };
    const wheel = h * 0.024;

    const tw = w * 0.54, th = h * 0.21, L = h * 0.13;
    const tag = {
      w: tw, h: th, L,
      a: 1 - ramp(s, 0.25, 0.55),
      angle: 0.045 * Math.sin(t * 2.1) + 0.42 * Math.sin(Math.PI * 1.5 * ramp(s, 0, 0.55)),
      lift: -h * 0.03 * ease(ramp(s, 0.25, 0.55)),
      text: wrap(p.price, h * 0.12, tw - 70, th * 0.64),
      ty: L + th * 0.62
    };

    const lw = w * 0.8, lh = h * 0.23;
    const slide = ease(ramp(s, 0.45, 0.95));
    const label = {
      w: lw, h: lh,
      x: p.x + (1 - slide) * Math.max(0, (w - lw) / 2 - EDGE),
      y: T + h * 0.72 + lh / 2,
      a: ramp(s, 0.45, 0.8),
      when: wrap(p.when, h * 0.13, lw - 80, lh - 36),
      later: wrap(p.later, h * 0.13, lw - 80, lh - 36),
      whenA: 1 - ramp(s, 1.15, 1.45),
      laterA: ramp(s, 1.5, 1.8)
    };

    const sw = cw * 0.88, sh = ch * 0.44;
    const land = ramp(s, 1.4, 1.85);
    const stamp = {
      w: sw, h: sh, x: p.x, y: top + ch * 0.52,
      a: ramp(s, 1.4, 1.6),
      k: 1 + 0.4 * (1 - land * land),
      text: wrap(p.stamp, h * 0.14, sw - 80, sh - 50)
    };
    return { s, T, scene, box, hand, wheel, tag, label, stamp };
  };

  const scenePath = (c, q, shift) => {
    const n = 6, step = (q.x1 - q.x0) / n, r = 36;
    c.beginPath();
    c.moveTo(q.x0, q.sea);
    for (let i = 0; i < n; i++) {
      const d = (i % 2 ? 1 : -1) * q.amp * (1.6 + 0.3 * shift);
      c.quadraticCurveTo(q.x0 + step * (i + 0.5), q.sea + d, q.x0 + step * (i + 1), q.sea);
    }
    c.lineTo(q.x1, q.bottom - r); c.quadraticCurveTo(q.x1, q.bottom, q.x1 - r, q.bottom);
    c.lineTo(q.x0 + r, q.bottom); c.quadraticCurveTo(q.x0, q.bottom, q.x0, q.bottom - r);
    c.closePath();
  };
  const rect = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
  const sticker = (c, col, fill, path) => {
    c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
    c.fillStyle = fill; path(); c.fill();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, q = g.scene, b = g.box, shift = Math.sin((p.t || 0) * 1.6);
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      sticker(c, col, col.second, () => scenePath(c, q, shift));
      c.save(); scenePath(c, q, shift); c.clip();
      c.strokeStyle = col.paper; c.lineWidth = 8;
      const span = q.x1 - q.x0;
      for (const [fx, fy] of [[0.04, 0.35], [0.09, 0.72], [0.87, 0.3], [0.83, 0.7]]) {
        const x = q.x0 + span * fx + 6 * shift, y = q.sea + (q.sand - q.sea) * fy, d = span * 0.045;
        c.beginPath(); c.moveTo(x, y);
        c.quadraticCurveTo(x + d / 2, y - 18, x + d, y);
        c.quadraticCurveTo(x + d * 1.5, y + 18, x + d * 2, y);
        c.stroke();
      }
      c.fillStyle = mix("#e6c27e", col.paper, 0.15);
      c.fillRect(q.x0, q.sand, span, q.bottom - q.sand);
      c.restore();

      const handle = () => {
        c.beginPath();
        c.moveTo(p.x - g.hand.w / 2, b.y + 10);
        c.lineTo(p.x - g.hand.w / 2, g.hand.y);
        c.lineTo(p.x + g.hand.w / 2, g.hand.y);
        c.lineTo(p.x + g.hand.w / 2, b.y + 10);
      };
      c.strokeStyle = col.paper; c.lineWidth = BAR + 2 * EDGE; handle(); c.stroke();
      c.strokeStyle = col.third; c.lineWidth = BAR; handle(); c.stroke();

      for (const side of [-1, 1]) {
        sticker(c, col, col.ink, () => { c.beginPath(); c.arc(p.x + side * b.w * 0.32, b.y + b.h + g.wheel * 0.6, g.wheel, 0, 2 * Math.PI); });
      }
      sticker(c, col, col.accent, () => rect(c, b.x, b.y, b.w, b.h, b.r));
      c.fillStyle = col.third;
      for (const fx of [0.18, 0.73]) c.fillRect(b.x + b.w * fx, b.y, b.w * 0.09, b.h);

      const tag = g.tag;
      if (tag.a > 0) {
        c.save(); c.globalAlpha *= tag.a;
        c.translate(p.x, g.hand.y + tag.lift); c.rotate(tag.angle);
        const hw = tag.w / 2, L = tag.L, th = tag.h;
        const shape = () => {
          c.beginPath();
          c.moveTo(-hw, L + th * 0.26); c.lineTo(-tag.w * 0.13, L); c.lineTo(tag.w * 0.13, L);
          c.lineTo(hw, L + th * 0.26); c.lineTo(hw, L + th); c.lineTo(-hw, L + th); c.closePath();
        };
        sticker(c, col, col.paper, shape);
        c.strokeStyle = col.ink; c.lineWidth = 7;
        c.beginPath(); c.moveTo(0, 0); c.lineTo(0, L + th * 0.14); c.stroke();
        c.fillStyle = col.ink;
        c.beginPath(); c.arc(0, L + th * 0.14, th * 0.055, 0, 2 * Math.PI); c.fill();
        write(c, tag.text, 0, tag.ty);
        c.restore();
      }

      const l = g.label;
      if (l.a > 0) {
        c.save(); c.globalAlpha *= l.a;
        sticker(c, col, col.paper, () => rect(c, l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 36));
        c.fillStyle = col.ink;
        for (const [f, a] of [[l.when, l.whenA], [l.later, l.laterA]]) {
          if (a <= 0) continue;
          c.save(); c.globalAlpha *= a; write(c, f, l.x, l.y); c.restore();
        }
        c.restore();
      }

      const m = g.stamp;
      if (m.a > 0) {
        c.save(); c.globalAlpha *= m.a;
        c.translate(m.x, m.y); c.rotate(TILT); c.scale(m.k, m.k);
        sticker(c, col, col.paper, () => rect(c, -m.w / 2, -m.h / 2, m.w, m.h, 30));
        c.strokeStyle = col.ink; c.lineWidth = 10;
        rect(c, -m.w / 2 + 18, -m.h / 2 + 18, m.w - 36, m.h - 36, 18); c.stroke();
        c.fillStyle = col.ink; write(c, m.text, 0, 0);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), q = g.scene;
      let x0 = q.x0 - EDGE, y0 = g.hand.y - BAR / 2 - EDGE, x1 = q.x1 + EDGE, y1 = q.bottom + EDGE;
      const add = (x, y) => { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); };
      const turned = (cx, cy, a, pts) => {
        for (const [u, v] of pts) add(cx + u * Math.cos(a) - v * Math.sin(a), cy + u * Math.sin(a) + v * Math.cos(a));
      };
      const tag = g.tag, l = g.label, m = g.stamp;
      if (tag.a > 0) {
        const hw = tag.w / 2 + EDGE;
        turned(p.x, g.hand.y + tag.lift, tag.angle, [[-hw, tag.L + tag.h * 0.26], [hw, tag.L + tag.h * 0.26], [-hw, tag.L + tag.h + EDGE], [hw, tag.L + tag.h + EDGE], [0, tag.L - EDGE]]);
      }
      if (l.a > 0) {
        add(l.x - l.w / 2 - EDGE, l.y - l.h / 2 - EDGE);
        add(l.x + l.w / 2 + EDGE, l.y + l.h / 2 + EDGE);
      }
      if (m.a > 0) {
        const hw = (m.w / 2 + EDGE) * m.k, hh = (m.h / 2 + EDGE) * m.k;
        turned(m.x, m.y, TILT, [[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          case: [p.x, g.box.y + g.box.h / 2],
          tag: [p.x, g.hand.y + g.tag.ty],
          label: [g.label.x, g.label.y],
          stamp: [g.stamp.x, g.stamp.y]
        }
      };
    }
  };
})();
