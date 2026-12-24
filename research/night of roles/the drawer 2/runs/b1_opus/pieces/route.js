KINDS["route"] = (function(){
  const names = ["land", "named", "route", "arrived"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ph = (s, a, b) => { const t = clamp((s - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
  const rnd = n => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };
  const rgb = h => { h = String(h).replace("#", ""); if (h.length === 3) h = h.split("").map(a => a + a).join(""); return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) || 0); };
  const mix = (a, b, t) => { const A = rgb(a), B = rgb(b); return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, "0")).join(""); };
  const lum = h => { const a = rgb(h); return 0.299 * a[0] + 0.587 * a[1] + 0.114 * a[2]; };
  const on = (bg, col) => Math.abs(lum(bg) - lum(col.ink)) >= Math.abs(lum(bg) - lum(col.paper)) ? col.ink : col.paper;
  const cool = h => { const a = rgb(h); return a[2] - a[0]; };
  const over = (a, b) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  const geo = p => {
    const M = { x: p.x - p.w / 2 + 8, y: p.y - p.h / 2 + 8, w: p.w - 16, h: p.h - 16 };
    const pl = p.places || [];
    return { M, u: Math.min(p.w / 960, p.h / 1100), pl, pts: pl.map(q => [M.x + M.w * (0.12 + 0.76 * q[1]), M.y + M.h * (0.12 + 0.76 * q[2])]) };
  };
  const coast = (M, pts) => {
    const N = 72, cx = M.x + M.w / 2, cy = M.y + M.h / 2, P = [], rad = [], m = 0.1 * Math.min(M.w, M.h);
    for (let i = 0; i < N; i++) {
      const a = i / N * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const lim = Math.pow(Math.pow(Math.abs(ca / (M.w * 0.48)), 8) + Math.pow(Math.abs(sa / (M.h * 0.48)), 8), -1 / 8);
      let r = 1 / Math.hypot(ca / (M.w * 0.38), sa / (M.h * 0.38)) * (1 + 0.07 * Math.sin(3 * a + 1) + 0.05 * Math.sin(5 * a + 2.2) + 0.03 * Math.sin(11 * a));
      pts.forEach(q => {
        const d = Math.hypot(q[0] - cx, q[1] - cy); let da = Math.abs(a - Math.atan2(q[1] - cy, q[0] - cx)) % (Math.PI * 2);
        if (da > Math.PI) da = Math.PI * 2 - da;
        r = Math.max(r, (d + m) * Math.exp(-Math.pow(da / 0.42, 2)));
      });
      r = Math.min(r * (1 + 0.015 * Math.sin(17 * a)), lim);
      rad.push(r); P.push([cx + ca * r, cy + sa * r]);
    }
    return { P, rad, cx, cy };
  };
  const trace = (c, P) => {
    const n = P.length; c.beginPath(); c.moveTo((P[n - 1][0] + P[0][0]) / 2, (P[n - 1][1] + P[0][1]) / 2);
    for (let i = 0; i < n; i++) { const b = P[(i + 1) % n]; c.quadraticCurveTo(P[i][0], P[i][1], (P[i][0] + b[0]) / 2, (P[i][1] + b[1]) / 2); }
    c.closePath();
  };
  const fit = (c, text, size, room) => {
    text = String(text); const m = () => { c.font = "bold " + size + "px Arial"; return c.measureText(text).width; };
    let w = m(); if (w > room) { size = Math.max(40, Math.floor(size * room / w)); w = m(); }
    let cut = text; while (w > room && cut.length > 1) { cut = cut.slice(0, -1); text = cut + "…"; w = m(); }
    return { text, size, w };
  };
  const dirs = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]];
  const labels = (c, pts, texts, size, M, obs) => {
    const done = [], x0 = M.x + 12, y0 = M.y + 12, x1 = M.x + M.w - 12, y1 = M.y + M.h - 12;
    return texts.map((n, i) => {
      const t = fit(c, n, size, x1 - x0 - 36), w = t.w + 32, h = t.size * 1.35; let best = null;
      [26, 44, 72, 110, 160, 220].forEach(d => dirs.forEach((v, k) => {
        const x = clamp(pts[i][0] + v[0] * (w / 2 + d), x0 + w / 2, x1 - w / 2), y = clamp(pts[i][1] + v[1] * (h / 2 + d), y0 + h / 2, y1 - h / 2);
        const r = [x - w / 2 - 5, y - h / 2 - 5, x + w / 2 + 5, y + h / 2 + 5];
        let sc = d + k * 2;
        done.forEach(o => { sc += over(r, o) * 50; }); obs.forEach(o => { sc += over(r, o) * o[4]; });
        if (!best || sc < best.sc) best = { sc, x, y, w, h, t, r };
      }));
      done.push(best.r); return best;
    });
  };
  const curve = pts => {
    const L = [], marks = []; let d = 0;
    const add = (x, y) => { if (L.length) { const q = L[L.length - 1]; d += Math.hypot(x - q[0], y - q[1]); } L.push([x, y, d]); };
    pts.forEach((b, i) => {
      if (!i) { add(b[0], b[1]); marks.push(0); return; }
      const a = pts[i - 1], z = pts[i - 2] || a, e = pts[i + 1] || b, k = 0.32;
      const m1 = [(b[0] - z[0]) * k, (b[1] - z[1]) * k], m2 = [(e[0] - a[0]) * k, (e[1] - a[1]) * k];
      for (let j = 1; j <= 24; j++) {
        const t = j / 24, t2 = t * t, t3 = t2 * t, f = q => (2 * t3 - 3 * t2 + 1) * a[q] + (t3 - 2 * t2 + t) * m1[q] + (3 * t2 - 2 * t3) * b[q] + (t3 - t2) * m2[q];
        add(f(0), f(1));
      }
      marks.push(d);
    });
    return { L, marks, total: d };
  };
  const at = (L, d) => {
    for (let i = 1; i < L.length; i++) if (L[i][2] >= d) { const a = L[i - 1], b = L[i], t = clamp((d - a[2]) / ((b[2] - a[2]) || 1), 0, 1); return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; }
    return L[L.length - 1];
  };
  const facing = (pts, R, d) => {
    let prev = 1; const dir = [];
    for (let i = 1; i < pts.length; i++) { const dx = pts[i][0] - pts[i - 1][0]; if (Math.abs(dx) > 2) prev = dx > 0 ? 1 : -1; dir.push(prev); }
    if (!dir.length) return 1;
    let f = dir[0];
    for (let i = 1; i < dir.length; i++) f += (dir[i] - dir[i - 1]) * ph(d, R.marks[i] - 30, R.marks[i] + 30);
    return f;
  };
  const truck = (c, x, y, k, f, col, bob) => {
    c.save(); c.translate(x, y); c.scale(k, k);
    c.fillStyle = "rgba(0,0,0,0.28)"; c.beginPath(); c.ellipse(0, 0, 88, 10, 0, 0, 7); c.fill();
    c.scale(f, 1); c.lineJoin = "round"; c.lineWidth = 5; c.strokeStyle = col.ink;
    c.save(); c.translate(0, bob);
    c.fillStyle = mix(col.ink, col.paper, 0.25); c.fillRect(-80, -28, 160, 12);
    c.fillStyle = col.second; c.beginPath(); c.roundRect(-84, -100, 106, 76, 8); c.fill(); c.stroke();
    c.fillStyle = "rgba(255,255,255,0.3)"; c.fillRect(-76, -92, 90, 12);
    c.fillStyle = col.paper; c.beginPath(); c.moveTo(28, -78); c.lineTo(60, -78); c.lineTo(82, -50); c.lineTo(82, -24); c.lineTo(28, -24); c.closePath(); c.fill(); c.stroke();
    c.fillStyle = mix(col.third, col.paper, 0.3); c.beginPath(); c.moveTo(38, -69); c.lineTo(56, -69); c.lineTo(70, -49); c.lineTo(38, -49); c.closePath(); c.fill();
    c.restore();
    [-50, 52].forEach(wx => { c.fillStyle = col.ink; c.beginPath(); c.arc(wx, -17, 17, 0, 7); c.fill(); c.fillStyle = col.paper; c.beginPath(); c.arc(wx, -17, 7, 0, 7); c.fill(); });
    c.restore();
  };
  return {
    draw(c, p) {
      const g = geo(p), M = g.M, u = g.u, pts = g.pts, col = p.col, s = clamp(p.s, 0, 3), t = p.t || 0, n = pts.length;
      const land = coast(M, pts), blue = cool(col.second) > cool(col.third) ? col.second : col.third, other = blue === col.second ? col.third : col.second;
      const water = mix(blue, col.paper, 0.3), soil = mix(col.paper, col.ink, 0.06);
      c.save();
      c.beginPath(); c.roundRect(M.x, M.y, M.w, M.h, 40 * u); c.clip();
      c.fillStyle = water; c.fillRect(M.x, M.y, M.w, M.h);
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = mix(water, col.paper, 0.45); c.lineWidth = 5 * u;
      for (let i = 0; i < 34; i++) {
        const x = M.x + rnd(i) * M.w + Math.sin(t * 0.8 + i) * 6, y = M.y + rnd(i + 50) * M.h, q = 16 * u;
        c.beginPath(); c.moveTo(x - 2 * q, y); c.quadraticCurveTo(x - q, y - q, x, y); c.quadraticCurveTo(x + q, y - q, x + 2 * q, y); c.stroke();
      }
      trace(c, land.P);
      c.strokeStyle = mix(water, col.paper, 0.3); c.lineWidth = 44 * u; c.stroke();
      c.strokeStyle = mix(water, col.paper, 0.55); c.lineWidth = 22 * u; c.stroke();
      c.fillStyle = soil; c.fill(); c.strokeStyle = mix(col.ink, col.paper, 0.25); c.lineWidth = 5 * u; c.stroke();
      for (let i = 0; i < 46; i++) {
        const k = Math.floor(rnd(i + 100) * 72), r = Math.sqrt(rnd(i + 200)) * 0.84 * land.rad[k], a = k / 72 * Math.PI * 2, x = land.cx + Math.cos(a) * r, y = land.cy + Math.sin(a) * r;
        if (pts.some(q => Math.hypot(q[0] - x, q[1] - y) < 60 * u)) continue;
        const h = (22 + 12 * rnd(i + 300)) * u;
        c.fillStyle = mix(other, soil, 0.45); c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + h * 0.5, y); c.lineTo(x - h * 0.5, y); c.closePath(); c.fill();
        c.fillStyle = mix(col.ink, soil, 0.5); c.fillRect(x - 2 * u, y, 4 * u, 7 * u);
      }
      if (n) {
        const R = curve(pts), L = R.L, k = ph(s, 1, 2);
        if (k > 0 && R.total > 0) {
          const end = R.total * k, tip = at(L, end);
          c.beginPath(); c.moveTo(L[0][0], L[0][1]);
          for (let i = 1; i < L.length && L[i][2] < end; i++) c.lineTo(L[i][0], L[i][1]);
          c.lineTo(tip[0], tip[1]);
          const grow = Math.min(1, k * 12);
          c.strokeStyle = col.ink; c.lineWidth = 30 * u * grow; c.stroke();
          c.strokeStyle = col.accent; c.lineWidth = 20 * u * grow; c.stroke();
        }
        pts.forEach(q => {
          c.fillStyle = col.ink; c.beginPath(); c.arc(q[0], q[1], 21 * u, 0, 7); c.fill();
          c.fillStyle = col.paper; c.beginPath(); c.arc(q[0], q[1], 14 * u, 0, 7); c.fill();
          c.fillStyle = col.accent; c.beginPath(); c.arc(q[0], q[1], 8 * u, 0, 7); c.fill();
        });
        const last = pts[n - 1], obs = pts.map(q => [q[0] - 22 * u, q[1] - 22 * u, q[0] + 22 * u, q[1] + 22 * u, 3]);
        L.forEach((q, i) => { if (i % 2 === 0) obs.push([q[0] - 14 * u, q[1] - 14 * u, q[0] + 14 * u, q[1] + 14 * u, 0.6]); });
        obs.push([last[0] - 92 * u, last[1] - 108 * u, last[0] + 92 * u, last[1] + 8 * u, 5]);
        const lab = labels(c, pts, g.pl.map(q => q[0]), Math.max(40, Math.round(48 * u)), M, obs);
        const kn = lab.map((l, i) => { const a = i / n * 0.6; return ph(s, a, a + 0.4); });
        lab.forEach((l, i) => {
          if (kn[i] <= 0) return;
          c.globalAlpha = kn[i]; c.strokeStyle = col.ink; c.lineWidth = 4 * u;
          c.beginPath(); c.moveTo(pts[i][0], pts[i][1]); c.lineTo(pts[i][0] + (l.x - pts[i][0]) * kn[i], pts[i][1] + (l.y - pts[i][1]) * kn[i]); c.stroke();
        });
        c.globalAlpha = 1;
        const kt = ph(s, 2, 2.15);
        if (kt > 0) {
          const d = R.total * ph(s, 2.08, 3), q = at(L, d), going = s > 2.08 && s < 2.98;
          truck(c, q[0], q[1] - 3 * u, u * kt, facing(pts, R, d), col, Math.sin(t * (going ? 22 : 7)) * (going ? 2 : 0.8));
        }
        c.textAlign = "center"; c.textBaseline = "middle";
        lab.forEach((l, i) => {
          if (kn[i] <= 0) return;
          const e = 0.85 + 0.15 * kn[i], x = pts[i][0] + (l.x - pts[i][0]) * e, y = pts[i][1] + (l.y - pts[i][1]) * e;
          c.globalAlpha = kn[i]; c.fillStyle = col.ink; c.beginPath(); c.roundRect(x - l.w / 2, y - l.h / 2, l.w, l.h, l.h * 0.3); c.fill();
          c.fillStyle = on(col.ink, col); c.font = "bold " + l.t.size + "px Arial"; c.fillText(l.t.text, x, y + 2);
        });
      }
      c.restore();
    },
    box(p) { const M = geo(p).M; return [M.x, M.y, M.x + M.w, M.y + M.h]; },
    report(p) { const g = geo(p), anchors = {}; g.pl.forEach((q, i) => { anchors[q[0]] = g.pts[i]; }); return { state: names[Math.round(clamp(p.s, 0, 3))], anchors }; }
  };
})();
