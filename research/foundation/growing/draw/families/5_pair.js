KINDS["pair"] = (function(){
  const names = ["first", "both", "filled"];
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
  const pair = (list, max, room, high) => {
    const a = list || [];
    const sizes = [0, 1].map(i => wrap(a[i], max, room, high)).filter(f => f.lines.length).map(f => f.z);
    const z = sizes.length ? Math.min(...sizes) : max;
    return [0, 1].map(i => wrap(a[i], z, room, high));
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const tall = p.kind === "box" ? false : p.kind === "container";
    const bw = w * (tall ? 0.3 : 0.37);
    const values = pair(p.values, Math.min(140, h * 0.127), w * 0.45, h * 0.2);
    const labels = pair(p.names, Math.min(76, h * 0.07), w * 0.45, h * 0.18);
    const details = pair(p.details, Math.min(66, h * 0.06), bw * 0.84 - 30, h * 0.12);
    const qf = wrap(p.question, Math.min(96, h * 0.087), w * 0.72, h * 0.18);
    const asks = qf.lines.length > 0;

    const headH = Math.max(values[0].high, values[1].high, asks ? qf.high + 40 + 2 * EDGE : 0) + 2 * EDGE + 30;
    const nameH = Math.max(labels[0].high, labels[1].high);
    const low = T + h - 16 - nameH - EDGE - 20;
    const room = Math.max(100, low - (T + 10 + headH));
    const H = Math.min(room / 1.1, bw * (tall ? 2.3 : 1.55));
    const shelf = low - (room - H * 1.1) / 2;

    const move = ease(ramp(s, 0, 0.5));
    const come = ramp(s, 0.45, 0.95);
    const rise = ease(ramp(s, 1.05, 1.85));
    const high = p.levels === "left" ? 0 : 1;

    const item = i => {
      const k = i ? 1 : lerp(1.1, 1, move);
      const iw = bw * k, ih = H * k;
      const over = tall ? 0 : 12;
      const home = p.x + (i ? 1 : -1) * w * 0.25;
      const half = Math.max(iw / 2 + over + EDGE, labels[i].wide / 2, values[i].wide / 2);
      const off = clamp(w / 2 - w * 0.25 - half, 0, 60);
      const x = i ? home + off * (1 - ease(come)) : lerp(p.x, home, move);
      const bottom = shelf, top = bottom - ih;
      const capH = ih * (tall ? 0.09 : 0.14);
      const bodyTop = top + capH, bodyH = bottom - bodyTop;
      const level = (i === high ? 0.88 : 0.3) * rise;
      const d = details[i];
      const tag = { f: d, y: bottom - bodyH * 0.56, w: Math.min(iw - 24, d.wide + 40), h: d.high + 20 };
      const v = values[i], n = labels[i];
      return {
        x, iw, ih, over, top, bottom, capH, bodyTop, bodyH, level, tag,
        a: i ? come : 1,
        value: { f: v, y: top - EDGE - 20 - v.high / 2, a: i ? ramp(s, 0.65, 1) : asks ? ramp(s, 0.55, 0.95) : 1 },
        name: { f: n, y: shelf + EDGE + 20 + n.high / 2 }
      };
    };
    const items = [item(0), item(1)];
    const q = {
      f: qf,
      w: Math.min(w - 2 * EDGE, qf.wide + 60),
      h: qf.high + 40,
      x: items[0].x,
      y: items[0].top - EDGE - 24 - (qf.high + 40) / 2,
      a: asks ? 1 - ramp(s, 0, 0.3) : 0
    };
    return { s, tall, shelf, items, q, left: p.x - w / 2 + 10, right: p.x + w / 2 - 10 };
  };

  const body = (c, g, t) => {
    const L = t.x - t.iw / 2;
    const r = g.tall ? [t.iw * 0.22, t.iw * 0.22, 30, 30] : [8, 8, 22, 22];
    c.roundRect(L, t.bodyTop, t.iw, t.bodyH, r);
  };
  const cap = (c, g, t) => {
    if (g.tall) c.roundRect(t.x - t.iw * 0.23, t.top, t.iw * 0.46, t.capH + 14, 12);
    else c.roundRect(t.x - t.iw / 2 - t.over, t.top, t.iw + 2 * t.over, t.capH, 14);
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = col.paper; c.lineWidth = 14;
      c.beginPath(); c.moveTo(g.left, g.shelf + 7); c.lineTo(g.right, g.shelf + 7); c.stroke();

      g.items.forEach((t, i) => {
        if (t.a <= 0) return;
        c.save(); c.globalAlpha *= t.a;
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
        c.beginPath(); body(c, g, t); c.stroke();
        c.beginPath(); cap(c, g, t); c.stroke();
        c.fillStyle = mix(col.ground, col.paper, 0.18);
        c.beginPath(); body(c, g, t); c.fill();
        if (t.level > 0) {
          c.save();
          c.beginPath(); body(c, g, t); c.clip();
          c.fillStyle = i ? col.second : col.accent;
          c.fillRect(t.x - t.iw / 2, t.bottom - t.bodyH * t.level, t.iw, t.bodyH * t.level);
          c.restore();
        }
        c.fillStyle = col.third;
        c.beginPath(); cap(c, g, t); c.fill();
        const d = t.tag;
        if (d.f.lines.length) {
          c.fillStyle = col.paper;
          c.beginPath(); c.roundRect(t.x - d.w / 2, d.y - d.h / 2, d.w, d.h, 18); c.fill();
          c.fillStyle = col.ink; write(c, d.f, t.x, d.y);
        }
        c.fillStyle = col.paper; write(c, t.name.f, t.x, t.name.y);
        c.restore();
        if (t.value.a > 0) {
          c.save(); c.globalAlpha *= t.value.a;
          c.fillStyle = col.paper; write(c, t.value.f, t.x, t.value.y);
          c.restore();
        }
      });

      const q = g.q;
      if (q.a > 0) {
        c.save(); c.globalAlpha *= q.a;
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
        c.beginPath(); c.roundRect(q.x - q.w / 2, q.y - q.h / 2, q.w, q.h, 30); c.stroke();
        c.fillStyle = col.paper; c.fill();
        c.fillStyle = col.ink; write(c, q.f, q.x, q.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.left - 7, x1 = g.right + 7, y0 = g.shelf, y1 = g.shelf + 14;
      const add = (x, y, hw, hh) => { x0 = Math.min(x0, x - hw); y0 = Math.min(y0, y - hh); x1 = Math.max(x1, x + hw); y1 = Math.max(y1, y + hh); };
      for (const t of g.items) {
        if (t.a > 0) {
          add(t.x, (t.top + t.bottom) / 2, t.iw / 2 + t.over + EDGE, t.ih / 2 + EDGE);
          if (t.name.f.lines.length) add(t.x, t.name.y, t.name.f.wide / 2, t.name.f.high / 2);
        }
        if (t.value.a > 0 && t.value.f.lines.length) add(t.x, t.value.y, t.value.f.wide / 2, t.value.f.high / 2);
      }
      const q = g.q;
      if (q.a > 0) add(q.x, q.y, q.w / 2 + EDGE, q.h / 2 + EDGE);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), a = g.items[0], b = g.items[1];
      return {
        state: names[Math.round(g.s)],
        anchors: {
          first: [a.x, a.bodyTop + a.bodyH / 2],
          second: [b.x, b.bodyTop + b.bodyH / 2],
          firstFill: [a.x, a.bottom - a.bodyH * a.level],
          secondFill: [b.x, b.bottom - b.bodyH * b.level],
          firstValue: [a.x, a.value.y],
          secondValue: [b.x, b.value.y],
          firstName: [a.x, a.name.y],
          secondName: [b.x, b.name.y],
          question: [g.q.x, g.q.y]
        }
      };
    }
  };
})();
