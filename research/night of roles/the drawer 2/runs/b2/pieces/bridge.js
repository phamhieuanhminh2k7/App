KINDS["bridge"] = (function(){
  const names = ["gap", "pillar", "pillars", "deck", "truck"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => v * v * (3 - 2 * v);
  function geo(p) {
    const u = Math.min(p.w / 960, p.h / 1100), s = clamp(p.s, 0, 4);
    const fs = Math.max(64, 40 / u), label = String(p.label || "");
    const pw = Math.min(900, Math.max(220, label.length * fs * 0.62 + 70));
    const mid = ease(clamp(s, 0, 1)), side = ease(clamp(s - 1, 0, 1));
    const deck = ease(clamp(s - 2, 0, 1)), truck = ease(clamp(s - 3, 0, 1));
    return { u, fs, label, pw, mid, side, deck, truck, tx: -640 + 640 * truck };
  }
  const rr = (c, x, y, w, h, r, f) => { c.fillStyle = f; c.beginPath(); c.roundRect(x, y, w, h, r); c.fill(); };
  const disc = (c, x, y, r, f) => { c.fillStyle = f; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y); c.scale(g.u, g.u);
      rr(c, -340, 150, 680, 190, 0, col.second);
      [[-170, g.side], [0, g.mid], [170, g.side]].forEach(a => {
        if (a[1] <= 0.001) return;
        const top = 320 - 320 * a[1];
        rr(c, a[0] - 34, top, 68, 320 - top, 4, col.third);
        rr(c, a[0] - 48, top, 96, Math.min(26, 320 - top), 6, col.third);
        c.fillStyle = "rgba(0,0,0,0.2)"; c.fillRect(a[0] + 10, top, 24, 320 - top);
        c.strokeStyle = "rgba(0,0,0,0.3)"; c.lineWidth = 4;
        for (let y = top + 55; y < 310; y += 45) { c.beginPath(); c.moveTo(a[0] - 34, y); c.lineTo(a[0] + 34, y); c.stroke(); }
      });
      c.save(); c.globalAlpha *= 0.45; c.fillStyle = col.second; c.fillRect(-340, 150, 680, 190); c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 7; c.lineCap = "round";
      for (let i = 0; i < 12; i++) {
        const x = -280 + (i % 4) * 170 + (i > 3 && i < 8 ? 60 : 0) + 12 * Math.sin(t * 1.5 + i), y = 180 + Math.floor(i / 4) * 55;
        c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + 25, y - 10, x + 50, y); c.stroke();
      }
      [-1, 1].forEach(d => {
        c.fillStyle = col.third; c.beginPath();
        c.moveTo(d * 480, -40); c.lineTo(d * 330, -40); c.lineTo(d * 290, 340); c.lineTo(d * 480, 340); c.fill();
        c.fillStyle = "rgba(0,0,0,0.28)"; c.fill();
        rr(c, d < 0 ? -480 : 326, -46, 154, 30, 8, col.accent);
      });
      if (g.deck > 0.001) {
        const w = 680 * g.deck;
        rr(c, -340, -46, w, 46, 5, col.paper);
        c.fillStyle = col.ink; c.fillRect(-340, -46, w, 12);
        c.strokeStyle = col.paper; c.lineWidth = 8;
        c.beginPath(); c.moveTo(-340, -96); c.lineTo(-340 + w, -96);
        for (let x = 0; x <= w; x += 68) { c.moveTo(-340 + x, -96); c.lineTo(-340 + x, -46); }
        c.stroke();
      }
      if (g.truck > 0.001) {
        const x = g.tx;
        rr(c, x - 125, -190, 160, 110, 10, col.accent);
        rr(c, x + 42, -160, 82, 80, 16, col.paper);
        rr(c, x + 70, -146, 42, 34, 6, col.second);
        rr(c, x - 125, -90, 250, 20, 6, col.ink);
        [-80, -20, 84].forEach(dx => {
          disc(c, x + dx, -72, 27, col.ink); disc(c, x + dx, -72, 11, col.paper);
          c.strokeStyle = col.ink; c.lineWidth = 4; const a = x / 27;
          c.beginPath(); c.moveTo(x + dx, -72); c.lineTo(x + dx + 11 * Math.cos(a), -72 + 11 * Math.sin(a)); c.stroke();
        });
      }
      if (g.label) {
        rr(c, -g.pw / 2, 450 - g.fs * 0.7, g.pw, g.fs * 1.4, 24, col.paper);
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.label, 0, 450, g.pw - 40);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let top = -46;
      if (g.mid > 0.001) top = Math.min(top, 320 - 320 * g.mid);
      if (g.deck > 0.001) top = -100;
      if (g.truck > 0.001 && g.tx + 125 > -480) top = -190;
      const bottom = g.label ? 450 + g.fs * 0.7 : 340;
      return [p.x - 480 * g.u, p.y + top * g.u, p.x + 480 * g.u, p.y + bottom * g.u];
    },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 4))], anchors: { deck: [p.x, p.y - 46 * g.u], left: [p.x - 400 * g.u, p.y - 46 * g.u], right: [p.x + 400 * g.u, p.y - 46 * g.u] } };
    }
  };
})();
