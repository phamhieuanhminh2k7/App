KINDS["agelanes"] = (function(){
  const names = ["first", "second", "stop", "gap"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
  const on = (fill, col) => lum(fill) > 130 ? col.ink : col.paper;
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.76 : 0.63), 0);
  const list = v => (Array.isArray(v) ? v : String(v == null ? "" : v).split(",")).map(t => String(t).trim());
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
  const write = (c, f, x, y, align) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = align; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const s = clamp(p.s, 0, 3), w = p.w, h = p.h;
    const L = p.x - w / 2, R = p.x + w / 2, T = p.y - h / 2;
    const x0 = L + EDGE + 4, xf = R - 50, x1 = lerp(x0, xf, 0.45);
    const H = h * 0.2;
    const who = list(p.names), starts = list(p.starts);
    const grow = ease(ramp(s, 0, 0.85));
    const away = 1 - ramp(s, 2.05, 2.4);

    const lanes = [0, 1].map(i => {
      const x = i ? x1 : x0;
      const y = T + h * (i ? 0.70 : 0.25);
      const end = i ? lerp(x1 + Math.min(60, xf - x1), xf, grow) : xf;
      const room = xf - x - 40;
      return {
        x, y, end,
        a: i ? ramp(s, 0, 0.15) : 1,
        name: wrap(who[i], Math.min(76, h * 0.069), room, h * 0.095),
        ny: T + h * (i ? 0.64 : 0.19),
        na: i ? ramp(s, 0.45, 0.85) : 1,
        start: wrap(starts[i], Math.min(64, h * 0.058), room, h * 0.085),
        sy: T + h * (i ? 0.953 : 0.515),
        sa: (i ? ramp(s, 0.55, 0.95) : 1) * away
      };
    });

    const drop = ease(ramp(s, 1.05, 1.75));
    const finish = { w: Math.min(34, w * 0.04), top: T + h * 0.14, bot: T + h * lerp(0.2, 0.915, drop), a: ramp(s, 1.02, 1.2) };
    const stop = wrap(p.stop, Math.min(76, h * 0.069), w * 0.86, h * 0.11);
    const stopA = ramp(s, 1.5, 1.9) * away;
    const stopY = T + h * 0.065;

    const sweep = ease(ramp(s, 2.15, 2.7));
    const gap = wrap(p.gap, Math.min(112, h * 0.1), x1 - x0 - 36, H - 24);
    const gapA = ramp(s, 2.6, 2.95);
    return { s, L, R, T, w, h, H, x0, x1, xf, lanes, finish, stop, stopA, stopY, sweep, gap, gapA };
  };

  const rr = (c, x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      g.lanes.forEach((l, i) => {
        if (l.a <= 0) return;
        c.save(); c.globalAlpha *= l.a;
        const path = () => rr(c, l.x, l.y, l.end - l.x, g.H, 26);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
        c.fillStyle = i ? col.accent : col.second; path(); c.fill();
        if (!i && g.sweep > 0) {
          const to = lerp(g.x0, g.x1, g.sweep);
          c.save(); path(); c.clip();
          c.fillStyle = col.third;
          c.fillRect(g.x0, l.y, to - g.x0, g.H);
          c.fillStyle = col.paper;
          c.fillRect(to - EDGE / 2, l.y, EDGE, g.H);
          c.restore();
        }
        c.restore();
      });

      g.lanes.forEach(l => {
        c.fillStyle = col.paper;
        if (l.na > 0) {
          c.save(); c.globalAlpha *= l.na;
          write(c, l.name, l.x, l.ny, "left");
          c.restore();
        }
        if (l.sa > 0) {
          c.save(); c.globalAlpha *= l.sa;
          write(c, l.start, l.x - EDGE + 2, l.sy, "left");
          c.restore();
        }
      });

      const f = g.finish;
      if (f.a > 0) {
        c.save(); c.globalAlpha *= f.a;
        const path = () => rr(c, g.xf - f.w / 2, f.top, f.w, f.bot - f.top, 10);
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; path(); c.stroke();
        c.fillStyle = col.third; path(); c.fill();
        c.restore();
      }

      if (g.stopA > 0) {
        c.save(); c.globalAlpha *= g.stopA;
        c.fillStyle = col.paper;
        write(c, g.stop, g.R - EDGE, g.stopY, "right");
        c.restore();
      }

      if (g.gapA > 0) {
        c.save(); c.globalAlpha *= g.gapA;
        c.fillStyle = on(col.third, col);
        write(c, g.gap, (g.x0 + g.x1) / 2, g.lanes[0].y + g.H / 2, "center");
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      const add = (a, b, d, e) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, d); y1 = Math.max(y1, e); };
      const text = (f, a, y) => { if (f.lines.length) add(a, y - f.high / 2, a + f.wide, y + f.high / 2); };
      g.lanes.forEach(l => {
        if (l.a > 0) add(l.x - EDGE, l.y - EDGE, l.end + EDGE, l.y + g.H + EDGE);
        if (l.na > 0) text(l.name, l.x, l.ny);
        if (l.sa > 0) text(l.start, l.x - EDGE + 2, l.sy);
      });
      const f = g.finish;
      if (f.a > 0) add(g.xf - f.w / 2 - EDGE, f.top - EDGE, g.xf + f.w / 2 + EDGE, f.bot + EDGE);
      if (g.stopA > 0) text(g.stop, g.R - EDGE - g.stop.wide, g.stopY);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), a = g.lanes[0], b = g.lanes[1];
      return {
        state: names[Math.round(g.s)],
        anchors: {
          top: [(a.x + a.end) / 2, a.y + g.H / 2],
          lower: [(b.x + b.end) / 2, b.y + g.H / 2],
          finish: [g.xf, (g.finish.top + g.finish.bot) / 2],
          stop: [g.R - EDGE - g.stop.wide / 2, g.stopY],
          gap: [(g.x0 + g.x1) / 2, a.y + g.H / 2]
        }
      };
    }
  };
})();
