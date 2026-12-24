KINDS["zoom"] = (function(){
  const names = ["whole", "pin", "near", "distance"];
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
    const M = { x: p.x - p.w / 2 + 8, y: p.y - p.h / 2 + 8, w: p.w - 16, h: p.h - 16 }, pl = p.places || [];
    const u = Math.min(p.w / 960, p.h / 1100), mx = M.x + M.w / 2, my = M.y + M.h / 2;
    const pts = pl.map(q => [M.x + M.w * (0.12 + 0.76 * q[1]), M.y + M.h * (0.12 + 0.76 * q[2])]);
    const F = Math.max(0, pl.findIndex(q => q[0] === p.focus)), O = pl.findIndex((q, i) => q[0] === p.other && i !== F);
    const f = pts[F] || [mx, my], o = pts[O], hw = M.w / 2 - 130 * u, hh = M.h / 2 - 190 * u;
    let z2 = 2.4, z3 = 2.4, c3 = f;
    if (o) {
      const dx = o[0] - f[0], dy = o[1] - f[1], ax = Math.max(1, Math.abs(dx)), ay = Math.max(1, Math.abs(dy));
      z2 = clamp(0.95 * Math.min(hw / ax, hh / ay), 1.9, 4);
      z3 = Math.min(z2, 2 * hw / ax, 2 * hh / ay);
      c3 = [f[0] + Math.sign(dx) * Math.max(0, ax * z3 - hw) / z3, f[1] + Math.sign(dy) * Math.max(0, ay * z3 - hh) / z3];
    }
    const cam = s => {
      const a = ph(s, 1, 2), b = ph(s, 2, 2.5);
      return { a, z: Math.exp(Math.log(z2) * a + (Math.log(z3) - Math.log(z2)) * b), x: mx + (f[0] - mx) * a + (c3[0] - f[0]) * b, y: my + (f[1] - my) * a + (c3[1] - f[1]) * b };
    };
    const scr = (q, v) => [mx + (q[0] - v.x) * v.z, my + (q[1] - v.y) * v.z];
    return { M, u, pl, pts, F, O, cam, scr, mx, my };
  };
  const coast = (M, pts) => {
    const N = 72, cx = M.x + M.w / 2, cy = M.y + M.h / 2, P = [], rad = [], m = 0.1 * Math.min(M.w, M.h);
    for (let i = 0; i < N; i++) {
      const a = i / N * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
      const lim = Math.pow(Math.pow(Math.abs(ca / (M.w * 0.48)), 8) + Math.pow(Math.abs(sa / (M.h * 0.48)), 8), -1 / 8);
      let r = 1 / Math.hypot(ca / (M.w * 0.39), sa / (M.h * 0.39)) * (1 + 0.07 * Math.sin(2 * a + 0.6) + 0.05 * Math.sin(5 * a + 0.9) + 0.03 * Math.sin(9 * a));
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
  const dirs = [[0, 1], [1, 0], [-1, 0], [0, -1], [1, 1], [-1, 1], [1, -1], [-1, -1]];
  // One fixed offset per name, chosen to work in every view, so that no name jumps while the camera moves.
  const labels = (c, g, size, dist) => {
    const M = g.M, u = g.u, B = [M.x + 14, M.y + 14, M.x + M.w - 14, M.y + M.h - 14], done = [];
    const views = [0, 1, 1.3, 1.6, 2, 2.25, 2.5, 3].map(s => {
      const v = g.cam(s), q = g.pts.map(a => g.scr(a, v)), f = q[g.F], k = 1 + 0.35 * v.a, obs = [];
      q.forEach((a, i) => { const r = (i === g.F ? 22 + 12 * v.a : 24) * u; obs.push([a[0] - r, a[1] - r, a[0] + r, a[1] + r, 3]); });
      obs.push([f[0] - 46 * u * k, f[1] - 128 * u * k, f[0] + 46 * u * k, f[1], 4]);
      if (s >= 2.5 && g.O >= 0) {
        const o = q[g.O], x = (f[0] + o[0]) / 2, y = (f[1] + o[1]) / 2;
        for (let i = 0; i <= 20; i++) { const X = f[0] + (o[0] - f[0]) * i / 20, Y = f[1] + (o[1] - f[1]) * i / 20; obs.push([X - 12, Y - 12, X + 12, Y + 12, 1]); }
        if (dist) obs.push([x - dist.w / 2 - 24, y - dist.size * 0.75, x + dist.w / 2 + 24, y + dist.size * 0.75, 50]);
      }
      return { s, a: v.a, q, obs };
    });
    const rect = (l, v) => { const k = 1 + (l.fs - 1) * v.a, q = v.q[l.i], x = q[0] + l.ox * k, y = q[1] + l.oy * k, w = l.w * k / 2 + 4, h = l.h * k / 2 + 4; return [x - w, y - h, x + w, y + h]; };
    const order = g.pl.map((q, i) => i).sort((a, b) => (b === g.F) - (a === g.F) || (b === g.O) - (a === g.O) || a - b), out = [];
    order.forEach(i => {
      const t = fit(c, g.pl[i][0], size, (B[2] - B[0]) * 0.9 - 32), w = t.w + 32, h = t.size * 1.35, key = i === g.F || i === g.O;
      const fs = i === g.F ? clamp((B[2] - B[0]) * 0.8 / w, 1, 1.5) : 1, q = g.pts[i]; let best = null;
      [28, 46, 74, 112, 160, 220].forEach(d => dirs.forEach((e, n) => {
        const x = clamp(q[0] + e[0] * (w / 2 + d * u), B[0] + w / 2, B[2] - w / 2), y = clamp(q[1] + e[1] * (h / 2 + d * u), B[1] + h / 2, B[3] - h / 2);
        const l = { i, t, w, h, fs, ox: x - q[0], oy: y - q[1], sc: d * 4 + n * 3 };
        views.forEach(v => {
          const r = rect(l, v);
          done.forEach(o => { l.sc += over(r, rect(o, v)) * 50; });
          v.obs.forEach(o => { l.sc += over(r, o) * o[4]; });
          if (v.s === 0 || (key && v.s >= 2.5) || (i === g.F && v.s >= 1)) l.sc += ((r[2] - r[0]) * (r[3] - r[1]) - over(r, B)) * 20;
        });
        if (!best || l.sc < best.sc) best = l;
      }));
      done.push(best); out[i] = best;
    });
    return out;
  };
  const pin = (c, x, y, k, col) => {
    c.save(); c.translate(x, y); c.scale(k, k);
    c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(-8, -28, -40, -48, -40, -82); c.arc(0, -82, 40, Math.PI, 0); c.bezierCurveTo(40, -48, 8, -28, 0, 0); c.closePath();
    c.fillStyle = col.accent; c.fill(); c.strokeStyle = col.ink; c.lineWidth = 5; c.stroke();
    c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 6; c.beginPath(); c.arc(0, -82, 29, Math.PI * 1.05, Math.PI * 1.45); c.stroke();
    c.fillStyle = col.paper; c.beginPath(); c.arc(0, -82, 16, 0, 7); c.fill();
    c.restore();
  };
  return {
    draw(c, p) {
      const g = geo(p), M = g.M, u = g.u, col = p.col, s = clamp(p.s, 0, 3), t = p.t || 0, v = g.cam(s), land = coast(M, g.pts);
      const blue = cool(col.second) > cool(col.third) ? col.second : col.third, other = blue === col.second ? col.third : col.second;
      const water = mix(blue, col.paper, 0.3), soil = mix(col.paper, col.ink, 0.06);
      c.save();
      c.beginPath(); c.roundRect(M.x, M.y, M.w, M.h, 40 * u); c.clip();
      c.fillStyle = water; c.fillRect(M.x, M.y, M.w, M.h);
      c.lineCap = "round"; c.lineJoin = "round";
      c.save(); c.translate(g.mx, g.my); c.scale(v.z, v.z); c.translate(-v.x, -v.y);
      c.strokeStyle = mix(water, col.paper, 0.45); c.lineWidth = 4 * u;
      for (let i = 0; i < 60; i++) {
        const x = M.x + (rnd(i) * 1.6 - 0.3) * M.w + Math.sin(t * 0.8 + i) * 5, y = M.y + (rnd(i + 70) * 1.6 - 0.3) * M.h, q = 14 * u;
        c.beginPath(); c.moveTo(x - 2 * q, y); c.quadraticCurveTo(x - q, y - q, x, y); c.quadraticCurveTo(x + q, y - q, x + 2 * q, y); c.stroke();
      }
      trace(c, land.P);
      c.strokeStyle = mix(water, col.paper, 0.3); c.lineWidth = 44 * u; c.stroke();
      c.strokeStyle = mix(water, col.paper, 0.55); c.lineWidth = 22 * u; c.stroke();
      c.fillStyle = soil; c.fill(); c.strokeStyle = mix(col.ink, col.paper, 0.25); c.lineWidth = 5 * u / Math.sqrt(v.z); c.stroke();
      for (let i = 0; i < 70; i++) {
        const k = Math.floor(rnd(i + 100) * 72), r = Math.sqrt(rnd(i + 200)) * 0.86 * land.rad[k], a = k / 72 * Math.PI * 2, x = land.cx + Math.cos(a) * r, y = land.cy + Math.sin(a) * r;
        if (g.pts.some(q => Math.hypot(q[0] - x, q[1] - y) < 45 * u)) continue;
        const h = (18 + 12 * rnd(i + 300)) * u;
        c.fillStyle = mix(col.ink, soil, 0.5); c.fillRect(x - 2 * u, y - 1, 4 * u, 7 * u);
        c.fillStyle = mix(other, soil, 0.45); c.beginPath(); c.moveTo(x, y - h); c.lineTo(x + h * 0.5, y); c.lineTo(x - h * 0.5, y); c.closePath(); c.fill();
      }
      c.restore();
      if (g.pts.length) {
        const q = g.pts.map(a => g.scr(a, v)), f = q[g.F], o = q[g.O];
        const hasDist = o && p.distance !== undefined && String(p.distance) !== "";
        const dist = hasDist ? fit(c, p.distance, Math.max(40, Math.round(60 * u)), M.w * 0.6) : null;
        const lab = labels(c, g, Math.max(40, Math.round(48 * u)), dist);
        const kl = ph(s, 2.25, 2.8);
        if (o && kl > 0) {
          const x = f[0] + (o[0] - f[0]) * kl, y = f[1] + (o[1] - f[1]) * kl, w = Math.min(1, kl * 10);
          c.strokeStyle = col.ink; c.lineWidth = 14 * u * w; c.setLineDash([26 * u, 26 * u]);
          c.beginPath(); c.moveTo(f[0], f[1]); c.lineTo(x, y); c.stroke();
          c.strokeStyle = col.accent; c.lineWidth = 8 * u * w; c.stroke(); c.setLineDash([]);
        }
        q.forEach((a, i) => {
          const r = (i === g.F ? 20 + 12 * v.a : 20 + 4 * v.a) * u;
          c.fillStyle = col.ink; c.beginPath(); c.arc(a[0], a[1], r, 0, 7); c.fill();
          c.fillStyle = col.paper; c.beginPath(); c.arc(a[0], a[1], r * 0.7, 0, 7); c.fill();
          c.fillStyle = i === g.F ? col.accent : col.ink; c.beginPath(); c.arc(a[0], a[1], r * 0.4, 0, 7); c.fill();
        });
        const vis = lab.map(l => {
          const k = 1 + (l.fs - 1) * v.a, a = q[l.i], x = a[0] + l.ox * k, y = a[1] + l.oy * k, w = l.w * k, h = l.h * k;
          const room = Math.min(x - w / 2 - M.x, M.x + M.w - x - w / 2, y - h / 2 - M.y, M.y + M.h - y - h / 2);
          return { x, y, w, h, k, a, t: l.t, al: clamp(room / 12, 0, 1) };
        });
        vis.forEach(l => {
          if (l.al <= 0) return;
          c.globalAlpha = l.al; c.strokeStyle = col.ink; c.lineWidth = 4 * u; c.beginPath(); c.moveTo(l.a[0], l.a[1]); c.lineTo(l.x, l.y); c.stroke();
        });
        c.globalAlpha = 1;
        if (s > 0) {
          const d = clamp(s / 0.75, 0, 1), fall = 1 - d * d, hop = s > 0.75 && s < 1 ? Math.sin((s - 0.75) / 0.25 * Math.PI) * 22 * u : 0;
          const k = u * (1 + 0.35 * v.a), up = fall * (f[1] - M.y + 20 * u) + hop;
          c.fillStyle = "rgba(0,0,0," + (0.3 * d).toFixed(3) + ")"; c.beginPath(); c.ellipse(f[0], f[1] + 3 * u, 30 * k * d, 10 * k * d, 0, 0, 7); c.fill();
          pin(c, f[0], f[1] - up, k, col);
        }
        c.textAlign = "center"; c.textBaseline = "middle";
        vis.forEach(l => {
          if (l.al <= 0) return;
          c.globalAlpha = l.al; c.fillStyle = col.ink; c.beginPath(); c.roundRect(l.x - l.w / 2, l.y - l.h / 2, l.w, l.h, l.h * 0.3); c.fill();
          c.fillStyle = on(col.ink, col); c.font = "bold " + (l.t.size * l.k).toFixed(2) + "px Arial"; c.fillText(l.t.text, l.x, l.y + 2);
        });
        const kd = ph(s, 2.6, 2.95);
        if (dist && kd > 0) {
          const x = (f[0] + o[0]) / 2, y = (f[1] + o[1]) / 2, w = (dist.w + 44) * (0.6 + 0.4 * kd), h = dist.size * 1.4;
          c.globalAlpha = kd; c.fillStyle = col.accent; c.beginPath(); c.roundRect(x - w / 2, y - h / 2, w, h, h / 2); c.fill();
          c.strokeStyle = col.ink; c.lineWidth = 5 * u; c.stroke();
          c.fillStyle = on(col.accent, col); c.font = "bold " + dist.size + "px Arial"; c.fillText(dist.text, x, y + 2);
        }
      }
      c.restore();
    },
    box(p) { const M = geo(p).M; return [M.x, M.y, M.x + M.w, M.y + M.h]; },
    report(p) {
      const g = geo(p), s = clamp(p.s, 0, 3), v = g.cam(s), anchors = {};
      g.pl.forEach((q, i) => { anchors[q[0]] = g.scr(g.pts[i], v); });
      return { state: names[Math.round(s)], anchors };
    }
  };
})();
