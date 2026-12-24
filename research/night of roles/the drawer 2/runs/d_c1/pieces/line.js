// 1 STATES: s0 panel, two axes, first and last year; s1 line over half the years; s2 line to the last year; s3 big dot, halo, drop guide, deeper area and a value tag.
// 2 MOVES: the line's tip glides in year position 0-2; 2-3 the dot drops and grows, halo and guide grow, area deepens, tag fades and slides in.
// 3 BOX: s0-s2 panel plus year labels, over 60% wide and about 88% tall; s3 adds halo and tag to the right; box = union of exactly these.
// 4 ANCHORS: tip (end of the drawn line), last (the last data point).
// 5 INPUTS: more points add vertices; big numbers use K/M/B; a long unit squeezes the value into its reserved margin; a flat or tiny series keeps a safe scale.
// 6 LEAST SIZES: years 48 px, value 40-100 px; axes 10 px on a large panel; dot 68 px across.
// 7 DEPTH: panel, line, dot and tag have offset shadows; line and dot have dark and light tones; gridlines and a highlight give detail.
// 8 EDGES: a right margin is reserved for the tag, top room for the dropping dot, data kept above the year labels, and the tag is clamped vertically.
KINDS["line"] = (function(){
  const cl = v => Math.max(0, Math.min(1, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => {
    const h = x => [1, 3, 5].map(i => parseInt(x.slice(i, i + 2), 16));
    const A = h(a), B = h(b);
    return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], t))).join(",") + ")";
  };
  const em = s => Array.from(s).reduce((n, ch) => n + (/[ilI.,:;'|! ]/.test(ch) ? 0.3 : /[mwMW@%]/.test(ch) ? 0.9 : /[A-Z]/.test(ch) ? 0.7 : ch.charCodeAt(0) > 0x2e80 ? 1 : 0.57), 0);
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
    const maxW = p.w * 0.3 - 36;
    const size = Math.max(40, Math.min(100, maxW / em(str)));
    const tw = Math.min(maxW, em(str) * size);
    const vw = tw + 36, vh = size * 1.6;
    const yw0 = em(String(first[0])) * 48, yw1 = em(String(last[0])) * 48;
    const x0 = L + Math.max(34, yw0 / 2 + 4);
    const x1 = L + p.w - Math.max(yw1 / 2 + 4, 52 + vw, 60);
    const yb = T + p.h - 6;
    const y0 = yb - 66, y1 = T + Math.max(136, p.h * 0.13);
    const lo = Math.min(0, ...data.map(d => +d[1]));
    let hi = Math.max(0, ...data.map(d => +d[1]));
    if (hi === lo) hi = lo + 1;
    const span = last[0] - first[0] || 1;
    const low = y0 - 66;
    const pts = data.map(d => [x0 + (x1 - x0) * (d[0] - first[0]) / span, low - (low - y1) * (d[1] - lo) / (hi - lo)]);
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
    const dot = { x: end[0], y: end[1] - (1 - q) * 90, r: lerp(12, 34, q), a: cl(q * 3) };
    const val = { str, size, tw, w: vw, h: vh, x: end[0] + 44 + vw / 2 - (1 - q) * 30, y: Math.max(T + vh / 2, Math.min(y0 - vh / 2 - 12, end[1])), a: q };
    const panel = [x0 - 30, y1 - 30, x1 + 30, y0 + 16];
    return { s, L, T, x0, x1, y0, y1, yb, pts, path, prog, q, dot, val, first, last, yw0, yw1, panel, end };
  }
  function txt(c, s, x, y, px, col, w, base) {
    c.save();
    c.font = "700 " + px + "px sans-serif";
    c.textAlign = "center";
    c.textBaseline = base;
    c.fillStyle = col;
    const m = c.measureText(s).width || 1;
    c.translate(x, y);
    c.scale(w / m, 1);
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
      const disc = (x, y, r, fill) => {
        c.fillStyle = fill;
        c.beginPath();
        c.arc(x, y, r, 0, Math.PI * 2);
        c.fill();
      };
      c.save();
      c.lineCap = "round";
      c.lineJoin = "round";
      const [a0, b0, a1, b1] = o.panel;
      c.fillStyle = "rgba(0,0,0,0.25)";
      c.fillRect(a0 + 8, b0 + 10, a1 - a0, b1 - b0);
      c.fillStyle = mix(col.ground, col.paper, 0.16);
      c.fillRect(a0, b0, a1 - a0, b1 - b0);
      c.fillStyle = mix(col.ground, col.paper, 0.3);
      for (let i = 0; i < 4; i++) c.fillRect(o.x0, lerp(o.y1, o.y0, i / 4), o.x1 - o.x0, 3);
      c.fillStyle = col.paper;
      c.fillRect(o.x0 - 14, o.y1, 10, o.y0 - o.y1 + 14);
      c.fillRect(o.x0 - 14, o.y0 + 4, o.x1 - o.x0 + 14, 10);
      const tip = o.path[o.path.length - 1];
      if (o.path.length > 1) {
        c.save();
        c.globalAlpha = lerp(0.22, 0.55, o.q);
        c.fillStyle = col.accent;
        c.beginPath();
        c.moveTo(o.x0, o.y0);
        o.path.forEach(q => c.lineTo(q[0], q[1]));
        c.lineTo(tip[0], o.y0);
        c.closePath();
        c.fill();
        c.restore();
        stroke(c, o.path, 9, "rgba(0,0,0,0.25)", 16);
        stroke(c, o.path, 0, mix(col.accent, "#000000", 0.25), 18);
        stroke(c, o.path, -3, col.accent, 10);
        disc(tip[0], tip[1], 12 * cl(o.prog * 10), col.accent);
      }
      txt(c, String(o.first[0]), o.x0, o.yb, 48, col.paper, o.yw0, "alphabetic");
      txt(c, String(o.last[0]), o.x1, o.yb, 48, col.paper, o.yw1, "alphabetic");
      if (o.q > 0) {
        const d = o.dot, v = o.val, e = o.end;
        c.globalAlpha = d.a;
        c.fillStyle = col.paper;
        c.fillRect(e[0] - 4, e[1], 8, (o.y0 - e[1]) * o.q);
        c.globalAlpha = 0.4 * o.q;
        disc(e[0], e[1], 56 * o.q, col.paper);
        c.globalAlpha = d.a;
        disc(d.x, d.y + 9, d.r, "rgba(0,0,0,0.25)");
        disc(d.x, d.y, d.r, col.paper);
        disc(d.x, d.y, d.r * 0.76, mix(col.accent, "#000000", 0.25));
        disc(d.x - 2, d.y - 3, d.r * 0.6, col.accent);
        disc(d.x - d.r * 0.22, d.y - d.r * 0.26, d.r * 0.15, "rgba(255,255,255,0.6)");
        c.globalAlpha = v.a;
        const vx = v.x - v.w / 2, vy = v.y - v.h / 2;
        c.fillStyle = "rgba(0,0,0,0.25)";
        c.fillRect(vx + 6, vy + 8, v.w, v.h);
        c.fillStyle = col.paper;
        c.fillRect(vx, vy, v.w, v.h);
        c.fillStyle = col.accent;
        c.fillRect(vx, vy + v.h - 10, v.w, 10);
        txt(c, v.str, v.x, v.y, v.size, col.ink, v.tw, "middle");
      }
      c.restore();
    },
    box(p) {
      const o = layout(p), P = o.panel;
      const b = [Math.min(P[0], o.x0 - o.yw0 / 2), P[1], Math.max(P[2] + 8, o.x1 + o.yw1 / 2), o.yb];
      const add = (x0, y0, x1, y1) => {
        b[0] = Math.min(b[0], x0); b[1] = Math.min(b[1], y0);
        b[2] = Math.max(b[2], x1); b[3] = Math.max(b[3], y1);
      };
      if (o.q > 0.05) {
        const d = o.dot, v = o.val, r = 56 * o.q;
        add(d.x - d.r, d.y - d.r, d.x + d.r, d.y + d.r + 9);
        add(o.end[0] - r, o.end[1] - r, o.end[0] + r, o.end[1] + r);
        add(v.x - v.w / 2, v.y - v.h / 2, v.x + v.w / 2 + 6, v.y + v.h / 2 + 8);
      }
      return b;
    },
    report(p) {
      const o = layout(p);
      return { state: ["axes", "half", "full", "marked"][Math.round(o.s)], anchors: { tip: o.path[o.path.length - 1], last: o.pts[o.pts.length - 1] } };
    }
  };
})();
