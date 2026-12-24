// 1 STATES: s0 pale ring and label; s1 filled arc and percent; s2 the slice stands out; s3 small ring left, very large percent and label right.
// 2 MOVES: sweep and count 0-1; slice offset 1-2; ring shrinks and percent glides and grows 2-3; label fades out below, then in at the right.
// 3 BOX: s0-s2 about 72% wide or the label width, about 80% tall; s3 near 100% wide; box = union of ring samples and text boxes.
// 4 ANCHORS: ring (its centre), percent (centre of the number).
// 5 INPUTS: long labels wrap to 3 or 4 lines then "…"; percent is clamped to 0..100; a tiny percent shows one decimal or two digits.
// 6 LEAST SIZES: text 48 px or more; ring thickness at least 50 px.
// 7 DEPTH: ring and slice have two tones, an offset shadow and a thin highlight.
// 8 EDGES: the slice offset is counted in the ring's margins; the label and percent widths are limited to their columns.
KINDS["ring"] = (function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => {
    const h = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(",") + ")";
  };
  const em = s => Array.from(s).reduce((n, ch) => n + (/[ilI.,:;'|! ]/.test(ch) ? 0.32 : /[mwMW@%…]/.test(ch) ? 0.92 : /[A-Z]/.test(ch) ? 0.72 : ch.charCodeAt(0) > 0x2e80 ? 1 : 0.6), 0) * 1.03;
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
  function layout(p) {
    const s = Math.max(0, Math.min(3, p.s));
    const L = p.x - p.w / 2;
    const pc = Math.max(0, Math.min(100, +p.percent || 0));
    const fill = cl(s), pull = cl(s - 1), q = cl(s - 2);
    const R0 = Math.min(p.w * 0.36, p.h * 0.33), R1 = Math.min(p.w * 0.19, p.h * 0.3);
    const below = wrap(p.label, p.w * 0.96, 56, 3);
    const total = R0 * 2.18 + 36 + below.length * 66;
    const cy0 = p.y - total / 2 + R0 * 1.09;
    const lx = L + R1 * 1.09 + 4;
    const cx = lerp(p.x, lx, q), cy = lerp(cy0, p.y, q), R = lerp(R0, R1, q);
    const colL = lx + R1 * 1.09 + 30, colW = L + p.w - colL, rx = colL + colW / 2;
    const side = wrap(p.label, colW, 48, 4);
    const goal = Math.min(230, colW / em("100%"), p.h * 0.25);
    const blockH = goal + 24 + side.length * 58;
    const ry = p.y - blockH / 2 + goal / 2;
    const v = pc * fill;
    const str = (Number.isInteger(pc) ? String(Math.round(v)) : String(+v.toFixed(pc < 1 ? 2 : 1))) + "%";
    const size = lerp(Math.min(R0 * 0.42, R0 * 1.2 / em("100%")), goal, q);
    const num = { str, size, x: lerp(p.x, rx, q), y: lerp(cy0, ry, q), w: em(str) * size, a: cl(fill * 4) };
    const a0 = -Math.PI / 2, sweep = pc / 100 * Math.PI * 2 * fill;
    const mid = a0 + sweep / 2, d = R * 0.09 * pull;
    const ox = Math.cos(mid) * d, oy = Math.sin(mid) * d;
    const labels = [];
    const a1 = 1 - cl(q / 0.45), a2 = cl((q - 0.55) / 0.45);
    if (a1 > 0) below.forEach((t, i) => labels.push({ t, x: p.x, y: cy0 + R0 * 1.09 + 36 + 33 + i * 66, size: 56, w: em(t) * 56, a: a1 }));
    if (a2 > 0) side.forEach((t, i) => labels.push({ t, x: rx, y: ry + goal / 2 + 24 + 29 + i * 58, size: 48, w: em(t) * 48, a: a2 }));
    return { s, pc, pull, cx, cy, R, a0, sweep, ox, oy, num, labels };
  }
  function band(c, x, y, R, a, b, col) {
    if (b - a <= 0.0001) return;
    c.fillStyle = col;
    c.beginPath();
    c.arc(x, y, R, a, b);
    c.arc(x, y, R * 0.68, b, a, true);
    c.closePath();
    c.fill();
  }
  function txt(c, s, x, y, px, col, w, halo) {
    c.save();
    c.font = "700 " + px + "px sans-serif";
    c.textAlign = "center";
    c.textBaseline = "middle";
    const m = c.measureText(s).width || 1;
    c.translate(x, y);
    c.scale(Math.min(1.06, w / m), 1);
    if (halo) {
      c.strokeStyle = halo;
      c.lineWidth = 8;
      c.lineJoin = "round";
      c.strokeText(s, 0, 0);
    }
    c.fillStyle = col;
    c.fillText(s, 0, 0);
    c.restore();
  }
  return {
    draw(c, p) {
      const o = layout(p), col = p.col, TAU = Math.PI * 2;
      const end = o.a0 + o.sweep;
      const pale = mix(col.paper, col.ground, 0.55);
      c.save();
      if (o.pull < 1) {
        c.globalAlpha = 1 - o.pull;
        band(c, o.cx, o.cy + 9, o.R, 0, TAU, "rgba(0,0,0,0.25)");
        band(c, o.cx, o.cy, o.R, 0, TAU, pale);
        c.globalAlpha = 1;
      }
      band(c, o.cx, o.cy + 9, o.R, end, o.a0 + TAU, "rgba(0,0,0,0.25)");
      band(c, o.cx, o.cy, o.R, end, o.a0 + TAU, pale);
      if (o.pc < 100 || o.sweep < TAU) {
        c.lineWidth = 4;
        c.strokeStyle = "rgba(255,255,255,0.3)";
        c.beginPath();
        c.arc(o.cx, o.cy, o.R * 0.95, end, o.a0 + TAU);
        c.stroke();
      }
      const x = o.cx + o.ox, y = o.cy + o.oy;
      band(c, x, y + 9, o.R, o.a0, end, "rgba(0,0,0,0.25)");
      band(c, x, y, o.R, o.a0, end, col.accent);
      if (o.sweep > 0.0001) {
        c.lineWidth = o.R * 0.09;
        c.strokeStyle = "rgba(0,0,0,0.18)";
        c.beginPath();
        c.arc(x, y, o.R * 0.725, o.a0, end);
        c.stroke();
        c.lineWidth = 5;
        c.strokeStyle = "rgba(255,255,255,0.4)";
        c.beginPath();
        c.arc(x, y, o.R * 0.95, o.a0, end);
        c.stroke();
      }
      if (o.num.a > 0) {
        c.globalAlpha = o.num.a;
        txt(c, o.num.str, o.num.x, o.num.y, o.num.size, col.paper, o.num.w, col.ground);
      }
      o.labels.forEach(l => {
        c.globalAlpha = l.a;
        txt(c, l.t, l.x, l.y, l.size, col.paper, l.w);
      });
      c.restore();
    },
    box(p) {
      const o = layout(p), b = [1e9, 1e9, -1e9, -1e9];
      const add = (x, y) => {
        b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y);
        b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y);
      };
      const arc = (x, y, from, to) => {
        if (to - from <= 0.0001) return;
        for (let i = 0; i <= 180; i++) {
          const a = from + (to - from) * i / 180;
          for (const r of [o.R, o.R * 0.68]) {
            add(x + Math.cos(a) * r, y + Math.sin(a) * r);
            add(x + Math.cos(a) * r, y + Math.sin(a) * r + 9);
          }
        }
      };
      const full = o.a0 + Math.PI * 2;
      if (o.pull < 1) arc(o.cx, o.cy, o.a0, full);
      arc(o.cx, o.cy, o.a0 + o.sweep, full);
      arc(o.cx + o.ox, o.cy + o.oy, o.a0, o.a0 + o.sweep);
      o.labels.concat(o.num.a > 0 ? [o.num] : []).forEach(t => {
        add(t.x - t.w / 2, t.y - t.size / 2);
        add(t.x + t.w / 2, t.y + t.size / 2);
      });
      return b;
    },
    report(p) {
      const o = layout(p);
      return { state: ["empty", "filled", "apart", "beside"][Math.round(o.s)], anchors: { ring: [o.cx, o.cy], percent: [o.num.x, o.num.y] } };
    }
  };
})();
