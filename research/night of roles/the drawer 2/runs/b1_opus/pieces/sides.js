KINDS["sides"] = (function(){
  const names = ["plain", "first", "both", "counted"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ph = (s, a, b) => { const t = clamp((s - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.split("").map(a => a + a).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, "0")).join(""); };
  const lum = h => { const a = rgb(h); return 0.299 * a[0] + 0.587 * a[1] + 0.114 * a[2]; };
  const on = (bg, col) => Math.abs(lum(bg) - lum(col.ink)) >= Math.abs(lum(bg) - lum(col.paper)) ? col.ink : col.paper;
  const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const sideOf = q => Number(q[3]) === 1 ? 1 : 0;
  const geo = p => {
    const s = clamp(p.s, 0, 3), x0 = p.x - p.w / 2, y0 = p.y - p.h / 2, band = Math.max(p.h * 0.26, 170), pl = p.places || [];
    const M = { x: x0 + 6, y: y0 + band / 2 * (1 + ph(s, 2, 2.5)), w: p.w - 12, h: p.h - band - 34 };
    const pts = pl.map(q => [M.x + M.w * (0.12 + 0.76 * q[1]), M.y + M.h * (0.12 + 0.76 * q[2])]);
    return { s, x0, y0, band, M, pl, pts, u: Math.min(p.w / 960, p.h / 1100) };
  };
  const coast = (M, pts) => {
    const N = 72, cx = M.x + M.w / 2, cy = M.y + M.h / 2, P = [], m = 0.12 * Math.min(M.w, M.h);
    for (let i = 0; i < N; i++) {
      const a = i / N * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const lim = Math.pow(Math.pow(Math.abs(ca / (M.w * 0.49)), 8) + Math.pow(Math.abs(sa / (M.h * 0.49)), 8), -1 / 8);
      let r = 1 / Math.hypot(ca / (M.w * 0.44), sa / (M.h * 0.44)) * (1 + 0.06 * Math.sin(3 * a + 1) + 0.05 * Math.sin(5 * a + 2.2) + 0.025 * Math.sin(11 * a));
      pts.forEach(q => {
        const d = Math.hypot(q[0] - cx, q[1] - cy); let da = Math.abs(a - Math.atan2(q[1] - cy, q[0] - cx)) % (Math.PI * 2);
        if (da > Math.PI) da = Math.PI * 2 - da;
        r = Math.max(r, (d + m) * Math.exp(-Math.pow(da / 0.45, 2)));
      });
      r = Math.min(r * (1 + 0.015 * Math.sin(17 * a)), lim);
      P.push([cx + ca * r, cy + sa * r]);
    }
    return P;
  };
  const trace = (c, P) => {
    const n = P.length; c.beginPath(); c.moveTo((P[n - 1][0] + P[0][0]) / 2, (P[n - 1][1] + P[0][1]) / 2);
    for (let i = 0; i < n; i++) { const b = P[(i + 1) % n]; c.quadraticCurveTo(P[i][0], P[i][1], (P[i][0] + b[0]) / 2, (P[i][1] + b[1]) / 2); }
    c.closePath();
  };
  const cell = (M, pts, i) => {
    let V = [[M.x - 60, M.y - 60], [M.x + M.w + 60, M.y - 60], [M.x + M.w + 60, M.y + M.h + 60], [M.x - 60, M.y + M.h + 60]];
    const a = pts[i];
    pts.forEach((b, j) => {
      const nx = b[0] - a[0], ny = b[1] - a[1];
      if (j === i || Math.hypot(nx, ny) < 0.01) return;
      const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, f = v => (v[0] - mx) * nx + (v[1] - my) * ny, out = [];
      V.forEach((v, k) => {
        const w = V[(k + 1) % V.length], fv = f(v), fw = f(w);
        if (fv <= 0) out.push(v);
        if ((fv < 0 && fw > 0) || (fv > 0 && fw < 0)) { const t = fv / (fv - fw); out.push([v[0] + (w[0] - v[0]) * t, v[1] + (w[1] - v[1]) * t]); }
      });
      V = out;
    });
    const W = [];
    V.forEach((v, k) => {
      const w = V[(k + 1) % V.length], n = Math.max(1, Math.ceil(Math.hypot(w[0] - v[0], w[1] - v[1]) / 20));
      for (let q = 0; q < n; q++) {
        const x = v[0] + (w[0] - v[0]) * q / n, y = v[1] + (w[1] - v[1]) * q / n, rx = x - M.x, ry = y - M.y;
        W.push([x + 9 * Math.sin(ry / 41 + 1) + 5 * Math.sin((rx + ry) / 23), y + 9 * Math.sin(rx / 37 + 2) + 5 * Math.sin((rx - ry) / 29)]);
      }
    });
    return W;
  };
  const poly = (c, V) => { c.beginPath(); V.forEach((v, i) => { if (i) c.lineTo(v[0], v[1]); else c.moveTo(v[0], v[1]); }); c.closePath(); };
  const fit = (c, text, size, room) => {
    text = String(text); const m = () => { c.font = "bold " + size + "px Arial"; return c.measureText(text).width; };
    let w = m(); if (w > room) { size = Math.max(40, Math.floor(size * room / w)); w = m(); }
    let cut = text; while (w > room && cut.length > 1) { cut = cut.slice(0, -1); text = cut + "…"; w = m(); }
    return { text, size, w };
  };
  const labels = (c, g, size) => {
    const M = g.M, pts = g.pts, done = [], x0 = M.x + 8, x1 = M.x + M.w - 8, y0 = M.y + 8, y1 = M.y + M.h - 8;
    return g.pl.map((q, i) => {
      const t = fit(c, q[0], size, x1 - x0 - 40), w = t.w + 32, h = t.size * 1.35; let best = null;
      for (let a = -5; a <= 5; a++) for (let b = -5; b <= 5; b++) {
        const x = clamp(pts[i][0] + a * 24, x0 + w / 2, x1 - w / 2), y = clamp(pts[i][1] + b * 24, y0 + h / 2, y1 - h / 2);
        const r = [x - w / 2 - 5, y - h / 2 - 5, x + w / 2 + 5, y + h / 2 + 5];
        let sc = Math.hypot(x - pts[i][0], y - pts[i][1]);
        done.forEach(o => { sc += over(r, o) * 50; });
        [[r[0], r[1]], [r[2], r[1]], [r[0], r[3]], [r[2], r[3]], [x, y], [x, y]].forEach(k => {
          const own = Math.hypot(k[0] - pts[i][0], k[1] - pts[i][1]);
          if (pts.some((o, j) => j !== i && Math.hypot(k[0] - o[0], k[1] - o[1]) < own - 0.01)) sc += 60;
        });
        if (!best || sc < best.sc) best = { sc, x, y, w, h, t, r };
      }
      done.push(best.r); return best;
    });
  };
  return {
    draw(c, p) {
      const g = geo(p), M = g.M, u = g.u, s = g.s, col = p.col, P = coast(M, g.pts);
      const pale = mix(col.paper, col.ink, 0.14), tint = [col.accent, col.second], tot = [0, 0], seen = [0, 0];
      g.pl.forEach(q => { tot[sideOf(q)]++; });
      c.save(); c.lineJoin = "round"; c.lineCap = "round";
      c.save(); c.translate(0, 28); trace(c, P); c.fillStyle = "rgba(0,0,0,0.22)"; c.fill(); c.restore();
      c.save(); c.translate(0, 16); trace(c, P); c.fillStyle = mix(col.ink, col.paper, 0.3); c.fill(); c.restore();
      c.save(); trace(c, P); c.fillStyle = pale; c.fill(); c.clip();
      const cells = g.pts.map((q, i) => cell(M, g.pts, i));
      cells.forEach((V, i) => {
        const sd = sideOf(g.pl[i]), a = sd + seen[sd]++ / tot[sd] * 0.5, k = ph(s, a, a + 0.5);
        if (k <= 0 || !V.length) return;
        const q = g.pts[i], R = Math.max.apply(null, V.map(v => Math.hypot(v[0] - q[0], v[1] - q[1]))) + 4;
        c.save(); poly(c, V); c.clip(); c.fillStyle = tint[sd];
        c.beginPath(); c.arc(q[0], q[1], R * k, 0, 7); c.fill(); c.restore();
      });
      c.strokeStyle = col.paper; c.lineWidth = 7 * u;
      cells.forEach(V => { if (V.length) { poly(c, V); c.stroke(); } });
      c.restore();
      trace(c, P); c.strokeStyle = col.ink; c.lineWidth = 6 * u; c.stroke();
      c.textAlign = "center"; c.textBaseline = "middle";
      labels(c, g, Math.max(40, Math.round(46 * u))).forEach(l => {
        c.fillStyle = col.ink; c.beginPath(); c.roundRect(l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, l.h * 0.3); c.fill();
        c.fillStyle = on(col.ink, col); c.font = "bold " + l.t.size + "px Arial"; c.fillText(l.t.text, l.x, l.y + 2);
      });
      const gap = 24, W = (p.w - 12 - gap) / 2, H = g.band - 28, sn = p.sideNames || [];
      [0, 1].forEach(i => {
        const k = ph(s, 2.4 + i * 0.1, 2.75 + i * 0.1); if (k <= 0) return;
        const x = g.x0 + 6 + i * (W + gap), y = g.y0 + 4 + (1 - k) * 16, fg = on(tint[i], col);
        c.globalAlpha = k;
        c.fillStyle = tint[i]; c.beginPath(); c.roundRect(x, y, W, H, 28 * u); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 4 * u; c.beginPath(); c.roundRect(x + 2 * u, y + 2 * u, W - 4 * u, H - 4 * u, 26 * u); c.stroke();
        c.fillStyle = fg;
        const num = fit(c, Math.round(tot[i] * ph(s, 2.5, 2.97)), Math.max(40, Math.round(H * 0.56)), W - 40);
        c.fillText(num.text, x + W / 2, y + H * 0.38);
        const nm = fit(c, sn[i] === undefined ? "" : sn[i], Math.max(40, Math.round(H * 0.19)), W - 40);
        c.fillText(nm.text, x + W / 2, y + H * 0.8);
      });
      c.restore();
    },
    box(p) {
      const g = geo(p), P = coast(g.M, g.pts), xs = P.map(v => v[0]), ys = P.map(v => v[1]);
      const b = [Math.min.apply(null, xs) - 3, Math.min.apply(null, ys) - 3, Math.max.apply(null, xs) + 3, Math.max.apply(null, ys) + 28];
      if (g.s > 2.4) { b[0] = Math.min(b[0], g.x0 + 6); b[1] = g.y0 + 4; b[2] = Math.max(b[2], g.x0 + p.w - 6); }
      return b;
    },
    report(p) { const g = geo(p), anchors = {}; g.pl.forEach((q, i) => { anchors[q[0]] = g.pts[i]; }); return { state: names[Math.round(g.s)], anchors }; }
  };
})();
