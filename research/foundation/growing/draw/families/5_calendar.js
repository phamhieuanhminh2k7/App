KINDS["calendar"] = (function(){
  const names = ["now", "flipping", "later"];
  const EDGE = 14, N = 6;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ramp = (s, a, b) => clamp((s - a) / (b - a), 0, 1);
  const rgb = hex => { let h = String(hex).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16)); };
  const lum = hex => { const v = rgb(hex); return 0.299 * v[0] + 0.587 * v[1] + 0.114 * v[2]; };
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
    return { lines, z };
  };
  const write = (c, f, x, y) => {
    c.font = "bold " + f.z + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
    f.lines.forEach((t, i) => c.fillText(t, x, y + (i - (f.lines.length - 1) / 2) * f.z * 1.1));
  };

  const geo = p => {
    const s = clamp(p.s, 0, 2);
    const W = Math.min(p.w * 0.78, p.h * 0.68);
    const BH = W * 0.18, PH = W * 0.95, RING = W * 0.06;
    const top = p.y - (RING + BH + PH) / 2 + RING;
    const pageTop = top + BH;
    const cy = pageTop + PH / 2;
    const dx = (p.w - W) * 0.3;
    const dy = Math.max(0, p.h / 2 - 0.595 * W - EDGE) * 1.2;
    let torn = 0;
    const flying = [];
    for (let i = 0; i < N; i++) {
      const q = ramp(s, 0.1 + i * 0.22, 0.65 + i * 0.22);
      if (q > 0) torn++;
      if (q > 0 && q < 0.999) {
        const dir = i % 2 ? 1 : -1;
        // The first page carries words: it slides off level and full size, so its lines stay apart and readable.
        const lettered = i === 0;
        flying.push({
          i, q,
          x: p.x + dir * dx * q,
          y: cy + dy * q * (lettered ? 0.8 : 1),
          rot: lettered ? 0 : dir * 0.35 * q,
          k: lettered ? 1 : 1 - 0.45 * q,
          a: 1 - ramp(q, 0.55, 1)
        });
      }
    }
    return { s, W, BH, PH, RING, top, pageTop, cy, torn, flying };
  };

  const content = (c, p, g, index) => {
    const room = g.W * 0.84;
    c.fillStyle = lum(p.col.second) > 130 ? p.col.ink : p.col.paper;
    if (index === 0) {
      write(c, wrap(p.start, g.W * 0.23, room, g.PH * 0.7), 0, 0);
    } else if (index === N) {
      const has = String(p.words == null ? "" : p.words).trim() !== "";
      const big = wrap(p.later, g.W * 0.23, room, g.PH * (has ? 0.46 : 0.7));
      write(c, big, 0, has ? -g.PH * 0.18 : 0);
      if (has) write(c, wrap(p.words, g.W * 0.11, room, g.PH * 0.34), 0, g.PH * 0.25);
    }
  };

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, W = g.W;
      const left = p.x - W / 2, r = W * 0.06;
      c.save();
      c.setLineDash([]); c.lineCap = "round"; c.lineJoin = "round";

      const body = () => { c.beginPath(); c.roundRect(left, g.top, W, g.BH + g.PH, r); };
      c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; body(); c.stroke();
      c.fillStyle = col.second; body(); c.fill();
      c.save(); body(); c.clip();
      c.fillStyle = col.accent; c.fillRect(left, g.top, W, g.BH);
      c.restore();

      for (const f of [0.26, 0.74]) {
        const rw = W * 0.07, x = left + W * f - rw / 2;
        const ring = () => { c.beginPath(); c.roundRect(x, g.top - g.RING, rw, g.RING + g.BH * 0.55, rw / 2); };
        c.strokeStyle = col.paper; c.lineWidth = 2 * EDGE; ring(); c.stroke();
        c.fillStyle = col.ink; ring(); c.fill();
      }

      c.save(); c.translate(p.x, g.cy);
      content(c, p, g, g.torn);
      c.restore();

      for (let n = g.flying.length - 1; n >= 0; n--) {
        const f = g.flying[n];
        c.save();
        c.globalAlpha *= f.a;
        c.translate(f.x, f.y); c.rotate(f.rot); c.scale(f.k, f.k);
        const page = () => { c.beginPath(); c.roundRect(-W / 2, -g.PH / 2, W, g.PH, r); };
        const line = 2 * EDGE * ramp(f.q, 0, 0.12);
        if (line > 0.5) { c.strokeStyle = col.paper; c.lineWidth = line / f.k; page(); c.stroke(); }
        c.fillStyle = col.second; page(); c.fill();
        content(c, p, g, f.i);
        c.restore();
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = p.x - g.W / 2 - EDGE, x1 = p.x + g.W / 2 + EDGE;
      let y0 = g.top - g.RING - EDGE, y1 = g.top + g.BH + g.PH + EDGE;
      for (const f of g.flying) {
        const cos = Math.cos(f.rot), sin = Math.abs(Math.sin(f.rot));
        const hw = f.k * (g.W / 2 * cos + g.PH / 2 * sin) + EDGE * ramp(f.q, 0, 0.12);
        const hh = f.k * (g.PH / 2 * cos + g.W / 2 * sin) + EDGE * ramp(f.q, 0, 0.12);
        x0 = Math.min(x0, f.x - hw); x1 = Math.max(x1, f.x + hw);
        y0 = Math.min(y0, f.y - hh); y1 = Math.max(y1, f.y + hh);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return {
        state: names[Math.round(g.s)],
        anchors: {
          page: [p.x, g.cy],
          header: [p.x, g.top + g.BH / 2]
        }
      };
    }
  };
})();
