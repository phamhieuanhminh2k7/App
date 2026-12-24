KINDS["tank"] = (function(){
  const names = ["full", "half", "reserve"];
  const PI = Math.PI;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (s, v) => { s = clamp(s, 0, v.length - 1); const i = Math.floor(s), j = Math.min(i + 1, v.length - 1); return v[i] + (v[j] - v[i]) * (s - i); };
  const geo = p => {
    const s = clamp(p.s, 0, 2), k = Math.min(p.w / 960, p.h / 1100);
    const full = Number(p.full) || 1;
    const low = clamp((Number(p.reserve) || 0) / full, 0.1, 0.4);
    const level = lerp(s, [1, 0.5, low]);
    const vals = [Number(p.full), Number(p.half), Number(p.reserve)];
    const value = Math.abs(s - Math.round(s)) < 0.01 ? vals[Math.round(s)] : Math.round(lerp(s, vals));
    return { s, k, level, value, warn: clamp(s - 1, 0, 1) };
  };
  function fit(c, text, size, max) {
    c.font = "bold " + size + "px Arial";
    const w = c.measureText(text).width;
    if (w > max) c.font = "bold " + Math.max(40 / c.k, Math.floor(size * max / w)) + "px Arial";
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, t = p.t || 0;
      c.save();
      c.translate(p.x, p.y); c.scale(g.k, g.k);
      c.lineCap = "round"; c.lineJoin = "round";
      c.strokeStyle = col.paper; c.lineWidth = 18;
      c.beginPath(); c.moveTo(-200, -395); c.quadraticCurveTo(190, -480, 190, -250); c.stroke();
      c.fillStyle = col.paper; c.fillRect(-260, -390, 60, 70); c.fillRect(-285, -430, 110, 46);
      const body = () => { c.beginPath(); c.roundRect(-360, -330, 260, 760, [120, 120, 50, 50]); };
      c.save(); body(); c.clip();
      const top = 430 - 760 * g.level;
      const water = () => { c.beginPath(); c.moveTo(-370, 440); c.lineTo(-370, top); for (let i = 0; i <= 14; i++) c.lineTo(-370 + i * 20, top + Math.sin(i * 0.8 + t * 2) * 6 * clamp((1 - g.level) * 8, 0, 1)); c.lineTo(-90, 440); c.closePath(); };
      c.fillStyle = col.second; water(); c.fill();
      c.save(); c.globalAlpha *= g.warn; c.fillStyle = col.accent; water(); c.fill(); c.restore();
      c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 14; body(); c.stroke();
      const cx = 190, cy = -20;
      c.fillStyle = col.paper; c.beginPath(); c.arc(cx, cy, 230, 0, 7); c.fill();
      const ang = f => PI * 0.75 + f * PI * 1.5;
      const arc = (color, f) => { c.strokeStyle = color; c.lineWidth = 26; c.lineCap = "butt"; c.beginPath(); c.arc(cx, cy, 196, ang(0), ang(f)); c.stroke(); };
      arc(col.accent, 0.25);
      c.strokeStyle = col.ink; c.lineWidth = 8;
      for (let i = 0; i <= 8; i++) { const a = ang(i / 8); c.beginPath(); c.moveTo(cx + Math.cos(a) * 178, cy + Math.sin(a) * 178); c.lineTo(cx + Math.cos(a) * 214, cy + Math.sin(a) * 214); c.stroke(); }
      const a = ang(g.level) + Math.sin(t * 3) * 0.012;
      const needle = color => { c.strokeStyle = color; c.lineWidth = 18; c.lineCap = "round"; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + Math.cos(a) * 160, cy + Math.sin(a) * 160); c.stroke(); c.fillStyle = color; c.beginPath(); c.arc(cx, cy, 26, 0, 7); c.fill(); };
      needle(col.ink);
      c.save(); c.globalAlpha *= g.warn; needle(col.accent); c.restore();
      c.k = g.k;
      c.fillStyle = col.ink; c.textAlign = "center"; c.textBaseline = "middle";
      const num = String(g.value);
      fit(c, num, Math.max(100, 40 / g.k), 230); c.fillText(num, cx, cy + 105);
      const unit = String(p.unit == null ? "" : p.unit);
      fit(c, unit, Math.max(52, 40 / g.k), 200); c.fillText(unit, cx, cy + 175);
      delete c.k;
      if (g.warn > 0) {
        c.globalAlpha *= g.warn;
        c.fillStyle = col.accent; c.font = "bold " + Math.max(76, 40 / g.k) + "px Arial";
        c.fillText("RESERVE", cx, 320 + (1 - g.warn) * 40);
      }
      c.restore();
    },
    box(p) { const g = geo(p); return [p.x - 367 * g.k, p.y - 430 * g.k, p.x + 420 * g.k, p.y + 437 * g.k]; },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { gauge: [p.x + 190 * g.k, p.y - 20 * g.k], valve: [p.x - 230 * g.k, p.y - 430 * g.k], level: [p.x - 230 * g.k, p.y + (430 - 760 * g.level) * g.k] } }; }
  };
})();
