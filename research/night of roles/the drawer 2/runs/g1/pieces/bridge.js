KINDS["bridge"] = (function(){
  const names = ["gap", "pillar", "pillars", "deck", "truck"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => { v = clamp(v, 0, 1); return v * v * (3 - 2 * v); };
  const OY = -110;
  function geo(p) {
    const k = Math.min(p.w / 960, p.h / 1100), s = clamp(p.s, 0, 4);
    const text = p.label == null ? "" : String(p.label), fs = Math.max(72, 40 / k);
    const tw = text ? clamp(text.length * fs * 0.62 + 90, 240, 900) : 0, th = fs * 1.4;
    return { k, s, text, fs, tw, th, mid: ease(s), sides: ease(s - 1), deck: ease(s - 2), truck: clamp(s - 3, 0, 1), tx: -355 + 355 * ease(s - 3) };
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      c.save();
      c.beginPath(); c.rect(p.x - p.w / 2, p.y - p.h / 2, p.w, p.h); c.clip();
      c.translate(p.x, p.y + OY * g.k); c.scale(g.k, g.k);
      const rect = (x, y, w, h, fill) => { c.fillStyle = fill; c.fillRect(x, y, w, h); };
      rect(-340, 180, 680, 220, col.second);
      for (const q of [[-165, g.sides], [0, g.mid], [165, g.sides]]) {
        const x = q[0], top = 320 - 298 * q[1], h = 320 - top;
        if (h < 0.5) continue;
        rect(x - 38, top, 76, h, "#b9b4aa");
        rect(x + 12, top, 26, h, "rgba(0,0,0,0.18)");
        rect(x - 50, top, 100, Math.min(24, h), "#d3cec3");
        c.strokeStyle = "rgba(0,0,0,0.25)"; c.lineWidth = 4;
        for (let y = top + 60; y < 320; y += 48) { c.beginPath(); c.moveTo(x - 38, y); c.lineTo(x + 38, y); c.stroke(); }
      }
      c.globalAlpha = 0.5; rect(-340, 180, 680, 220, col.second); c.globalAlpha = 1;
      c.strokeStyle = "rgba(255,255,255,0.65)"; c.lineWidth = 7; c.lineCap = "round";
      for (let i = 0; i < 9; i++) {
        const x = -270 + (i % 3) * 230 + (Math.floor(i / 3) % 2) * 70 + Math.sin(t * 1.5 + i) * 12, y = 205 + Math.floor(i / 3) * 70;
        c.beginPath(); c.moveTo(x - 30, y); c.quadraticCurveTo(x, y - 14, x + 30, y); c.stroke();
      }
      for (const d of [-1, 1]) {
        c.fillStyle = "#8a6a4c"; c.beginPath(); c.moveTo(d * 480, 22); c.lineTo(d * 330, 22); c.lineTo(d * 285, 400); c.lineTo(d * 480, 400); c.closePath(); c.fill();
        c.fillStyle = col.third; c.beginPath(); c.roundRect(d < 0 ? -480 : 322, 22, 158, 36, 12); c.fill();
      }
      if (g.deck > 0.001) {
        const w = 960 * g.deck;
        rect(-480, -22, w, 44, "#4a4a52");
        rect(-480, -22, w, 9, "#8d8d97");
        for (let x = -450; x + 40 < -480 + w; x += 90) rect(x, -2, 40, 6, "#f3e7b3");
      }
      if (g.truck > 0.001) {
        const x = g.tx;
        c.globalAlpha = clamp(g.truck * 4, 0, 1);
        const bob = Math.sin(t * 8) * 1.5;
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(x - 115, -178 + bob, 145, 125, 12); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 6; c.stroke();
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(x + 36, -142 + bob, 80, 94, [12, 36, 8, 8]); c.fill(); c.stroke();
        rect(x + 56, -127 + bob, 42, 34, "#cfeaf5");
        rect(x - 115, -62 + bob, 231, 20, "#2d2d33");
        for (const dx of [-75, -20, 78]) {
          c.fillStyle = "#1d1d22"; c.beginPath(); c.arc(x + dx, -50, 28, 0, Math.PI * 2); c.fill();
          c.fillStyle = "#c9c9cf"; c.beginPath(); c.arc(x + dx, -50, 11, 0, Math.PI * 2); c.fill();
          const a = (x + 355) / 28;
          c.strokeStyle = "#1d1d22"; c.lineWidth = 4; c.beginPath(); c.moveTo(x + dx - Math.cos(a) * 11, -50 - Math.sin(a) * 11); c.lineTo(x + dx + Math.cos(a) * 11, -50 + Math.sin(a) * 11); c.stroke();
        }
        c.globalAlpha = 1;
      }
      if (g.text) {
        c.fillStyle = col.paper; c.beginPath(); c.roundRect(-g.tw / 2, 510 - g.th / 2, g.tw, g.th, 24); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = 5; c.stroke();
        c.fillStyle = col.ink; c.font = "bold " + g.fs + "px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
        c.fillText(g.text, 0, 512, g.tw - 50);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), y0 = g.truck > 0.001 ? -183 : g.deck > 0.001 ? -22 : g.mid > 0.93 ? Math.min(22, 320 - 298 * g.mid) : 22;
      const y1 = g.text ? 510 + g.th / 2 : 400, cy = p.y + OY * g.k;
      return [p.x - 480 * g.k, cy + y0 * g.k, p.x + 480 * g.k, Math.min(p.y + p.h / 2, cy + y1 * g.k)];
    },
    report(p) {
      const g = geo(p), Y = y => p.y + (OY + y) * g.k;
      return { state: names[Math.round(g.s)], anchors: { left: [p.x - 400 * g.k, Y(-22)], middle: [p.x, Y(-22)], right: [p.x + 400 * g.k, Y(-22)] } };
    }
  };
})();
