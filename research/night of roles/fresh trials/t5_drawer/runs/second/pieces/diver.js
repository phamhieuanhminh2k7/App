KINDS["diver"] = (function(){
  const names = ["edge", "swim", "hang", "ok"];
  const PI = Math.PI;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const near = (s, n) => clamp(1 - Math.abs(s - n), 0, 1);
  const add = (a, ang, len) => [a[0] + Math.cos(ang) * len, a[1] + Math.sin(ang) * len];
  function label(p, k) {
    const words = String(p.name == null ? "" : p.name).split(/\s+/).filter(Boolean), max = p.w - 40;
    let size = Math.max(40, Math.round(70 * k)), lines;
    for (;;) {
      lines = [];
      for (const w of words) {
        const last = lines[lines.length - 1];
        if (last !== undefined && (last.length + 1 + w.length) * size * 0.68 <= max) lines[lines.length - 1] = last + " " + w;
        else lines.push(w);
      }
      if (size <= 40 || (lines.length <= 2 && lines.every(l => l.length * size * 0.68 <= max))) break;
      size = Math.max(40, size - 4);
    }
    return { size, lines, lh: size * 1.15 };
  }
  function geo(p) {
    const s = clamp(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100), t = p.t || 0;
    const beat = Math.sin(t * 5) * (0.04 + 0.18 * near(s, 1)) * clamp(s, 0, 1);
    const hip = [lerp(s, [-20, -70, 0, 0]), lerp(s, [-45, 0, 30, 100]) + Math.sin(t * 1.6) * 6 * clamp(s, 0, 1)];
    const ta = lerp(s, [-PI / 2, 0, -PI / 2, -PI / 2]);
    const neck = add(hip, ta, 170), head = add(neck, ta, 52), back = ta - PI / 2;
    const legs = [-1, 1].map(side => {
      const sp = lerp(s, [0.03, 0.05, 0.08, 0.12]) * side;
      const th = lerp(s, [PI / 2, PI, PI / 2, PI / 2 + 0.1]) + sp + beat * side * 0.6;
      const knee = add(hip, th, 130);
      const sh = lerp(s, [PI / 2, PI, PI / 2 + 0.15, PI / 2 + 0.1]) + sp + beat * side;
      const ankle = add(knee, sh, 120);
      const fa = lerp(s, [0, PI, 1.15, 1.2]) + beat * side * 1.8;
      return { knee, ankle, fa, tip: add(ankle, fa, 115) };
    });
    const sho = add(hip, ta, 140);
    const elbow = add(sho, lerp(s, [1.7, 3.0, 1.15, -0.55]), 95);
    const hand = add(elbow, lerp(s, [1.35, 3.1, -0.15, -1.5]), 95);
    const tankA = add(add(hip, ta, 35), back, 68), tankB = add(add(hip, ta, 165), back, 68);
    const surf = lerp(s, [340, -505, -505, -50]);
    const lab = label(p, k);
    const half = lab.lines.length * lab.lh / 2;
    const ly = Math.max(p.y + lerp(s, [-430, -235, -440, -390]) * k, p.y - p.h / 2 + half + 4);
    return { s, k, t, hip, ta, neck, head, back, legs, sho, elbow, hand, tankA, tankB, surf, lab, ly, half };
  }
  const line = (c, pts, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.stroke(); };
  const disc = (c, a, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(a[0], a[1], r, 0, 7); c.fill(); };
  const bubble = (c, x, y, r, col) => { c.strokeStyle = col; c.lineWidth = 4; c.beginPath(); c.arc(x, y, r, 0, 7); c.stroke(); };
  function leg(c, g, l, col) {
    line(c, [g.hip, l.knee, l.ankle], 52, col.paper);
    line(c, [g.hip, l.knee, l.ankle], 40, col.accent);
    const n = l.fa + PI / 2, a = add(l.ankle, n, 16), b = add(l.ankle, n, -16), d = add(l.tip, n, -38), e = add(l.tip, n, 38);
    c.fillStyle = col.second; c.strokeStyle = col.paper; c.lineWidth = 6;
    c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(e[0], e[1]); c.lineTo(d[0], d[1]); c.lineTo(b[0], b[1]); c.closePath(); c.fill(); c.stroke();
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, k = g.k, hw = p.w / 2 / k, hh = p.h / 2 / k;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.save();
      c.translate(p.x, p.y); c.scale(k, k);
      c.lineCap = "round"; c.lineJoin = "round";
      const boat = clamp(1 - s, 0, 1);
      if (boat > 0) {
        c.save(); c.globalAlpha *= boat; c.translate(-(1 - boat) * 500, 0);
        c.fillStyle = col.paper; c.beginPath(); c.moveTo(-hw, 230); c.lineTo(75, 230); c.lineTo(20, 390); c.lineTo(-hw, 390); c.closePath(); c.fill();
        c.fillStyle = col.third; c.fillRect(-hw, 270, hw + 45, 34);
        line(c, [[-hw, 236], [70, 236]], 10, col.ink);
        c.restore();
      }
      leg(c, g, g.legs[0], col);
      line(c, [g.tankA, g.tankB], 70, col.paper);
      line(c, [g.tankA, g.tankB], 56, col.third);
      line(c, [g.tankB, add(g.tankB, g.ta, 48)], 24, col.paper);
      line(c, [g.hip, g.neck], 96, col.paper);
      line(c, [g.hip, g.neck], 82, col.accent);
      leg(c, g, g.legs[1], col);
      disc(c, g.head, 54, col.paper);
      const face = lerp(s, [0, 0.45, 0, 0]);
      line(c, [add(g.head, face + PI, 46), add(g.head, face, 18)], 10, col.ink);
      c.save(); c.translate(g.head[0], g.head[1]); c.rotate(face);
      c.fillStyle = col.second; c.strokeStyle = col.ink; c.lineWidth = 8;
      c.beginPath(); c.roundRect(14, -28, 50, 42, 12); c.fill(); c.stroke();
      disc(c, [42, 30], 11, col.ink);
      c.restore();
      line(c, [add(g.tankB, g.ta, 40), add(g.head, g.back, 66), add(g.head, face + 0.62, 52)], 8, col.paper);
      line(c, [g.sho, g.elbow, g.hand], 44, col.paper);
      line(c, [g.sho, g.elbow, g.hand], 32, col.accent);
      disc(c, g.hand, 22, col.paper);
      const ok = clamp(s - 2, 0, 1);
      if (ok > 0) {
        c.save(); c.globalAlpha *= ok;
        const h = g.hand;
        for (let i = 0; i < 3; i++) line(c, [[h[0] + 2 + i * 13, h[1] - 10], [h[0] + 4 + i * 22, h[1] - 68 + i * 9]], 12, col.paper);
        c.strokeStyle = col.paper; c.lineWidth = 12; c.beginPath(); c.arc(h[0] - 18, h[1] - 18, 22, 0, 7); c.stroke();
        c.restore();
      }
      c.save(); c.globalAlpha *= 0.25; c.fillStyle = col.second; c.fillRect(-hw, g.surf, hw * 2, hh - g.surf); c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 6; c.beginPath();
      for (let i = 0; i <= 48; i++) { const x = -hw + hw * 2 * i / 48, y = g.surf + Math.sin(i * 0.9 + g.t * 2) * 7; if (i) c.lineTo(x, y); else c.moveTo(x, y); }
      c.stroke();
      const under = clamp(s, 0, 1) * clamp((2.8 - s) / 0.8, 0, 1);
      if (under > 0) {
        c.save(); c.globalAlpha *= under * (1 - 0.7 * near(s, 2));
        const m = add(g.head, 0.4, 66), rise = Math.max(0, m[1] - g.surf - 30);
        for (let i = 0; i < 6; i++) { const f = (g.t * 0.35 + i / 6) % 1; bubble(c, m[0] + Math.sin(f * 12 + i) * 14, m[1] - f * rise, 7 + (i % 3) * 4, col.paper); }
        c.restore();
      }
      const ring = near(s, 2);
      if (ring > 0) {
        c.save(); c.globalAlpha *= ring;
        const cy = g.head[1] - 100 - Math.sin(g.t * 1.5) * 8;
        for (let i = 0; i < 12; i++) { const a = i / 12 * PI * 2 + g.t * 0.6; bubble(c, g.head[0] + Math.cos(a) * 78, cy + Math.sin(a) * 26, 9 + (i % 2) * 4, col.paper); }
        c.restore();
      }
      c.restore();
      c.fillStyle = col.paper; c.textAlign = "center"; c.textBaseline = "middle"; c.font = "bold " + g.lab.size + "px Arial";
      g.lab.lines.forEach((l, i) => c.fillText(l, p.x, g.ly - g.half + g.lab.lh * (i + 0.5)));
      c.restore();
    },
    box(p) {
      const g = geo(p), k = g.k;
      let top = Math.min(g.surf - 10, g.head[1] - 56, g.tankB[1] - 60, g.hand[1] - (g.s > 2 ? 72 : 24));
      top = p.y + top * k;
      if (g.lab.lines.length) top = Math.min(top, g.ly - g.half);
      return [p.x - p.w / 2, Math.max(p.y - p.h / 2, top), p.x + p.w / 2, p.y + p.h / 2];
    },
    report(p) {
      const g = geo(p), f = a => [p.x + a[0] * g.k, p.y + a[1] * g.k];
      return { state: names[Math.round(g.s)], anchors: { head: f(g.head), hand: f(g.hand), name: [p.x, g.ly] } };
    }
  };
})();
