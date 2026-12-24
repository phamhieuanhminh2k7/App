KINDS["paysplit"] = (function(){
  const names = ["whole", "taken", "left"];
  const EDGE = 14;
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
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const bw = w * 0.62, H = h * 0.86, smallH = H * 0.25, bigH = H - smallH;
    const away = ease(ramp(s, 0.4, 0.85));
    const gap = h * 0.04 * away;
    const low = Math.max(0, Math.min(h * 0.03, h * 0.05 - EDGE)) * (1 - ease(ramp(s, 0, 0.35)));
    const bottom = T + h * 0.95 + low;
    const small = { x: p.x, y: bottom - smallH, w: bw, h: smallH };
    const big = { x: p.x, y: small.y - gap - bigH, w: bw, h: bigH };

    const label = (text, max, high, x, y, a) => {
      const f = wrap(text, max, bw - 100, high);
      return { f, x, y, w: Math.min(bw - 36, f.wide + 64), h: f.high + 32, a };
    };
    const pay = label(p.payment, Math.min(180, h * 0.16), H * 0.4, p.x, bottom - H / 2, 1 - ramp(s, 0.05, 0.3));
    const first = label(p.first, Math.min(140, h * 0.125), bigH * 0.6, big.x, big.y + bigH / 2, ramp(s, 0.65, 0.95));
    const second = label(p.second, Math.min(120, h * 0.108), smallH - 64, small.x, small.y + smallH / 2, ramp(s, 1.45, 1.85));
    return { s, big, small, pay, first, second, split: ramp(s, 0.4, 0.55), change: ease(ramp(s, 0.2, 0.55)), light: ease(ramp(s, 1, 1.4)) };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      const r = 34, seam = r * g.split;
      const bigPath = () => { c.beginPath(); c.roundRect(g.big.x - g.big.w / 2, g.big.y, g.big.w, g.big.h, [r, r, seam, seam]); };
      const smallPath = () => { c.beginPath(); c.roundRect(g.small.x - g.small.w / 2, g.small.y, g.small.w, g.small.h, [seam, seam, r, r]); };

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      smallPath(); c.stroke();
      bigPath(); c.stroke();
      c.fillStyle = mix(col.third, col.accent, g.light); smallPath(); c.fill();
      c.fillStyle = mix(col.third, col.second, g.change); bigPath(); c.fill();

      for (const q of [g.pay, g.first, g.second]) {
        if (q.a <= 0) continue;
        c.save(); c.globalAlpha *= q.a;
        c.fillStyle = col.paper;
        c.beginPath(); c.roundRect(q.x - q.w / 2, q.y - q.h / 2, q.w, q.h, 28); c.fill();
        c.fillStyle = col.ink; write(c, q.f, q.x, q.y);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), a = g.big, b = g.small;
      return [
        Math.min(a.x - a.w / 2, b.x - b.w / 2) - EDGE,
        a.y - EDGE,
        Math.max(a.x + a.w / 2, b.x + b.w / 2) + EDGE,
        b.y + b.h + EDGE
      ];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          payment: [g.pay.x, g.pay.y],
          first: [g.first.x, g.first.y],
          second: [g.second.x, g.second.y]
        }
      };
    }
  };
})();
