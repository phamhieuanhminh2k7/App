KINDS["block"] = (function(){
  const names = ["whole", "taken", "left"];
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
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const w = p.w, h = p.h, T = p.y - h / 2, s = clamp(p.s, 0, 2);
    const bw = lerp(w * 0.66, w * 0.46, ease(ramp(s, 0.12, 0.4)));
    const H = h * 0.86, smallH = H * 0.3, bigH = H - smallH;
    const bottom = T + h * 0.94;
    const gap = h * 0.035 * ease(ramp(s, 0.15, 0.4));
    const aside = ease(ramp(s, 0.4, 0.72));
    const drop = ease(ramp(s, 0.72, 0.98));
    const small = { x: p.x + w * 0.25 * aside, y: bottom - smallH, w: bw, h: smallH };
    const big = { x: p.x - w * 0.25 * aside, y: lerp(small.y - gap - bigH, bottom - bigH, drop), w: bw, h: bigH };

    const label = (text, max, high, q, cy, a) => {
      const f = wrap(text, max, q.w - 76, high);
      return { f, x: q.x, y: cy, w: Math.min(q.w - 32, f.wide + 52), h: f.high + 32, a };
    };
    const whole = { x: p.x, w: bw };
    const pay = label(p.whole, Math.min(200, h * 0.18), H * 0.5, whole, bottom - H / 2, 1 - ramp(s, 0.02, 0.14));
    const first = label(p.first, Math.min(140, h * 0.125), bigH * 0.7, big, big.y + bigH / 2, ramp(s, 0.6, 0.92));
    const second = label(p.second, Math.min(130, h * 0.118), smallH - 60, small, small.y + smallH / 2, ramp(s, 1.4, 1.85));
    return { s, big, small, pay, first, second, split: ramp(s, 0.15, 0.3), change: ease(ramp(s, 0.2, 0.7)), light: ease(ramp(s, 1.05, 1.5)) };
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, a = g.big, b = g.small;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      const r = 34, seam = r * g.split;
      const bigPath = extra => { c.beginPath(); c.roundRect(a.x - a.w / 2, a.y, a.w, a.h + extra, [r, r, seam, seam]); };
      const smallPath = () => { c.beginPath(); c.roundRect(b.x - b.w / 2, b.y, b.w, b.h, [seam, seam, r, r]); };

      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE;
      smallPath(); c.stroke();
      bigPath(0); c.stroke();
      c.fillStyle = mix(col.third, col.accent, g.light); smallPath(); c.fill();
      c.fillStyle = mix(col.third, col.second, g.change); bigPath(g.split > 0 ? 0 : 1.5); c.fill();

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
        Math.min(a.y, b.y) - EDGE,
        Math.max(a.x + a.w / 2, b.x + b.w / 2) + EDGE,
        Math.max(a.y + a.h, b.y + b.h) + EDGE
      ];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          whole: [g.pay.x, g.pay.y],
          first: [g.first.x, g.first.y],
          second: [g.second.x, g.second.y]
        }
      };
    }
  };
})();
