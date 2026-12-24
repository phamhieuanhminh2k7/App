KINDS["piggy"] = (function(){
  const names = ["empty", "coins", "half", "full", "broken"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const key = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  function geo(p) {
    const u = Math.min(p.w / 960, p.h / 1100), s = clamp(p.s, 0, 4);
    const fs = Math.max(64, 40 / u), label = String(p.label || "");
    const pw = Math.min(900, Math.max(220, label.length * fs * 0.62 + 70));
    const sx = key(s, [1, 1, 1, 1.13, 1.08]), sy = key(s, [1, 1, 1, 1.09, 1.04]);
    return { u, s, fs, label, pw, sx, sy, rx: 280 * sx, ry: 215 * sy,
      level: key(s, [0, 0.17, 0.5, 1, 0.12]), fall: key(s, [0, 1, 0.8, 0, 0]),
      full: key(s, [0, 0, 0, 1, 0]), broke: clamp(s - 3, 0, 1) };
  }
  const ell = (c, x, y, rx, ry, f, a) => { c.fillStyle = f; c.beginPath(); c.ellipse(x, y, rx, ry, a || 0, 0, Math.PI * 2); c.fill(); };
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  const coin = (c, col, x, y, rx, ry, a) => {
    ell(c, x, y, rx, ry, col.accent, a);
    c.strokeStyle = col.ink; c.lineWidth = 3; c.stroke();
    c.beginPath(); c.ellipse(x, y, rx * 0.55, ry * 0.55, a || 0, 0, Math.PI * 2); c.stroke();
  };
  function pig(c, g, col) {
    const cy = 50, rx = g.rx, ry = g.ry;
    c.strokeStyle = col.second; c.lineWidth = 18; c.lineCap = "round";
    c.beginPath(); c.moveTo(-rx + 10, cy - 20); c.bezierCurveTo(-rx - 90, cy - 30, -rx - 40, cy - 120, -rx - 30, cy - 60); c.stroke();
    [-170, -80, 80, 170].forEach(x => rr(c, x * g.sx - 35, cy + ry - 60, 70, 325 - (cy + ry - 60), 20, col.second));
    c.fillStyle = col.second; c.beginPath(); c.moveTo(rx * 0.4, cy - ry * 0.8); c.lineTo(rx * 0.68, cy - ry - 85); c.lineTo(rx * 0.82, cy - ry * 0.55); c.fill();
    ell(c, 0, cy, rx, ry, col.second);
    ell(c, -rx * 0.35, cy - ry * 0.55, rx * 0.3, ry * 0.16, "rgba(255,255,255,0.3)", -0.35);
    ell(c, rx + 5, cy + 10, 55, 72, col.second);
    ell(c, rx + 22, cy + 10, 34, 54, "rgba(0,0,0,0.14)");
    ell(c, rx + 22, cy - 10, 9, 14, col.ink); ell(c, rx + 22, cy + 30, 9, 14, col.ink);
    ell(c, rx * 0.68, cy - ry * 0.3, 16, 18, col.ink);
    rr(c, -85, cy - ry + 14, 110, 20, 10, col.ink);
    const wx = -45, wy = cy + 25, r = 130;
    ell(c, wx, wy, r + 16, r + 16, col.paper);
    ell(c, wx, wy, r, r, col.ground);
    c.save(); c.beginPath(); c.arc(wx, wy, r, 0, Math.PI * 2); c.clip();
    if (g.level > 0.001) {
      const surf = wy + r - 2 * r * g.level;
      let row = 0;
      for (let y = wy + r - 18; y > surf - 4; y -= 27, row++)
        for (let x = wx - r + (row % 2) * 30; x <= wx + r + 30; x += 60)
          coin(c, col, x, y, 33, 17, ((row + Math.round(x / 60)) % 3 - 1) * 0.15);
    }
    c.restore();
    c.strokeStyle = "rgba(255,255,255,0.45)"; c.lineWidth = 12;
    c.beginPath(); c.arc(wx, wy, r - 20, 3.5, 4.4); c.stroke();
  }
  const zig = [[10, -450], [10, -170], [55, -90], [5, -10], [70, 70], [15, 150], [60, 230], [20, 345], [20, 450]];
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0, b = g.broke;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      ell(c, 0, 325, 360, 30, "rgba(0,0,0,0.25)");
      if (b <= 0.001) pig(c, g, col);
      else [-1, 1].forEach(d => {
        c.save();
        c.translate(d * 45 * b, 325); c.rotate(d * 0.11 * b); c.translate(0, -325);
        c.beginPath(); c.moveTo(d * 600, -450);
        zig.forEach(q => c.lineTo(q[0], q[1]));
        c.lineTo(d * 600, 450); c.closePath(); c.clip();
        pig(c, g, col);
        c.strokeStyle = col.ink; c.lineWidth = 12 * Math.min(1, b * 3);
        if (c.lineWidth > 0) {
          c.beginPath(); c.ellipse(0, 50, g.rx, g.ry, 0, 0, Math.PI * 2); c.clip();
          c.beginPath(); zig.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke();
        }
        c.restore();
      });
      const slotY = 50 - g.ry + 24;
      if (g.full > 0.001) {
        c.save(); c.globalAlpha *= g.full;
        [[-62, -0.3], [-28, 0.15], [4, 0.4]].forEach((a, i) => coin(c, col, a[0], slotY - 18 * g.full - (i === 1 ? 14 : 0), 16, 34, a[1]));
        c.restore();
      }
      if (g.fall > 0.001) {
        c.save(); c.globalAlpha *= g.fall;
        for (let i = 0; i < 3; i++) {
          const k = (((t * 0.7 + i / 3 + g.s * 1.5) % 1) + 1) % 1;
          const y = -420 + (slotY - 36 + 420) * k * k;
          coin(c, col, -30, y, 14 + 24 * Math.abs(Math.cos(k * 5 + i)), 38, 0);
        }
        c.restore();
      }
      if (b > 0.001) {
        c.save(); c.globalAlpha *= Math.min(1, b * 4);
        [[-420, 330], [-340, 350], [-255, 325], [-150, 355], [-60, 335], [30, 358], [125, 332], [220, 355], [305, 328], [390, 348], [430, 310], [-385, 295]].forEach((q, i) => {
          const x = 20 + (q[0] - 20) * b, y = 160 + (q[1] - 160) * b * b - 90 * Math.sin(Math.PI * b) * (i % 3 + 1) / 3;
          coin(c, col, x, y, 34, 17, (i % 5 - 2) * 0.18);
        });
        c.restore();
      }
      if (g.label) {
        rr(c, -g.pw / 2, 460 - g.fs * 0.7, g.pw, g.fs * 1.4, 24, col.paper);
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.label, 0, 460, g.pw - 40);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), b = g.broke;
      let top = 50 - g.ry - 85, left = -g.rx - 75, right = g.rx + 60;
      if (g.fall > 0.001) top = Math.min(top, -458);
      left -= 70 * b; right += 75 * b;
      if (b > 0.001) { left = Math.min(left, 20 - 475 * b); right = Math.max(right, 20 + 445 * b); }
      let bottom = 355 + 22 * b;
      if (g.label) { left = Math.min(left, -g.pw / 2); right = Math.max(right, g.pw / 2); bottom = 460 + g.fs * 0.7; }
      return [p.x + Math.max(-480, left) * g.u, p.y + top * g.u, p.x + Math.min(480, right) * g.u, p.y + bottom * g.u];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(g.s)], anchors: { slot: [p.x - 30 * g.u, p.y + (50 - g.ry + 24) * g.u], window: [p.x - 45 * g.u, p.y + 75 * g.u] } };
    }
  };
})();
