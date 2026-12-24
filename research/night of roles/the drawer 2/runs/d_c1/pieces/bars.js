// 1 STATES: s0 floor and name plates; s1 bars with values above; s2 the biggest bar turns accent; s3 other bars fade and the biggest value is large.
// 2 MOVES: height and count glide over 0-1; colour mixes over 1-2; others dim over 2-3, small values leave in its first half and the big value grows in its second half.
// 3 BOX: width 100% in all states; height runs from floor+plates (s0) to the value tops; box = [left, top of highest thing, right, bottom of the plate shadows].
// 4 ANCHORS: biggest (top middle of the biggest bar), floor (middle of the floor line).
// 5 INPUTS: more or longer names use more plate rows and wrap between words, never cut; big numbers use K/M/B; tiny bars keep 3 px.
// 6 LEAST SIZES: text 40 px; floor 18 px plus 8 px edge; name plates at least 70 px high; bar width at least 90 px for 7 items.
// 7 DEPTH: bars have a lit face, a dark side, a floor shadow and a top highlight; plates and floor have a darker lower edge.
// 8 EDGES: plates and the big value are clamped inside the slot; a head strip is reserved for the big value.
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
  function wrap(text, maxW) {
    const fits = s => em(s) * 40 <= maxW;
    const lines = [];
    let cur = "";
    for (const word of String(text).split(/\s+/).filter(Boolean)) {
      const t = cur ? cur + " " + word : word;
      if (fits(t)) { cur = t; continue; }
      if (cur) lines.push(cur);
      cur = "";
      if (fits(word)) { cur = word; continue; }
      for (const ch of Array.from(word)) {
        if (cur && !fits(cur + ch)) { lines.push(cur); cur = ch; }
        else cur += ch;
      }
    }
    if (cur) lines.push(cur);
    return lines;
  }
  function plates(items, L, W, sp) {
    const n = items.length;
    const longest = Math.max(0, ...items.map(it => Math.max(0, ...String(it[0]).split(/\s+/).map(w => em(w) * 40))));
    for (let k = 1; ; k++) {
      const last = k >= n;
      const maxW = last ? W - 24 : Math.min(W - 24, k * sp - 34);
      const list = items.map((it, i) => {
        const lines = wrap(it[0], maxW);
        const tw = Math.max(0, ...lines.map(s => em(s) * 40));
        const w = Math.min(W, Math.max(tw + 24, sp - 10));
        const cx = L + sp * (i + 0.5);
        return { lines, w, cx, x: Math.max(L + w / 2, Math.min(L + W - w / 2, cx)), row: i % k };
      });
      const clear = list.every((a, i) => i < k || a.x - a.w / 2 >= list[i - k].x + list[i - k].w / 2 + 8);
      if (last || (clear && longest <= maxW && list.every(a => a.lines.length <= 3))) return { list, k: Math.min(k, Math.max(1, n)) };
    }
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
    const sp = p.w / n;
    const pl = plates(items, L, p.w, sp);
    const rowH = [];
    for (let r = 0; r < pl.k; r++) rowH[r] = Math.max(70, ...pl.list.filter(a => a.row === r).map(a => a.lines.length * 46 + 20));
    const rowY = [];
    let namesH = 0;
    rowH.forEach((h, r) => { rowY[r] = namesH; namesH += h + (r < pl.k - 1 ? 10 : 0); });
    const fy = T + p.h - 34 - namesH;
    const H = Math.max(60, fy - (T + 170));
    const max = Math.max(0, ...items.map(it => +it[1] || 0));
    const big = items.findIndex(it => (+it[1] || 0) === max);
    const g = cl(s), q = cl(s - 2);
    const bw = Math.min(220, sp * 0.68);
    const bars = items.map((it, i) => {
      const v = Math.max(0, +it[1] || 0);
      const full = v > 0 ? Math.max(3, H * v / max) : 0;
      return { x: L + sp * (i + 0.5), h: full * g, raw: +it[1] || 0 };
    });
    const vals = bars.map((b, i) => {
      const str = fmt(b.raw * g, p.unit || "");
      let size = 40, w = Math.min(em(str) * 40, sp - 8), x = b.x, a = cl(g * 4);
      const top = fy - b.h - 12;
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
    const bottom = fy + 34 + namesH;
    return { s, L, T, fy, pl, rowH, rowY, bars, vals, big, bw, top, bottom, q };
  }
  return {
    draw(c, p) {
      const o = layout(p), col = p.col;
      c.save();
      o.pl.list.forEach(a => {
        c.fillStyle = mix(col.paper, col.ground, 0.45);
        c.fillRect(a.cx - 3, o.fy + 18, 6, 10 + o.rowY[a.row]);
      });
      c.fillStyle = col.paper;
      c.fillRect(o.L, o.fy, p.w, 18);
      c.fillStyle = mix(col.paper, col.ground, 0.4);
      c.fillRect(o.L, o.fy + 12, p.w, 8);
      o.pl.list.forEach(a => {
        const x = a.x - a.w / 2, y = o.fy + 28 + o.rowY[a.row], h = o.rowH[a.row];
        c.fillStyle = "rgba(0,0,0,0.25)";
        c.fillRect(x, y + 6, a.w, h);
        c.fillStyle = col.paper;
        c.fillRect(x, y, a.w, h);
        c.fillStyle = mix(col.paper, col.ink, 0.18);
        c.fillRect(x, y + h - 7, a.w, 7);
        const first = y + h / 2 - (a.lines.length - 1) * 23;
        a.lines.forEach((line, j) => txt(c, line, a.x, first + j * 46, 40, col.ink, Math.min(a.w - 16, em(line) * 40)));
      });
      o.bars.forEach((b, i) => {
        if (b.h <= 0) return;
        const base = i === o.big ? mix(col.second, col.accent, cl(o.s - 1)) : mix(col.second, col.ground, 0.65 * o.q);
        const x = b.x - o.bw / 2, y = o.fy - b.h;
        c.fillStyle = "rgba(0,0,0," + 0.25 * cl(b.h / 30) + ")";
        c.fillRect(x + 4, o.fy, o.bw + 4, 7);
        c.fillStyle = base;
        c.fillRect(x, y, o.bw, b.h);
        c.fillStyle = "rgba(0,0,0,0.2)";
        c.fillRect(x + o.bw * 0.74, y, o.bw * 0.26, b.h);
        c.fillStyle = "rgba(255,255,255,0.35)";
        c.fillRect(x, y, o.bw, Math.min(8, b.h));
      });
      o.vals.forEach(v => {
        if (v.a <= 0) return;
        c.globalAlpha = v.a;
        txt(c, v.str, v.x, v.y, v.size, col.paper, v.w);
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
