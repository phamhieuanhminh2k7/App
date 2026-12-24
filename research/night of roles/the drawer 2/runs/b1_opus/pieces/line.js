KINDS["line"] = (function(){
  const names = ["axes", "half", "full", "marked"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mixN = (a, b, u) => a + (b - a) * u;
  const ease = u => u * u * (3 - 2 * u);
  const seg = (s, a, b) => ease(clamp((s - a) / (b - a), 0, 1));
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.replace(/./g, "$&$&"); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16) || 0); };
  const mix = (a, b, u) => { const A = rgb(a), B = rgb(b); return "rgb(" + A.map((v, i) => Math.round(mixN(v, B[i], u))).join(",") + ")"; };
  const lum = h => { const v = rgb(h); return v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11; };
  const front = col => Math.abs(lum(col.paper) - lum(col.ground)) >= Math.abs(lum(col.ink) - lum(col.ground)) ? col.paper : col.ink;
  let mc;
  const wide = (t, size) => {
    if (mc === undefined) { try { mc = document.createElement("canvas").getContext("2d"); } catch (e) { mc = null; } }
    if (!mc) return t.length * size * 0.6;
    mc.font = "bold 100px Arial"; return mc.measureText(t).width * size / 100;
  };
  const fit = (t, w, max) => Math.max(42, Math.min(max, Math.floor(100 * w / Math.max(1, wide(t, 100)))));
  const write = (v, unit) => {
    const dec = Math.min(2, (String(v).split(".")[1] || "").length);
    return (v < 0 ? "-" : "") + unit + Math.abs(v).toFixed(dec).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  };
  const geo = p => {
    const s = clamp(p.s, 0, 3), data = (p.points || []).map(a => [Number(a[0]) || 0, Number(a[1]) || 0, String(a[0])]).sort((a, b) => a[0] - b[0]);
    if (!data.length) data.push([0, 0, ""]);
    const x0 = p.x - p.w * 0.49, x1 = p.x + p.w * 0.49, y0 = p.y - p.h * 0.49, y1 = p.y + p.h * 0.49;
    const first = data[0], last = data[data.length - 1], r = Math.min(p.w, p.h) * 0.028;
    const text = write(last[1], String(p.unit || "")), room = p.w * 0.3, vs = fit(text, room, Math.max(42, Math.min(120, p.h * 0.1))), tw = Math.min(room, wide(text, vs));
    const xl = x0 + 5, xr = x1 - tw - r * 1.8;
    const yw = p.w * 0.4, ys = Math.min(fit(first[2], yw, 60), fit(last[2], yw, 60));
    const axis = y1 - ys * 1.2 - 24, top = y0 + Math.max(r * 3.2, vs * 0.5);
    // the scale starts at zero, unless the values differ so little that nothing would show
    const vals = data.map(d => d[1]), lo0 = Math.min(...vals), hi = Math.max(...vals), span = hi - lo0;
    const lo = lo0 < 0 ? lo0 : (span > 0 && span < hi * 0.15 ? lo0 - span * 0.5 : 0), range = hi - lo || 1, years = last[0] - first[0] || 1;
    const pts = data.map(d => [xl + (xr - xl) * (d[0] - first[0]) / years, axis - (axis - top) * (d[1] - lo) / range]);
    const f = 0.5 * seg(s, 0, 1) + 0.5 * seg(s, 1, 2), xh = xl + (xr - xl) * f, path = [pts[0]];
    if (f >= 1) path.push(...pts.slice(1));
    else for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      if (b[0] <= xh) { path.push(b); continue; }
      const u = (xh - a[0]) / (b[0] - a[0] || 1);
      path.push([xh, mixN(a[1], b[1], u)]); break;
    }
    const end = pts[pts.length - 1], land = seg(s, 2, 2.65), say = seg(s, 2.45, 3);
    const lw = Math.min(yw, wide(last[2], ys)) / 2, from = Math.max(y0 + r * 1.7, end[1] - p.h * 0.16);
    return { s, x0, x1, y0, xl, xr, r, axis, top, pts, path, f, end, land, say, text, room, vs, tw, ys, yw,
      firstYear: data.length > 1 ? first[2] : "", lastYear: last[2], lx: clamp(xr, x0 + lw, x1 - lw), yb: axis + 24 + ys * 0.92,
      dotY: mixN(from, end[1], land), vx: end[0] + r * 1.75, vy: clamp(end[1], y0 + vs * 0.45, axis - vs * 0.45), bottom: axis + 24 + ys * 1.2 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, fg = front(col), n = g.path.length, tip = g.path[n - 1];
      c.save();
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = mix(col.ground, fg, 0.16); c.lineWidth = 3;                 // faint level lines
      for (let i = 1; i <= 4; i++) { const y = g.axis - (g.axis - g.top) * i / 4; c.beginPath(); c.moveTo(g.xl, y); c.lineTo(g.xr, y); c.stroke(); }
      if (g.f > 0) {
        const trace = () => g.path.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
        c.beginPath(); trace(); c.lineTo(tip[0], g.axis); c.lineTo(g.xl, g.axis); c.closePath();
        c.globalAlpha = 0.18; c.fillStyle = col.accent; c.fill();
        c.globalAlpha = clamp(g.f / 0.05, 0, 1);
        c.beginPath(); trace(); c.strokeStyle = col.accent; c.lineWidth = Math.max(8, g.r * 0.5); c.stroke();
        c.globalAlpha = 1;
      }
      c.strokeStyle = fg; c.lineWidth = 8;                                          // the two axes
      c.beginPath(); c.moveTo(g.xl, g.y0 + 4); c.lineTo(g.xl, g.axis); c.lineTo(g.xr + g.r, g.axis); c.stroke();
      c.lineWidth = 5;
      g.pts.forEach(q => { c.beginPath(); c.moveTo(q[0], g.axis); c.lineTo(q[0], g.axis + 14); c.stroke(); });
      c.fillStyle = fg; c.textBaseline = "alphabetic"; c.font = "bold " + g.ys + "px Arial";
      c.textAlign = "left"; c.fillText(g.firstYear, g.x0, g.yb, g.yw);
      c.textAlign = "center"; c.fillText(g.lastYear, g.lx, g.yb, g.yw);
      if (g.land > 0) {
        const on = clamp(g.land / 0.3, 0, 1);
        c.fillStyle = col.accent;
        c.globalAlpha = 0.3 * g.say;
        c.beginPath(); c.arc(g.end[0], g.end[1], g.r * (1.42 + 0.1 * Math.sin((p.t || 0) * 3)), 0, 7); c.fill();
        c.globalAlpha = on;
        c.beginPath(); c.arc(g.end[0], g.dotY, g.r, 0, 7); c.fill();
        c.strokeStyle = fg; c.lineWidth = g.r * 0.26;
        c.beginPath(); c.arc(g.end[0], g.dotY, g.r * 0.87, 0, 7); c.stroke();
      }
      if (g.say > 0) {
        c.globalAlpha = g.say; c.fillStyle = fg; c.textAlign = "left"; c.font = "bold " + g.vs + "px Arial";
        c.fillText(g.text, g.vx - (1 - g.say) * g.r * 0.6, g.vy + g.vs * 0.36, g.room);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), lw = Math.min(g.yw, wide(g.lastYear, g.ys)) / 2;
      let right = Math.max(g.xr + g.r + 4, g.lx + lw);
      if (g.land > 0) right = Math.max(right, g.end[0] + g.r * 1.52);
      if (g.say > 0) right = Math.max(right, g.vx + g.tw);
      return [g.x0, g.y0, right, g.bottom];
    },
    report(p) {
      const g = geo(p), tip = g.path[g.path.length - 1];
      return { state: names[Math.round(g.s)], anchors: { origin: [g.xl, g.axis], tip: [tip[0], tip[1]], last: [g.end[0], g.end[1]], value: [g.vx + g.tw / 2, g.vy] } };
    }
  };
})();
