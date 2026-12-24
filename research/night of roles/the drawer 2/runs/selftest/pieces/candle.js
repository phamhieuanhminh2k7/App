KINDS["candle"] = (function(){
  const names = ["cold", "warm", "hot"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp3 = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const geo = p => { const H = p.h * 0.82, W = Math.min(p.w * 0.16, 150), top = p.y - p.h * 0.45, bot = top + H; return { H, W, top, bot, bulb: W * 0.9 }; };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, level = lerp3(p.s, [0.18, 0.55, 0.95]);
      c.save();
      c.fillStyle = "rgba(0,0,0,0.25)"; c.beginPath(); c.ellipse(p.x, g.bot + g.bulb, g.bulb * 1.2, 18, 0, 0, 7); c.fill();   // contact shadow
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(p.x - g.W / 2, g.top, g.W, g.H, g.W / 2); c.fill();                    // glass
      c.beginPath(); c.arc(p.x, g.bot, g.bulb, 0, 7); c.fill();
      const inner = g.W * 0.5, h = (g.H - g.W) * level;
      c.fillStyle = col.second; c.beginPath(); c.roundRect(p.x - inner / 2, g.bot - h, inner, h, inner / 2); c.fill();
      c.beginPath(); c.arc(p.x, g.bot, g.bulb * 0.72, 0, 7); c.fill();
      c.fillStyle = "rgba(255,255,255,0.5)"; c.fillRect(p.x - g.W * 0.36, g.top + g.W * 0.5, g.W * 0.1, g.H * 0.6);          // shine on one side
      c.strokeStyle = col.ink; c.lineWidth = 6;
      for (let i = 1; i <= 8; i++) { const y = g.bot - (g.H - g.W) * i / 9 - g.bulb; c.beginPath(); c.moveTo(p.x + g.W / 2, y); c.lineTo(p.x + g.W / 2 + 40, y); c.stroke(); }
      c.fillStyle = col.paper; c.font = "bold 80px Arial"; c.textAlign = "left"; c.textBaseline = "middle";
      const text = String(p.label || ""), room = p.x + p.w / 2 - (p.x + g.W / 2 + 70), w = c.measureText(text).width;
      if (w > room) c.font = "bold " + Math.max(40, Math.floor(80 * room / w)) + "px Arial";
      c.fillText(text, p.x + g.W / 2 + 70, g.bot - h);
      c.restore();
    },
    box(p) { const g = geo(p); return [p.x - g.bulb * 1.2, g.top, p.x + p.w / 2, g.bot + g.bulb + 18]; },
    report(p) { const g = geo(p); return { state: names[Math.round(clamp(p.s, 0, 2))], anchors: { top: [p.x, g.top] } }; }
  };
})();