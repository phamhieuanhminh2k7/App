// 1 STATES: s0 floor and names; s1 bars with values above; s2 the biggest bar turns accent; s3 other bars fade and the biggest value is large.
// 2 MOVES: height and count glide 0-1; colour mixes 1-2; others dim over 2-3, small values leave in its first half and the big value grows in its second half.
// 3 BOX: width 100% in all states; height runs from floor+names (s0) to the value tops; box = [left, top of highest thing, right, bottom of names].
// 4 ANCHORS: biggest (top middle of the biggest bar), floor (middle of the floor line).
// 5 INPUTS: more items narrow the columns; long names stagger on two rows, wrap to 3 lines, then end in "…"; big numbers use K/M/B; tiny bars keep 3 px.
// 6 LEAST SIZES: text 40 px; bar width at least 60 px for 7 items.
// 7 DEPTH: bars have a lit face and a dark side, a shadow on the floor slab and a top highlight.
// 8 EDGES: end names fit their column room; the big value is clamped inside the slot; a head strip is reserved for it.
KINDS["bars"] = (function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => {
    const h = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(",") + ")";
  };
  const em = s => Array.from(s).reduce((n, ch) => n + (/[ilI.,:;'|! ]/.test(ch) ? 0.32 : /[mwMW@%…]/.test(ch) ? 0.92 : /[A-Z]/.test(ch) ? 0.72 : ch.charCodeAt(0) > 0x2e80 ? 1 : 0.6), 0) * 1.03;
  const fmt = (v, u) => {
    let a = Math.abs(v), suf = "";
    for (const [d, x] of [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e4, "K"]]) {
      if (a >= d * 0.9995) { a /= x === "K" ? 1e3 : d; suf = x; break; }
    }
    const t = a >= 100 ? String(Math.round(a)) : a >= 1 || a === 0 ? String(+a.toFixed(1)) : String(+a.toPrecision(2));
    return (v < 0 ? "-" : "") + u + (suf === "" && a >= 1000 ? Math.round(a).toLocaleString("en-US") : t) + suf;
  };
  function wrap(text, maxW, px, max) {
    const fits = s => em(s) * px <= maxW;
    const lines = [];
    let cur = "";
    for (const word of String(text).split(/\s+/).filter(Boolean)) {
      const t = cur ? cur + " " + word : word;
      if (fits(t)) { cur = t; continue; }
      if (cur) lines.push(cur);
      cur = "";
      for (const ch of Array.from(word)) {
        if (cur && !fits(cur + ch)) { lines.push(cur); cur = ch; }
        else cur += ch;
      }
    }
    if (cur) lines.push(cur);
    if (lines.length > max) {
      lines.length = max;
      let last = lines[max - 1];
      while (last && !fits(last + "…")) last = last.slice(0, -1);
      lines[max - 1] = last + "…";
    }
    return lines;
  }
  function txt(c, s, x, y, px, col, w) {
    c.save();
    c.font = "700 " + px + "px sans-serif";
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillStyle = col;
    const m = c.measureText(s).width || 1;
    c.translate(x, y);
    c.scale(Math.min(1.06, w / m), 1);
    c.fillText(s, 0, 0);
    c.restore();
  }
  function layout(p) {
    const s = Math.max(0, Math.min(3, p.s));
    const L = p.x - p.w / 2, T = p.y - p.h / 2;
    const items = p.items || [], n = Math.max(1, items.length);
    const stag = n > 2 && items.some(it => em(String(it[0])) * 40 > p.w / n - 12);
    const sp = stag ? p.w / (n + 1) : p.w / n;
    const nw = stag ? 2 * sp - 14 : sp - 14;
    const names = items.map(it => wrap(it[0], nw, 40, 3));
    const block = Math.max(1, ...names.map(a => a.length)) * 46;
    const fy = T + p.h - 26 - (stag ? block * 2 + 8 : block);
    const H = fy - (T + 170);
    const max = Math.max(0, ...items.map(it => +it[1] || 0));
    const big = items.findIndex(it => (+it[1] || 0) === max);
    const g = cl(s), q = cl(s - 2);
    const bw = Math.min(220, sp * 0.68);
    const bars = items.map((it, i) => {
      const v = Math.max(0, +it[1] || 0);
      const full = v > 0 ? Math.max(3, H * v / max) : 0;
      return { x: stag ? L + sp * (i + 1) : L + sp * (i + 0.5), h: full * g, raw: +it[1] || 0 };
    });
    const vals = bars.map((b, i) => {
      const str = fmt(b.raw * g, p.unit || "");
      let size = 40, w = Math.min(em(str) * 40, sp - 8), x = b.x, a = cl(g * 4), top = fy - b.h - 12;
      if (i === big) {
        const k = cl(q * 2 - 1);
        const goal = Math.max(52, Math.min(130, p.w * 0.9 / Math.max(1, em(str))));
        size = lerp(40, goal, k);
        w = Math.min(lerp(w, em(str) * goal, k), p.w);
        x = Math.max(L + w / 2, Math.min(L + p.w - w / 2, b.x));
      } else a *= 1 - cl(q * 2);
      return { str, size, w, x, y: top - size / 2, a };
    });
    let top = fy;
    bars.forEach((b, i) => {
      if (b.h > 0) top = Math.min(top, fy - b.h);
      if (vals[i].a > 0) top = Math.min(top, vals[i].y - vals[i].size / 2);
    });
    const bottom = fy + 26 + (stag && n > 1 ? block * 2 + 8 : block);
    return { s, L, T, fy, stag, sp, nw, names, block, bars, vals, big, bw, top, bottom, q };
  }
  return {
    draw(c, p) {
      const o = layout(p), col = p.col;
      c.save();
      c.fillStyle = mix(col.ink, col.ground, 0.15);
      c.fillRect(o.L, o.fy, p.w, 14);
      c.fillStyle = mix(col.ink, col.ground, 0.55);
      c.fillRect(o.L, o.fy + 9, p.w, 5);
      o.bars.forEach((b, i) => {
        const nameTop = o.fy + 26 + (o.stag && i % 2 ? o.block + 8 : 0);
        if (o.stag && i % 2) {
          c.fillStyle = mix(col.ink, col.ground, 0.6);
          c.fillRect(b.x - 2, o.fy + 14, 4, 10);
        }
        o.names[i].forEach((line, j) => txt(c, line, b.x, nameTop + 23 + j * 46, 40, col.ink, Math.min(o.nw, em(line) * 40)));
        if (b.h <= 0) return;
        let base = col.second;
        if (i === o.big) base = mix(col.second, col.accent, cl(o.s - 1));
        else base = mix(col.second, col.ground, 0.65 * o.q);
        const hex = i === o.big ? null : base;
        const x = b.x - o.bw / 2, y = o.fy - b.h;
        c.fillStyle = "rgba(0,0,0," + 0.25 * cl(b.h / 30) + ")";
        c.fillRect(x + 4, o.fy, o.bw + 4, 7);
        c.fillStyle = hex || base;
        c.fillRect(x, y, o.bw, b.h);
        c.fillStyle = "rgba(0,0,0,0.2)";
        c.fillRect(x + o.bw * 0.74, y, o.bw * 0.26, b.h);
        c.fillStyle = "rgba(255,255,255,0.35)";
        c.fillRect(x, y, o.bw, Math.min(8, b.h));
      });
      o.vals.forEach(v => {
        if (v.a <= 0) return;
        c.globalAlpha = v.a;
        txt(c, v.str, v.x, v.y, v.size, col.ink, v.w);
      });
      c.restore();
    },
    box(p) {
      const o = layout(p);
      return [o.L, o.top, o.L + p.w, o.bottom];
    },
    report(p) {
      const o = layout(p), b = o.bars[o.big];
      return { state: ["axis", "grown", "biggest", "alone"][Math.round(o.s)], anchors: { biggest: b ? [b.x, o.fy - b.h] : [p.x, o.fy], floor: [p.x, o.fy] } };
    }
  };
})();
