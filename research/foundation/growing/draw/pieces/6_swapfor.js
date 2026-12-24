KINDS["swapfor"] = (function(){
  const names = ["amount", "matched"];
  const EDGE = 14;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const ease = v => v * v * (3 - 2 * v);
  const lerp = (a, b, v) => a + (b - a) * v;
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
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
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const s = clamp(p.s, 0, 1), w = p.w, h = p.h;
    const L = p.x - w / 2, R = p.x + w / 2, T = p.y - h / 2;
    const W = w * 0.76, H = h * 0.36;
    const big = Math.max(1, Math.min((w - 2 * EDGE - 4) / W, h * 0.62 / H));
    const lift = ease(ramp(s, 0, 0.45));
    const k = lerp(big, 1, lift);
    const sy = lerp(p.y, T + h * 0.02 + EDGE + H / 2, lift);
    const amount = wrap(p.amount, H * 0.45, W * 0.88, H * 0.55);
    const per = wrap(p.per, H * 0.2, W * 0.88, H * 0.28);
    const gap = H * 0.04;
    const total = amount.high + gap + per.high;
    const ay = -total / 2 + amount.high / 2;
    const py = total / 2 - per.high / 2;

    const u = Math.min(h * 0.36, (w - 2 * EDGE - 4) / 1.42);
    const base = T + h * 0.83;
    const gx = p.x - u * 0.71;
    const come = ease(ramp(s, 0.45, 0.92));
    const dx = (1 - come) * (R - gx + EDGE + 2);
    const name = wrap(p.name, Math.min(96, h * 0.087), w * 0.92, h * 0.14);
    const ny = T + h * 0.92;
    const na = ramp(s, 0.78, 1);
    return { s, L, R, T, w, h, W, H, k, sy, amount, per, ay, py, u, base, gx, dx, come, name, ny, na };
  };

  const poly = (c, pts) => {
    c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    c.closePath();
  };

  const dinner = (c, g, col) => {
    const u = g.u, x = g.gx + g.dx, b = g.base;
    const P = list => list.map(q => [x + q[0] * u, b - q[1] * u]);
    const bag = P([[0, 0], [0.04, 0.95], [0.12, 1], [0.2, 0.95], [0.29, 1], [0.38, 0.95], [0.47, 1], [0.56, 0.95], [0.61, 0]]);
    const cup = P([[1.14, 0], [1.08, 0.6], [1.42, 0.6], [1.36, 0]]);
    const lid = P([[1.07, 0.58], [1.07, 0.66], [1.13, 0.7], [1.37, 0.7], [1.42, 0.66], [1.42, 0.58]]);
    const food = P([[0.55, 0], [0.47, 0.4], [1.13, 0.4], [1.05, 0]]);
    const top = P([[0.47, 0.4], [0.57, 0.53], [1.03, 0.53], [1.13, 0.4]]);
    const straw = P([[1.24, 0.68], [1.31, 0.93]]);
    const shapes = [bag, cup, lid, food, top];
    const line = () => {
      c.beginPath(); c.moveTo(straw[0][0], straw[0][1]); c.lineTo(straw[1][0], straw[1][1]);
    };

    c.strokeStyle = col.paper;
    c.lineWidth = 2 * EDGE + 18; line(); c.stroke();
    c.lineWidth = 2 * EDGE;
    for (const sh of shapes) { poly(c, sh); c.stroke(); }

    c.strokeStyle = col.accent; c.lineWidth = 18; line(); c.stroke();

    const fill = (sh, colour) => { c.fillStyle = colour; poly(c, sh); c.fill(); };
    fill(bag, mix(col.accent, col.paper, 0.45));
    c.strokeStyle = mix(col.accent, col.ink, 0.35); c.lineWidth = 8;
    c.beginPath();
    c.moveTo(x + 0.05 * u, b - 0.82 * u); c.lineTo(x + 0.565 * u, b - 0.82 * u);
    c.stroke();

    fill(cup, col.third);
    fill(lid, col.paper);

    fill(food, col.second);
    fill(top, col.second);
    c.strokeStyle = col.paper; c.lineWidth = 8;
    for (const sh of [food, top]) { poly(c, sh); c.stroke(); }
    c.fillStyle = col.accent;
    c.beginPath(); c.arc(x + 0.8 * u, b - 0.2 * u, 0.09 * u, 0, Math.PI * 2); c.fill();
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      c.save();
      c.translate(p.x, g.sy); c.scale(g.k, g.k);
      const card = () => { c.beginPath(); c.roundRect(-g.W / 2, -g.H / 2, g.W, g.H, Math.min(36, g.H * 0.12)); };
      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE / g.k; card(); c.stroke();
      c.fillStyle = col.second; card(); c.fill();
      c.fillStyle = lum(col.second) > 130 ? col.ink : col.paper;
      write(c, g.amount, 0, g.ay);
      write(c, g.per, 0, g.py);
      c.restore();

      if (g.come > 0) {
        c.save();
        c.beginPath(); c.rect(g.L, g.T, g.w, g.h); c.clip();
        dinner(c, g, col);
        c.restore();
      }

      if (g.na > 0) {
        c.save(); c.globalAlpha *= g.na;
        c.fillStyle = col.paper;
        write(c, g.name, p.x, g.ny);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      const hw = g.W * g.k / 2 + EDGE, hh = g.H * g.k / 2 + EDGE;
      let x0 = p.x - hw, y0 = g.sy - hh, x1 = p.x + hw, y1 = g.sy + hh;
      const add = (a, b, c, d) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, c); y1 = Math.max(y1, d); };
      const left = g.gx + g.dx - EDGE;
      if (g.come > 0 && left < g.R) add(left, g.base - g.u - EDGE, Math.min(g.R, g.gx + g.dx + g.u * 1.42 + EDGE), g.base + EDGE);
      if (g.na > 0 && g.name.lines.length) add(p.x - g.name.wide / 2, g.ny - g.name.high / 2, p.x + g.name.wide / 2, g.ny + g.name.high / 2);
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          sign: [p.x, g.sy],
          amount: [p.x, g.sy + g.ay * g.k],
          per: [p.x, g.sy + g.py * g.k],
          dinner: [Math.min(g.R, p.x + g.dx), g.base - g.u / 2],
          name: [p.x, g.ny]
        }
      };
    }
  };
})();
