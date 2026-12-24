// 1 STATES: s0 axes with first and last year; s1 line over half the years; s2 line to the last year; s3 big dot with its value.
// 2 MOVES: the line's tip glides in year position 0-2; the dot drops, grows and fades in with its value 2-3.
// 3 BOX: s0-s2 from y axis to last year, over 60% wide and about 90% tall; s3 reaches the value's right edge; box = union of these.
// 4 ANCHORS: tip (end of the drawn line), last (the last data point).
// 5 INPUTS: more points add vertices; big numbers use K/M/B; a long unit squeezes the value into its reserved margin; a flat or tiny series keeps a safe scale.
// 6 LEAST SIZES: years 48 px, value 72 px (at least 40 px); dot 52 px across.
// 7 DEPTH: line and dot have a dark and a light tone, an offset shadow and a highlight; a soft area lies under the line.
// 8 EDGES: a right margin is reserved for the value, top room for the dropping dot, and the value is clamped vertically.
KINDS["line"] = (function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => {
    const h = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(",") + ")";
  };
  const em = s => Array.from(s).reduce((n, ch) => n + (/[ilI.,:;'|! ]/.test(ch) ? 0.32 : /[mwMW@%]/.test(ch) ? 0.92 : /[A-Z]/.test(ch) ? 0.72 : ch.charCodeAt(0) > 0x2e80 ? 1 : 0.6), 0) * 1.03;
  const fmt = (v, u) => {
    let a = Math.abs(v), suf = "";
    for (const [d, x] of [[1e12, "T"], [1e9, "B"], [1e6, "M"], [1e4, "K"]]) {
      if (a >= d * 0.9995) { a /= x === "K" ? 1e3 : d; suf = x; break; }
    }
    const t = a >= 1000 ? Math.round(a).toLocaleString("en-US") : a >= 100 ? String(Math.round(a)) : a >= 1 || a === 0 ? String(+a.toFixed(1)) : String(+a.toPrecision(2));
    return (v < 0 ? "-" : "") + u + t + suf;
  };
  function layout(p) {
    const s = Math.max(0, Math.min(3, p.s));
    const L = p.x - p.w / 2, T = p.y - p.h / 2;
    const data = p.points && p.points.length ? p.points : [[0, 0]];
    const first = data[0], last = data[data.length - 1];
    const str = fmt(+last[1], p.unit || "");
    const maxW = p.w * 0.3;
    const size = Math.max(40, Math.min(72, maxW / em(str)));
    const vw = Math.min(maxW, em(str) * size);
    const yw0 = em(String(first[0])) * 48, yw1 = em(String(last[0])) * 48;
    const x0 = L + Math.max(20, yw0 / 2);
    const x1 = L + p.w - Math.max(yw1 / 2, 44 + vw);
    const y0 = T + p.h - 110, y1 = T + p.h * 0.1;
    const lo = Math.min(0, ...data.map(d => +d[1]));
    let hi = Math.max(0, ...data.map(d => +d[1]));
    if (hi === lo) hi = lo + 1;
    const span = last[0] - first[0] || 1;
    const pts = data.map(d => [x0 + (x1 - x0) * (d[0] - first[0]) / span, y0 - 24 - (y0 - 24 - y1) * (d[1] - lo) / (hi - lo)]);
    const prog = s <= 1 ? 0.5 * s : 0.5 + 0.5 * cl(s - 1);
    const tx = x0 + (x1 - x0) * prog;
    const path = [pts[0]];
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      if (b[0] <= tx) path.push(b);
      else {
        if (a[0] < tx) path.push([tx, lerp(a[1], b[1], (tx - a[0]) / (b[0] - a[0]))]);
        break;
      }
    }
    const q = cl(s - 2), end = pts[pts.length - 1];
    const dot = { x: end[0], y: end[1] - (1 - q) * 60, r: lerp(11, 26, q), a: cl(q * 3) };
    const val = { str, size, w: vw, x: end[0] + 42 + vw / 2, y: Math.max(T + size / 2, Math.min(y0 - size / 2 - 8, end[1])), a: q };
    return { s, L, T, x0, x1, y0, y1, pts, path, prog, q, dot, val, first, last, yw0, yw1 };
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
  function stroke(c, path, dy, col, width) {
    c.strokeStyle = col;
    c.lineWidth = width;
    c.beginPath();
    path.forEach((q, i) => i ? c.lineTo(q[0], q[1] + dy) : c.moveTo(q[0], q[1] + dy));
    c.stroke();
  }
  return {
    draw(c, p) {
      const o = layout(p), col = p.col;
      c.save();
      c.lineCap = "round";
      c.lineJoin = "round";
      c.fillStyle = mix(col.ink, col.ground, 0.15);
      c.fillRect(o.x0 - 14, o.y1, 10, o.y0 - o.y1 + 14);
      c.fillRect(o.x0 - 14, o.y0 + 4, o.x1 - o.x0 + 14, 10);
      const tip = o.path[o.path.length - 1];
      if (o.path.length > 1) {
        c.save();
        c.globalAlpha = 0.16;
        c.fillStyle = col.accent;
        c.beginPath();
        c.moveTo(o.x0, o.y0);
        o.path.forEach(q => c.lineTo(q[0], q[1]));
        c.lineTo(tip[0], o.y0);
        c.closePath();
        c.fill();
        c.restore();
        stroke(c, o.path, 9, "rgba(0,0,0,0.2)", 14);
        stroke(c, o.path, 0, mix(col.accent, "#000000", 0.25), 16);
        stroke(c, o.path, -3, col.accent, 9);
        c.fillStyle = col.accent;
        c.beginPath();
        c.arc(tip[0], tip[1], 12 * cl(o.prog * 10), 0, Math.PI * 2);
        c.fill();
      }
      txt(c, String(o.first[0]), o.x0, o.y0 + 54, 48, col.ink, o.yw0);
      txt(c, String(o.last[0]), o.x1, o.y0 + 54, 48, col.ink, o.yw1);
      if (o.q > 0) {
        const d = o.dot;
        c.globalAlpha = d.a;
        const disc = (dx, dy, r, fill) => {
          c.fillStyle = fill;
          c.beginPath();
          c.arc(d.x + dx, d.y + dy, r, 0, Math.PI * 2);
          c.fill();
        };
        disc(0, 9, d.r, "rgba(0,0,0,0.25)");
        disc(0, 0, d.r, mix(col.accent, "#000000", 0.25));
        disc(-2, -3, d.r * 0.8, col.accent);
        disc(-d.r * 0.3, -d.r * 0.35, d.r * 0.2, "rgba(255,255,255,0.6)");
        c.globalAlpha = o.val.a;
        txt(c, o.val.str, o.val.x, o.val.y, o.val.size, col.ink, o.val.w);
      }
      c.restore();
    },
    box(p) {
      const o = layout(p);
      const b = [Math.min(o.x0 - 14, o.x0 - o.yw0 / 2), o.y1, Math.max(o.x1, o.x1 + o.yw1 / 2), o.y0 + 78];
      const add = (x0, y0, x1, y1) => {
        b[0] = Math.min(b[0], x0); b[1] = Math.min(b[1], y0);
        b[2] = Math.max(b[2], x1); b[3] = Math.max(b[3], y1);
      };
      if (o.q > 0) {
        const d = o.dot, v = o.val;
        add(d.x - d.r, d.y - d.r, d.x + d.r, d.y + d.r + 9);
        add(v.x - v.w / 2, v.y - v.size / 2, v.x + v.w / 2, v.y + v.size / 2);
      }
      return b;
    },
    report(p) {
      const o = layout(p);
      return { state: ["axes", "half", "full", "marked"][Math.round(o.s)], anchors: { tip: o.path[o.path.length - 1], last: o.pts[o.pts.length - 1] } };
    }
  };
})();
