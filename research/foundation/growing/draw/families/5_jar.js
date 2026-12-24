KINDS["jar"] = (function(){
  const names = ["empty", "part", "full"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const mix = (a, b, v) => { const x = rgb(a), y = rgb(b); return "rgb(" + x.map((n, i) => Math.round(lerp(n, y[i], v))).join(",") + ")"; };
  const em = text => Array.from(text).reduce((n, ch) => n + (/[mwMW@%]/.test(ch) ? 0.95 : /[ilIj.,:;'!| ]/.test(ch) ? 0.34 : /[A-Z]/.test(ch) ? 0.78 : 0.63), 0);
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
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };
  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const jb = T + h - EDGE - 4;
    const jt = T + h * 0.28;
    const H = jb - jt;
    const jw = Math.min(w * 0.78, H * 0.96);
    const lidH = h * 0.055;
    const part = p.level === "low" ? 0.25 : p.level === "high" ? 0.75 : 0.5;
    const level = s <= 1 ? part * ease(s) : lerp(part, 1, ease(ramp(s, 1, 1.85)));

    const label = { f: wrap(p.label, h * 0.1, w * 0.92, h * 0.19), x: p.x, y: T + h * 0.105 };

    const plate = (text, max, high, up, a) => {
      const f = wrap(text, max, jw * 0.78, H * high);
      const y = jb - H * up + 30 * (1 - a);
      return {
        f, a: f.high ? a : 0, x: p.x, y,
        w: Math.min(jw * 0.9, f.wide + 64), h: f.high + 32
      };
    };
    const spot = part === 0.25 ? 0.56 : part === 0.5 ? 0.7 : 0.39;
    const amount = plate(p.amount, h * 0.11, 0.3, spot, ramp(s, 0.45, 0.9) * (1 - ramp(s, 1.05, 1.35)));
    const total = plate(p.total, h * 0.17, 0.42, 0.48, ramp(s, 1.55, 1.95));
    return { s, x: p.x, jt, jb, H, jw, lidH, level, label, amount, total };
  };
  const jarPath = (c, g) => {
    const a = g.x - g.jw / 2, b = g.x + g.jw / 2, H = g.H, n = g.jw * 0.43, sh = g.jt + H * 0.11, r = g.jw * 0.09;
    c.beginPath();
    c.moveTo(g.x - n, g.jt);
    c.lineTo(g.x - n, g.jt + H * 0.035);
    c.quadraticCurveTo(a, g.jt + H * 0.05, a, sh);
    c.lineTo(a, g.jb - r);
    c.quadraticCurveTo(a, g.jb, a + r, g.jb);
    c.lineTo(b - r, g.jb);
    c.quadraticCurveTo(b, g.jb, b, g.jb - r);
    c.lineTo(b, sh);
    c.quadraticCurveTo(b, g.jt + H * 0.05, g.x + n, g.jt + H * 0.035);
    c.lineTo(g.x + n, g.jt);
    c.closePath();
  };
  const lidPath = (c, g) => {
    c.beginPath();
    c.roundRect(g.x - g.jw * 0.46, g.jt - g.lidH, g.jw * 0.92, g.lidH, g.lidH * 0.35);
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      jarPath(c, g); c.stroke();
      lidPath(c, g); c.stroke();

      c.fillStyle = mix(col.ground, col.paper, 0.14);
      jarPath(c, g); c.fill();
      if (g.level > 0) {
        c.save(); jarPath(c, g); c.clip();
        const top = g.jb - g.H * g.level;
        c.fillStyle = col.accent;
        c.fillRect(g.x - g.jw / 2, top, g.jw, g.jb - top);
        c.restore();
      }
      c.fillStyle = col.second;
      lidPath(c, g); c.fill();

      if (g.label.f.lines.length) {
        c.fillStyle = col.paper;
        write(c, g.label.f, g.label.x, g.label.y);
      }

      for (const q of [g.amount, g.total]) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        c.beginPath(); c.roundRect(q.x - q.w / 2, q.y - q.h / 2, q.w, q.h, 28);
        c.fillStyle = col.paper; c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 6; c.stroke();
        c.fillStyle = col.ink;
        write(c, q.f, q.x, q.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.x - g.jw / 2 - EDGE, y0 = g.jt - g.lidH - EDGE, x1 = g.x + g.jw / 2 + EDGE, y1 = g.jb + EDGE;
      const l = g.label;
      if (l.f.lines.length) {
        x0 = Math.min(x0, l.x - l.f.wide / 2);
        x1 = Math.max(x1, l.x + l.f.wide / 2);
        y0 = Math.min(y0, l.y - l.f.high / 2);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          jar: [g.x, g.jt],
          label: [g.label.x, g.label.y],
          level: [g.x, g.jb - g.H * g.level],
          amount: [g.amount.x, g.amount.y],
          total: [g.total.x, g.total.y]
        }
      };
    }
  };
})();
