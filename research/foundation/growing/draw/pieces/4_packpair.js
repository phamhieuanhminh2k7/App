KINDS["packpair"] = (function(){
  const names = ["looks", "priced", "weighed"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const font = z => "bold " + z + "px Arial";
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
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const shelf = T + h * 0.86;
    const step = 1 - ease(ramp(s, 0.05, 0.55));
    const PH = h * 0.05;
    const lift = PH * ease(ramp(s, 1, 1.35));
    const slide = ease(ramp(s, 1.05, 1.5));
    const swing = ramp(s, 0.45, 1);
    const weigh = ramp(s, 1.45, 1.85);

    const item = i => {
      const big = i === 1, dir = big ? 1 : -1;
      const dx = w * (big ? 0.22 : -0.25);
      const k = big ? 1 + 0.08 * step : 1;
      const baseW = w * (big ? 0.43 : 0.36), baseH = h * (big ? 0.54 : 0.38);
      const bw = baseW * k, bh = baseH * k;
      const x = p.x + dx;
      const bottom = shelf - lift + (big ? h * 0.05 * step : 0);
      const top = bottom - bh;

      const nf = wrap((p.names || [])[i], Math.min(big ? 76 : 66, h * 0.065), baseW * 0.8 - 30, baseH * 0.22);
      const name = { f: nf, y: bottom - bh * 0.15, w: Math.min(bw - 36, Math.max(bw * 0.56, nf.wide + 40)), h: nf.high + 20 };

      const wf = wrap((p.weights || [])[i], Math.min(big ? 130 : 110, h * 0.115), baseW * 0.82 - 30, baseH * 0.27);
      const weight = { f: wf, y: top + bh * 0.52, w: Math.min(bw - 30, wf.wide + 44), h: wf.high + 20, a: ramp(weigh, 0, 0.7), k: lerp(0.8, 1, ease(weigh)) };

      const pf = wrap((p.prices || [])[i], Math.min(112, h * 0.102), w * 0.44 - 50, h * 0.23);
      const th = Math.max(h * 0.22, pf.high + 70);
      const tag = {
        f: pf,
        w: Math.min(w * 0.44, Math.max(w * 0.41, pf.wide + 60)),
        h: th,
        d: th / 2 + 36,
        px: p.x + dir * w * 0.25,
        py: weight.y - weight.h / 2 - 24 - th - 36,
        angle: dir * 0.65 * (1 - ease(swing)) * Math.cos(swing * 4),
        k: lerp(0.6, 1, ease(swing)),
        a: ramp(swing, 0, 0.35)
      };

      const pw = baseW;
      const off = clamp(w / 2 - Math.abs(dx) - pw / 2 - EDGE, 0, 70);
      const plate = { x: x + dir * off * (1 - slide), y: shelf - PH, w: pw, h: PH, a: ramp(s, 1.05, 1.25) };
      return { x, bw, bh, top, bottom, name, weight, tag, plate };
    };
    const items = [item(0), item(1)];

    const lf = wrap(p.looks, Math.min(92, h * 0.082), w * 0.66, h * 0.14);
    const lw = Math.min(w - 2 * EDGE, lf.wide + 70), lh = lf.high + 40;
    const gone = ease(ramp(s, 0, 0.4));
    const label = {
      f: lf, w: lw, h: lh,
      x: Math.min(items[1].x, p.x + w / 2 - lw / 2 - EDGE),
      y: T + h * 0.195 - 40 * gone,
      a: 1 - gone
    };
    return { s, shelf, items, label, left: p.x - w / 2 + 10, right: p.x + w / 2 - 10 };
  };

  const sticker = (c, col, fill, path) => {
    c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
    c.fillStyle = fill; path(); c.fill();
  };
  const rect = (c, x, y, w, h, r) => () => { c.beginPath(); c.roundRect(x, y, w, h, r); };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.strokeStyle = col.paper; c.lineWidth = 14;
      c.beginPath(); c.moveTo(g.left, g.shelf + 7); c.lineTo(g.right, g.shelf + 7); c.stroke();

      for (const q of g.items) {
        const pl = q.plate;
        if (pl.a > 0) {
          c.save(); c.globalAlpha *= pl.a;
          sticker(c, col, col.third, () => {
            c.beginPath();
            c.roundRect(pl.x - pl.w / 2, pl.y, pl.w, pl.h * 0.48, 10);
            c.roundRect(pl.x - pl.w * 0.36, pl.y + pl.h * 0.4, pl.w * 0.72, pl.h * 0.6, 8);
          });
          c.restore();
        }
      }

      for (const q of g.items) {
        const L = q.x - q.bw / 2;
        sticker(c, col, col.second, rect(c, L, q.top, q.bw, q.bh, 22));
        c.fillStyle = col.accent;
        c.beginPath(); c.roundRect(L, q.top, q.bw, q.bh * 0.11, [22, 22, 0, 0]); c.fill();

        const n = q.name;
        c.fillStyle = col.paper; rect(c, q.x - n.w / 2, n.y - n.h / 2, n.w, n.h, 18)(); c.fill();
        c.fillStyle = col.ink; write(c, n.f, q.x, n.y);

        const m = q.weight;
        if (m.a > 0) {
          c.save(); c.globalAlpha *= m.a;
          c.translate(q.x, m.y); c.scale(m.k, m.k);
          c.fillStyle = col.paper; rect(c, -m.w / 2, -m.h / 2, m.w, m.h, 22)(); c.fill();
          c.fillStyle = col.ink; write(c, m.f, 0, 0);
          c.restore();
        }
      }

      for (const q of g.items) {
        const t = q.tag;
        if (t.a <= 0) continue;
        c.save(); c.globalAlpha *= t.a;
        c.translate(t.px, t.py); c.rotate(t.angle); c.scale(t.k, t.k);
        c.strokeStyle = col.paper; c.lineWidth = 10;
        c.beginPath(); c.moveTo(0, 0); c.lineTo(0, t.d - t.h / 2); c.stroke();
        sticker(c, col, col.paper, rect(c, -t.w / 2, t.d - t.h / 2, t.w, t.h, 24));
        c.fillStyle = col.accent;
        c.beginPath(); c.arc(0, t.d - t.h / 2 + 20, 10, 0, Math.PI * 2); c.fill();
        c.fillStyle = col.ink; write(c, t.f, 0, t.d + 12);
        c.restore();
      }

      const l = g.label;
      if (l.a > 0) {
        c.save(); c.globalAlpha *= l.a;
        sticker(c, col, col.paper, rect(c, l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, 30));
        c.fillStyle = col.ink; write(c, l.f, l.x, l.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.left - 7, x1 = g.right + 7, y0 = g.shelf, y1 = g.shelf + 14;
      const add = (a, b) => { x0 = Math.min(x0, a); x1 = Math.max(x1, a); y0 = Math.min(y0, b); y1 = Math.max(y1, b); };
      const span = (a, b, d, e) => { add(a - EDGE, b - EDGE); add(d + EDGE, e + EDGE); };
      for (const q of g.items) {
        span(q.x - q.bw / 2, q.top, q.x + q.bw / 2, q.bottom);
        const pl = q.plate, t = q.tag;
        if (pl.a > 0) span(pl.x - pl.w / 2, pl.y, pl.x + pl.w / 2, pl.y + pl.h);
        if (t.a > 0) {
          const cos = Math.cos(t.angle) * t.k, sin = Math.sin(t.angle) * t.k;
          for (const u of [-t.w / 2 - EDGE, t.w / 2 + EDGE])
            for (const v of [t.d - t.h / 2 - EDGE, t.d + t.h / 2 + EDGE])
              add(t.px + u * cos - v * sin, t.py + u * sin + v * cos);
          add(t.px, t.py - 5);
        }
      }
      const l = g.label;
      if (l.a > 0) span(l.x - l.w / 2, l.y - l.h / 2, l.x + l.w / 2, l.y + l.h / 2);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), a = g.items[0], b = g.items[1];
      return {
        state: names[Math.round(g.s)],
        anchors: {
          small: [a.x, a.top + a.bh / 2],
          big: [b.x, b.top + b.bh / 2],
          looks: [g.label.x, g.label.y],
          smallPrice: [a.tag.px, a.tag.py + a.tag.d],
          bigPrice: [b.tag.px, b.tag.py + b.tag.d],
          smallWeight: [a.x, a.weight.y],
          bigWeight: [b.x, b.weight.y]
        }
      };
    }
  };
})();
