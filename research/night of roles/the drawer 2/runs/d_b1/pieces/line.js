KINDS["line"] = (function(){
  const names = ["axes", "half", "full", "marked"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, k) => a + (b - a) * k;
  const seg = (s, i) => { const k = clamp(s - i, 0, 1); return k * k * (3 - 2 * k); };
  const est = (t, size) => { let n = 0; for (const ch of String(t)) n += ch.charCodeAt(0) > 0x2E80 ? 1 : /[ilIjft.,:;'!| ()\-]/.test(ch) ? 0.37 : /[mwMW%@…]/.test(ch) ? 0.95 : /[A-Z]/.test(ch) ? 0.74 : 0.61; return n * size; };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); };
  const lum = h => { const v = rgb(h); return 0.3 * v[0] + 0.59 * v[1] + 0.11 * v[2]; };
  const textCol = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  const commas = (v, d) => { const a = Math.abs(v).toFixed(d).split("."); a[0] = a[0].replace(/\B(?=(\d{3})+(?!\d))/g, ","); return (v < 0 ? "-" : "") + a.join("."); };
  const fmt = (v, unit) => {
    const full = unit + commas(v, Math.min(2, (String(v).split(".")[1] || "").length));
    if (full.length <= 9) return full;
    const m = Math.abs(v), u = m >= 1e12 ? [1e12, "T"] : m >= 1e9 ? [1e9, "B"] : m >= 1e6 ? [1e6, "M"] : m >= 1e3 ? [1e3, "K"] : null;
    return u ? unit + commas(v / u[0], v % u[0] === 0 ? 0 : 1) + u[1] : full;
  };
  const geo = p => {
    const pts = (p.points || []).map(d => [+d[0], +d[1]]).sort((a, b) => a[0] - b[0]);
    const n = pts.length, first = n ? pts[0] : [0, 0], last = n ? pts[n - 1] : [0, 0];
    const text = fmt(last[1], String(p.unit || ""));
    const size = Math.max(40, Math.min(70, p.w * 0.25 / est(text, 1)));
    const tw = Math.min(p.w * 0.32, est(text, size));
    const x0 = p.x - p.w / 2 + 80, x1 = p.x + p.w / 2 - tw - 60;
    const yt = p.y - p.h / 2 + 60, yb = p.y + p.h / 2 - 110;
    const vals = pts.map(d => d[1]), lo = Math.min(0, ...vals);
    let hi = Math.max(0, ...vals); if (hi <= lo) hi = lo + 1;
    const span = last[0] - first[0] || 1;
    const xy = pts.map(d => [x0 + (x1 - x0) * (d[0] - first[0]) / span, yb - (yb - yt - 60) * (d[1] - lo) / (hi - lo)]);
    const k1 = seg(p.s, 0), k2 = seg(p.s, 1), k3 = seg(p.s, 2);
    const end = lerp(lerp(x0, (x0 + x1) / 2, k1), x1, k2);
    const path = [];
    if (n && end > x0 + 0.5) {
      path.push(xy[0]);
      for (let i = 1; i < n; i++) {
        const a = xy[i - 1], b = xy[i];
        if (b[0] <= end) { path.push(b); continue; }
        const f = (end - a[0]) / (b[0] - a[0] || 1);
        path.push([end, lerp(a[1], b[1], f)]); break;
      }
    }
    const dot = n ? xy[n - 1] : [x1, yb];
    return { n, first, last, text, size, tw, x0, x1, yt, yb, path, dot, k3 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, ink = textCol(col);
      c.save();
      c.strokeStyle = ink; c.lineWidth = 6; c.lineCap = "round"; c.lineJoin = "round";
      c.beginPath(); c.moveTo(g.x0, g.yt); c.lineTo(g.x0, g.yb); c.lineTo(g.x1, g.yb); c.stroke();
      c.fillStyle = ink; c.textAlign = "center"; c.textBaseline = "alphabetic"; c.font = "bold 48px Arial";
      if (g.n) {
        c.beginPath(); c.moveTo(g.x1, g.yb); c.lineTo(g.x1, g.yb + 16); c.moveTo(g.x0, g.yb); c.lineTo(g.x0, g.yb + 16); c.stroke();
        c.fillText(String(g.first[0]), g.x0, g.yb + 70, 140);
        c.fillText(String(g.last[0]), g.x1, g.yb + 70, 140);
      }
      if (g.path.length > 1) {
        c.strokeStyle = col.accent; c.lineWidth = 14;
        c.beginPath(); g.path.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke();
      }
      if (g.n && g.k3 > 0) {
        const fall = (1 - g.k3) * Math.min(120, g.dot[1] - g.yt - 30);
        c.globalAlpha = clamp(g.k3 * 3, 0, 1);
        c.fillStyle = col.accent; c.beginPath(); c.arc(g.dot[0], g.dot[1] - fall, 28, 0, Math.PI * 2); c.fill();
        c.strokeStyle = ink; c.lineWidth = 6; c.stroke();
        c.globalAlpha = clamp(g.k3 * 2 - 1, 0, 1);
        c.fillStyle = ink; c.textAlign = "left"; c.textBaseline = "middle"; c.font = "bold " + g.size + "px Arial";
        c.fillText(g.text, g.dot[0] + 46, g.dot[1], g.tw);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let x0 = g.x0 - 3, x1 = g.x1 + 3, y0 = g.yt - 3, y1 = g.yb + 3;
      if (g.n) {
        x0 = Math.min(x0, g.x0 - Math.min(140, est(g.first[0], 48)) / 2);
        x1 = Math.max(x1, g.x1 + Math.min(140, est(g.last[0], 48)) / 2);
        y1 = g.yb + 82;
        if (g.k3 > 0) x1 = Math.max(x1, g.k3 > 0.5 ? g.dot[0] + 46 + g.tw : g.dot[0] + 31);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p), tip = g.path.length ? g.path[g.path.length - 1] : [g.x0, g.yb];
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: { origin: [g.x0, g.yb], tip: [tip[0], tip[1]], last: [g.dot[0], g.dot[1]] } };
    }
  };
})();
