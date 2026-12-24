KINDS["bars"] = (function(){
  const names = ["axis", "grown", "biggest", "alone"];
  const cl = v => Math.max(0, Math.min(1, v));
  const ease = t => t * t * (3 - 2 * t);
  const rgb = h => { let s = String(h).replace("#", ""); if (s.length === 3) s = s.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(s.slice(i, i + 2), 16)); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(v + (B[i] - v) * t)).join(",") + ")"; };
  const lum = h => { const a = rgb(h); return a[0] * 0.3 + a[1] * 0.59 + a[2] * 0.11; };
  const fore = col => Math.abs(lum(col.ink) - lum(col.ground)) > Math.abs(lum(col.paper) - lum(col.ground)) ? col.ink : col.paper;
  const font = s => "bold " + s + "px Arial";
  const decimals = v => Math.min(2, (String(v).split(".")[1] || "").length);
  const geo = p => {
    const items = (p.items || []).map(d => [String(d[0]), Number(d[1]) || 0]);
    const n = Math.max(1, items.length), L = p.x - p.w / 2, T = p.y - p.h / 2;
    const floor = T + p.h - 130, max = Math.max(1e-9, ...items.map(d => d[1]));
    const col = (p.w - 20) / n;
    let big = 0; items.forEach((d, i) => { if (d[1] > items[big][1]) big = i; });
    return { items, n, L, T, floor, max, col, big, H: floor - T - 290 };
  };
  const full = (p, v, d) => (v < 0 ? "-" : "") + String(p.unit || "") + Math.abs(v).toFixed(d);
  const short = (p, v) => {
    const a = Math.abs(v), k = a >= 1e9 ? [1e9, "B"] : a >= 1e6 ? [1e6, "M"] : a >= 1e3 ? [1e3, "k"] : [1, ""];
    return (v < 0 ? "-" : "") + String(p.unit || "") + Number((a / k[0]).toPrecision(3)) + k[1];
  };
  const wrap = (c, text, room) => {
    if (c.measureText(text).width <= room) return [text];
    const words = text.split(/\s+/), lines = [];
    let cur = "";
    for (let word of words) {
      const t = cur ? cur + " " + word : word;
      if (c.measureText(t).width <= room) { cur = t; continue; }
      if (cur) lines.push(cur);
      cur = "";
      for (const ch of word) {
        if (c.measureText(cur + ch).width > room && cur) { lines.push(cur); cur = ch; } else cur += ch;
      }
    }
    if (cur) lines.push(cur);
    if (lines.length > 2) {
      let last = lines[1];
      while (last.length > 1 && c.measureText(last + "…").width > room) last = last.slice(0, -1);
      return [lines[0], last + "…"];
    }
    return lines;
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = fore(col);
      const grow = ease(cl(p.s)), hi = ease(cl(p.s - 1)), alone = ease(cl(p.s - 2));
      c.save();
      c.textAlign = "center"; c.textBaseline = "middle";
      const room = g.col - 10;
      let ns = 48;
      c.font = font(ns);
      while (ns > 40 && g.items.some(d => c.measureText(d[0]).width > room)) { ns -= 2; c.font = font(ns); }
      c.font = font(40);
      const compact = g.items.some(d => c.measureText(full(p, d[1], decimals(d[1]))).width > g.col - 8);
      const label = (d, v) => compact ? short(p, v) : full(p, v, decimals(d[1]));
      let vs = 52;
      c.font = font(vs);
      while (vs > 40 && g.items.some(d => c.measureText(label(d, d[1])).width > g.col - 8)) { vs -= 2; c.font = font(vs); }
      const order = g.items.map((d, i) => i).filter(i => i !== g.big);
      if (g.items.length) order.push(g.big);
      for (const i of order) {
        const d = g.items[i], isBig = i === g.big, cx = g.L + 10 + g.col * (i + 0.5);
        const dim = isBig ? 1 : 1 - 0.72 * alone;
        const bh = g.H * Math.max(0, d[1]) / g.max * grow, bw = Math.min(g.col * 0.68, 200);
        c.globalAlpha = dim;
        if (bh > 0.5) {
          c.fillStyle = isBig ? mix(col.second, col.accent, hi) : col.second;
          c.beginPath(); c.roundRect(cx - bw / 2, g.floor - bh, bw, bh, [Math.min(14, bh / 2), Math.min(14, bh / 2), 0, 0]); c.fill();
        }
        c.fillStyle = fg; c.font = font(ns);
        wrap(c, d[0], room).forEach((line, k) => c.fillText(line, cx, g.floor + 44 + k * (ns + 4)));
        if (grow > 0.001) {
          const text = label(d, grow >= 0.999 ? d[1] : d[1] * grow);
          let size = vs, x = cx, y = g.floor - bh - 40;
          if (isBig && alone > 0) {
            c.font = font(150);
            const bigSize = Math.max(vs, Math.min(150, Math.floor(150 * (p.w - 40) / c.measureText(label(d, d[1])).width)));
            size = vs + (bigSize - vs) * alone * alone;
            c.font = font(size);
            const half = c.measureText(text).width / 2;
            const tx = Math.max(g.L + half + 6, Math.min(g.L + p.w - half - 6, cx));
            const m = Math.min(1, alone * 1.8);
            x = cx + (tx - cx) * alone;
            x = Math.max(g.L + half + 2, Math.min(g.L + p.w - half - 2, x));
            y += (g.T + 100 - y) * m;
          }
          c.font = font(size);
          const half = c.measureText(text).width / 2;
          x = Math.max(g.L + half + 2, Math.min(g.L + p.w - half - 2, x));
          c.globalAlpha = dim * cl(grow * 3);
          c.fillText(text, x, y);
        }
      }
      c.globalAlpha = 1;
      c.fillStyle = fg; c.fillRect(g.L + 4, g.floor - 3, p.w - 8, 7);
      c.restore();
    },
    box(p) {
      const g = geo(p), grow = ease(cl(p.s)), alone = ease(cl(p.s - 2));
      let top = g.floor - 3;
      if (grow > 0.001) top = g.floor - g.H * grow - 68;
      top += (g.T + 24 - top) * Math.min(1, alone * 1.8);
      const two = g.items.some(d => d[0].length * 24 > g.col - 10);
      return [g.L + 4, top, g.L + p.w - 4, g.floor + (two ? 124 : 72)];
    },
    report(p) {
      const g = geo(p), cx = g.L + 10 + g.col * (g.big + 0.5);
      return { state: names[Math.round(Math.max(0, Math.min(3, p.s)))], anchors: { biggest: [cx, g.floor - g.H * cl(p.s)], floor: [p.x, g.floor] } };
    }
  };
})();
