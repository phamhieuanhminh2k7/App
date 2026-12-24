KINDS["student"] = (function(){
  const names = ["coming", "sitting", "reading", "asleep", "idea"], G = 420, SKIN = "#e8b48c";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const key = (s, v) => { const i = Math.floor(s), j = Math.min(i + 1, v.length - 1), f = s - i, e = f * f * (3 - 2 * f); return mix(v[i], v[j], e); };
  function ik(a, b, l1, l2, k) {
    const dx = b[0] - a[0], dy = b[1] - a[1], r = Math.hypot(dx, dy) || 1, d = clamp(r, Math.abs(l1 - l2) + 1, l1 + l2 - 0.01), ux = dx / r, uy = dy / r;
    const q = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - q * q));
    return [[a[0] + ux * q - uy * h * k, a[1] + uy * q + ux * h * k], [a[0] + ux * d, a[1] + uy * d]];
  }
  function limb(c, pts, w, colour) {
    c.strokeStyle = colour; c.lineWidth = w; c.lineCap = "round"; c.lineJoin = "round";
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) c.lineTo(pts[i][0], pts[i][1]); c.stroke();
  }
  const dot = (c, x, y, r, f) => { c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  function geo(p) {
    const s = clamp(p.s || 0, 0, 4), t = p.t || 0, u = Math.min(p.w / 960, p.h / 1100);
    const x = key(s, [-300, -40, -40, -40, -40]), walk = key(s, [1, 0, 0, 0, 0]), sit = key(s, [0, 1, 1, 1, 1]);
    const hipY = mix(G - 300, G - 205, sit) - walk * 4 * Math.sin(t * 6), ph = (x + 300) / 46 + 1.1;
    const feet = [-1, 1].map(n => {
      const a = ph + (n > 0 ? 0 : Math.PI);
      return [x + mix(mix(n * 30, 85 * Math.sin(a), walk), 170 + n * 24, sit), G - 14 - walk * Math.max(0, Math.cos(a)) * 50];
    });
    const lean = key(s, [0.06, 0.02, 0.52, 0.96, 0]), neck = key(s, [0.05, 0, 0.6, 1.05, 0]);
    const breathe = Math.sin(t * 2.2) * 4 * clamp(1 - Math.abs(s - 3), 0, 1);
    const hip = [x, hipY], sh = [x + Math.sin(lean) * 235, hipY - Math.cos(lean) * 235 + breathe];
    const head = [sh[0] + Math.sin(neck) * 92, sh[1] - Math.cos(neck) * 92];
    const bx = key(s, [-175, 165, 200, 215, 215]), by = key(s, [G - 390, G - 322, G - 318, G - 314, G - 314]);
    const hk = [
      [[x + 70, G - 370], [bx - 20, by + 30]],
      [[95, G - 320], [bx - 30, G - 322]],
      [[140, G - 322], [265, G - 322]],
      [[300, G - 320], [165, G - 312]],
      [[80, G - 320], [130, G - 318]]
    ];
    const hands = [0, 1].map(i => [0, 1].map(j => key(s, hk.map(h => h[i][j]))));
    const fs = Math.max(46, 40 / u), name = String(p.name || ""), half = p.w / 2 / u;
    const tw = Math.min(name.length * fs * 0.62 + 36, half * 1.2);
    const tag = [clamp(head[0], -half + tw / 2 + 4, half - tw / 2 - 4), head[1] - 140, tw, fs + 20];
    return { s, t, u, x, hip, sh, head, feet, hands, bx, by, fs, name, tag };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = g.t, s = g.s;
      const sleep = clamp(1 - Math.abs(s - 3) * 1.6, 0, 1), open = clamp(s - 1, 0, 1);
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      rr(c, -450, G, 900, 14, 7, "rgba(0,0,0,0.22)");
      rr(c, -140, G - 400, 26, 400, 10, col.third);
      rr(c, -140, G - 185, 190, 28, 10, col.third);
      rr(c, 16, G - 170, 22, 170, 8, col.third);
      c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.ellipse(g.x + 60, G + 6, 130, 16, 0, 0, 7); c.fill();
      const arm = i => {
        const a = ik(g.sh, g.hands[i], 116, 114, key(s, [1, 1, 0.8, -0.2, 0.8]));
        limb(c, [g.sh, a[0], a[1]], 44, col.accent); dot(c, a[1][0], a[1][1], 27, SKIN);
      };
      const leg = i => {
        const a = ik(g.hip, g.feet[i], 160, 155, -1);
        limb(c, [g.hip, a[0], a[1]], 56, col.third);
        rr(c, a[1][0] - 18, a[1][1] - 16, 68, 32, 15, col.ink);
      };
      leg(0); leg(1);
      limb(c, [g.hip, g.sh], 116, col.accent);
      rr(c, 40, G - 300, 400, 30, 8, col.second);
      rr(c, 370, G - 275, 30, 275, 8, col.second);
      c.globalAlpha = 0.16; c.fillStyle = col.paper;
      c.beginPath(); c.moveTo(345, G - 495); c.lineTo(400, G - 465); c.lineTo(440, G - 300); c.lineTo(230, G - 300); c.fill();
      c.globalAlpha = 1;
      limb(c, [[405, G - 305], [435, G - 420], [385, G - 500]], 16, col.ink);
      rr(c, 375, G - 318, 62, 20, 8, col.ink);
      c.fillStyle = col.accent; c.beginPath(); c.moveTo(360, G - 540); c.lineTo(420, G - 480); c.lineTo(325, G - 470); c.fill();
      arm(0);
      const h = g.head;
      dot(c, h[0], h[1], 82, SKIN);
      c.fillStyle = col.ink; c.beginPath(); c.arc(h[0] - 6, h[1] - 8, 86, 2.5, 5.6); c.fill();
      c.strokeStyle = col.ink; c.lineWidth = 6; c.lineCap = "round";
      if (sleep > 0.5) { c.beginPath(); c.arc(h[0] + 40, h[1] - 6, 13, 0.3, 2.8); c.stroke(); }
      else dot(c, h[0] + 40, h[1] - 4, 10 * (1 - sleep), col.ink);
      c.beginPath(); c.arc(h[0] + 38, h[1] + 28, 16, 0.3, 2.6); c.stroke();
      const bx = g.bx, by = g.by, w = mix(50, 90, open);
      rr(c, bx - w - 6, by - 6, 2 * w + 12, 24, 6, col.third);
      c.fillStyle = col.paper;
      [-1, 1].forEach(n => {
        c.beginPath(); c.moveTo(bx, by + 8); c.lineTo(bx + n * w, by); c.lineTo(bx + n * w, by - mix(14, 34, open)); c.lineTo(bx, by - mix(14, 20, open)); c.fill();
      });
      limb(c, [[bx, by + 6], [bx, by - mix(14, 20, open)]], 5, col.ink);
      arm(1);
      const q = g.tag;
      rr(c, q[0] - q[2] / 2, q[1] - q[3] / 2, q[2], q[3], 16, col.paper);
      c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      c.fillText(g.name, q[0], q[1] + 2, q[2] - 24);
      if (sleep > 0) {
        c.globalAlpha = sleep; c.fillStyle = col.paper;
        const zf = Math.max(44, 40 / g.u);
        c.font = "bold " + zf + "px Arial";
        for (let i = 0; i < 3; i++) c.fillText("z", h[0] + 20 + i * 52 + Math.sin(t * 2 + i) * 5, q[1] - q[3] / 2 - 32 - i * (zf + 8));
        c.globalAlpha = 1;
      }
      const f = clamp((s - 3.35) / 0.65, 0, 1);
      if (f > 0) {
        const k = f + Math.sin(f * Math.PI) * 0.25, y = q[1] - 150;
        c.translate(h[0], y); c.scale(k, k);
        c.globalAlpha = Math.min(1, f * 2);
        c.strokeStyle = col.accent; c.lineWidth = 10;
        for (let i = 0; i < 7; i++) {
          const a = Math.PI * (0.85 + i * 0.217), r = 92 + 6 * Math.sin(t * 6 + i);
          c.beginPath(); c.moveTo(Math.cos(a) * 72, Math.sin(a) * 72); c.lineTo(Math.cos(a) * r, Math.sin(a) * r); c.stroke();
        }
        dot(c, 0, 0, 56, "#ffd84a");
        rr(c, -27, 40, 54, 44, 8, col.paper);
        limb(c, [[-24, 60], [24, 60]], 6, col.ink);
        dot(c, -18, -18, 12, "rgba(255,255,255,0.7)");
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), q = g.tag;
      let x0 = Math.min(-450, q[0] - q[2] / 2), x1 = Math.max(450, q[0] + q[2] / 2), y0 = Math.min(G - 560, q[1] - q[3] / 2);
      if (g.s > 2.4 && g.s < 3.6) y0 = Math.min(y0, q[1] - q[3] / 2 - 3 * (Math.max(44, 40 / g.u) + 8) - 10);
      if (g.s > 3.35) y0 = Math.min(y0, q[1] - 260);
      return [Math.max(p.x - p.w / 2, p.x + x0 * g.u), Math.max(p.y - p.h / 2, p.y + y0 * g.u), Math.min(p.x + p.w / 2, p.x + x1 * g.u), Math.min(p.y + p.h / 2, p.y + (G + 24) * g.u)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [p.x + g.u * (g.feet[0][0] + g.feet[1][0]) / 2, p.y + g.u * G] } }; }
  };
})();
