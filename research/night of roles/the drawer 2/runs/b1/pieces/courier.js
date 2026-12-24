KINDS["courier"] = (function(){
  const names = ["walking", "door", "down", "knock", "leaving"], G = 420, SKIN = "#e8b48c";
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => a + (b - a) * t;
  const key = (s, v) => { const i = Math.floor(s), j = Math.min(i + 1, v.length - 1), f = s - i, e = f * f * (3 - 2 * f); return mix(v[i], v[j], e); };
  const near = (s, k) => clamp(1 - Math.abs(s - k) * 2, 0, 1);
  function ik(a, b, l1, l2, k) {
    const dx = b[0] - a[0], dy = b[1] - a[1], r = Math.hypot(dx, dy) || 1, d = clamp(r, Math.abs(l1 - l2) + 1, l1 + l2 - 0.01), ux = dx / r, uy = dy / r;
    const q = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - q * q));
    return [[a[0] + ux * q - uy * h * k, a[1] + uy * q + ux * h * k], [a[0] + ux * d, a[1] + uy * d]];
  }
  function limb(c, pts, w, colour) {
    c.strokeStyle = colour; c.lineWidth = w; c.lineCap = "round"; c.lineJoin = "round";
    c.beginPath(); c.moveTo(pts[0][0], pts[0][1]); c.lineTo(pts[1][0], pts[1][1]); c.lineTo(pts[2][0], pts[2][1]); c.stroke();
  }
  const dot = (c, x, y, r, f) => { c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); };
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  function geo(p) {
    const s = clamp(p.s || 0, 0, 4), t = p.t || 0, u = Math.min(p.w / 960, p.h / 1100);
    const x = key(s, [-260, 60, -60, 60, -260]), dir = key(s, [1, 1, 1, 1, -1]), walk = key(s, [1, 0, 0, 0, 1]);
    const lean = key(s, [0.08, 0.04, 1.1, 0.03, 0.08]), hipY = G - key(s, [300, 310, 200, 310, 300]) - walk * 4 * Math.sin(t * 6);
    const ph = (x + 260) / 50 + 1.1;
    const feet = [-1, 1].map(n => {
      const a = ph + (n > 0 ? 0 : Math.PI);
      return [x + mix(n * 32, dir * 95 * Math.sin(a), walk), G - 14 - walk * Math.max(0, Math.cos(a)) * 55];
    });
    const hip = [x, hipY], sh = [x + Math.sin(lean) * dir * 240, hipY - Math.cos(lean) * 240];
    const head = [sh[0] + Math.sin(lean * 0.8) * dir * 92, sh[1] - Math.cos(lean * 0.8) * 92];
    const down = clamp(s - 1, 0, 1), e = down * down * (3 - 2 * down);
    const box = [mix(x + dir * 120, 185, e), mix(hipY - 130, G - 60, e)];
    const hold = [[box[0] - 45, box[1] + 25], [box[0] + 5, box[1] + 50]];
    const rest = [[x - 25 - dir * 30 * walk, hipY - 15], [x + 25 + dir * 40 * walk, hipY - 15]];
    const knock = [rest[0], [262 - Math.abs(Math.sin(t * 7)) * 30, G - 525]];
    const let_ = clamp(s - 2, 0, 1), go = clamp(s - 3, 0, 1);
    const hands = [0, 1].map(i => [0, 1].map(j => s <= 2 ? hold[i][j] : s <= 3 ? mix(hold[i][j], knock[i][j], let_) : mix(knock[i][j], rest[i][j], go)));
    const fs = Math.max(46, 40 / u), name = String(p.name || ""), half = p.w / 2 / u;
    const tw = Math.min(name.length * fs * 0.62 + 36, half * 1.2);
    const tag = [clamp(head[0], -half + tw / 2 + 4, half - tw / 2 - 4), head[1] - 150, tw, fs + 20];
    return { s, t, u, x, dir, hip, sh, head, feet, hands, box, fs, name, tag };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, d = g.dir;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      rr(c, -450, G, 900, 14, 7, "rgba(0,0,0,0.22)");
      rr(c, 232, G - 682, 224, 682, 10, col.paper);
      rr(c, 250, G - 662, 188, 662, 6, col.second);
      rr(c, 280, G - 620, 128, 220, 8, "rgba(0,0,0,0.18)");
      rr(c, 280, G - 280, 128, 220, 8, "rgba(0,0,0,0.18)");
      dot(c, 282, G - 340, 15, col.ink);
      c.fillStyle = "rgba(0,0,0,0.22)"; c.beginPath(); c.ellipse(g.x, G + 6, 110, 16, 0, 0, 7); c.fill();
      const arm = i => {
        const a = ik(g.sh, g.hands[i], 115, 112, d);
        limb(c, [g.sh, a[0], a[1]], 44, col.accent); dot(c, a[1][0], a[1][1], 27, SKIN);
      };
      const leg = i => {
        const a = ik(g.hip, g.feet[i], 160, 155, -d);
        limb(c, [g.hip, a[0], a[1]], 56, col.third);
        rr(c, a[1][0] - 34 + d * 16, a[1][1] - 16, 68, 32, 15, col.ink);
      };
      arm(0); leg(0); leg(1);
      limb(c, [g.hip, [(g.hip[0] + g.sh[0]) / 2, (g.hip[1] + g.sh[1]) / 2], g.sh], 118, col.accent);
      const h = g.head;
      dot(c, h[0], h[1], 82, SKIN);
      dot(c, h[0] + d * 40, h[1] - 2, 9, col.ink);
      c.strokeStyle = col.ink; c.lineWidth = 6; c.beginPath(); c.arc(h[0] + d * 38, h[1] + 28, 18, 0.3, 2.6); c.stroke();
      c.fillStyle = col.third; c.beginPath(); c.arc(h[0], h[1] - 24, 82, Math.PI, 2 * Math.PI); c.fill();
      rr(c, h[0] - 40 + d * 72, h[1] - 38, 80, 20, 10, col.third);
      const b = g.box;
      rr(c, b[0] - 75, b[1] - 60, 150, 120, 10, "#c8945a");
      rr(c, b[0] - 14, b[1] - 60, 28, 120, 0, col.paper);
      rr(c, b[0] - 75, b[1] - 60, 150, 18, 6, "rgba(0,0,0,0.15)");
      arm(1);
      const k = near(g.s, 3);
      if (k > 0) {
        c.globalAlpha = k; c.strokeStyle = col.ink; c.lineWidth = 8; c.lineCap = "round";
        const fx = 248, fy = G - 525, z = 1 + 0.15 * Math.sin(g.t * 14);
        [-2.4, -1.9, -1.4].forEach(a => { c.beginPath(); c.moveTo(fx + Math.cos(a) * 48 * z, fy + Math.sin(a) * 48 * z); c.lineTo(fx + Math.cos(a) * 88 * z, fy + Math.sin(a) * 88 * z); c.stroke(); });
        c.globalAlpha = 1;
      }
      const q = g.tag;
      rr(c, q[0] - q[2] / 2, q[1] - q[3] / 2, q[2], q[3], 16, col.paper);
      c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      c.fillText(g.name, q[0], q[1] + 2, q[2] - 24);
      c.restore();
    },
    box(p) {
      const g = geo(p), q = g.tag;
      const x0 = Math.min(-450, q[0] - q[2] / 2), x1 = Math.max(456, q[0] + q[2] / 2);
      const y0 = Math.min(G - 682, q[1] - q[3] / 2), y1 = G + 24;
      return [Math.max(p.x - p.w / 2, p.x + x0 * g.u), Math.max(p.y - p.h / 2, p.y + y0 * g.u), Math.min(p.x + p.w / 2, p.x + x1 * g.u), Math.min(p.y + p.h / 2, p.y + y1 * g.u)];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { feet: [p.x + g.u * (g.feet[0][0] + g.feet[1][0]) / 2, p.y + g.u * G] } }; }
  };
})();
