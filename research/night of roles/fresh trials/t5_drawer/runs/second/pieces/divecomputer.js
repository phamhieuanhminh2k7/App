KINDS["divecomputer"] = (function(){
  const names = ["zero", "counting", "safety", "done"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const geo = p => ({ s: clamp(p.s, 0, 3), k: Math.min(p.w / 960, p.h / 1100) });
  function words(c, text, x, y, maxW, maxH, size, min) {
    const list = String(text == null ? "" : text).split(/\s+/).filter(Boolean);
    let lines;
    for (;;) {
      c.font = "bold " + size + "px Arial";
      lines = [];
      for (const w of list) {
        const last = lines[lines.length - 1];
        if (last !== undefined && c.measureText(last + " " + w).width <= maxW) lines[lines.length - 1] = last + " " + w;
        else lines.push(w);
      }
      if (size <= min || (lines.length * size * 1.1 <= maxH && lines.every(l => c.measureText(l).width <= maxW))) break;
      size = Math.max(min, size - 4);
    }
    lines.forEach((l, i) => c.fillText(l, x, y + (i - (lines.length - 1) / 2) * size * 1.1));
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = g.s, min = Math.max(40, 40 / g.k);
      c.save();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = col.paper; c.lineWidth = 10;
      c.fillStyle = col.second;
      for (const y of [-535, 335]) { c.beginPath(); c.roundRect(-190, y, 380, 200, 50); c.fill(); c.stroke(); }
      c.fillStyle = col.paper;
      for (let i = 0; i < 3; i++) { c.beginPath(); c.arc(0, 420 + i * 36, 10, 0, 7); c.fill(); }
      c.fillStyle = col.third; c.beginPath(); c.roundRect(-345, -390, 690, 780, 140); c.fill(); c.stroke();
      for (const y of [-150, 90]) { c.beginPath(); c.roundRect(338, y, 42, 80, 16); c.fill(); c.stroke(); }
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(-280, -320, 560, 640, 80); c.fill();
      c.textAlign = "center"; c.textBaseline = "middle";
      const screen = (n, fn) => {
        const a = clamp((0.5 - Math.abs(s - n)) * 4 + (n === 1 && s < 1 ? 9 : 0), 0, 1);
        if (a <= 0) return;
        c.save(); c.globalAlpha *= a; c.translate(0, (n - s) * 40 * (n === 1 && s < 1 ? 0 : 1)); c.fillStyle = col.ink; fn(); c.restore();
      };
      screen(1, () => {
        const f = clamp(s, 0, 1);
        const val = v => f >= 0.999 ? String(v) : String(Math.round((Number(v) || 0) * f));
        words(c, "DEPTH", 0, -235, 480, 70, Math.max(58, min), min);
        words(c, val(p.depth), 0, -115, 480, 180, 180, min);
        c.fillRect(-220, 0, 440, 8);
        words(c, "MINUTES", 0, 75, 480, 70, Math.max(58, min), min);
        words(c, val(p.minutes), 0, 195, 480, 180, 180, min);
      });
      screen(2, () => {
        words(c, p.stop, 0, -90, 480, 320, 110, min);
        const left = clamp(1 - (s - 1.6) * 1.1 - 0.02 * Math.sin((p.t || 0) * 3), 0.1, 1);
        c.strokeStyle = col.ink; c.lineWidth = 10; c.beginPath(); c.roundRect(-230, 130, 460, 90, 30); c.stroke();
        c.fillStyle = col.accent; c.beginPath(); c.roundRect(-215, 145, 430 * left, 60, 20); c.fill();
      });
      screen(3, () => {
        const f = clamp((s - 2.5) * 2, 0, 1);
        c.strokeStyle = col.ink; c.lineWidth = 46;
        c.beginPath(); c.moveTo(-140, -80); c.lineTo(-40, 20);
        c.lineTo(-40 + 190 * f, 20 - 200 * f); c.stroke();
        words(c, "done", 0, 170, 480, 160, 140, min);
      });
      c.restore();
    },
    box(p) { const g = geo(p); return [p.x - 350 * g.k, p.y - 540 * g.k, p.x + 385 * g.k, p.y + 540 * g.k]; },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { screen: [p.x, p.y], top: [p.x, p.y - 390 * g.k] } }; }
  };
})();
