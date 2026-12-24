KINDS["new_data11"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t * t * (3 - 2 * t);
  const words = ["earn", "vs", "own"];
  const PW = 124, PH = 168, LINE = 6;
  const geo = p => {
    const x0 = p.x - p.w / 2, y0 = p.y - p.h / 2;
    const side = Math.max(140, p.w * 0.15), W = p.w - side, cx = x0 + W / 2;
    const pitch = W / 10, r = Math.min(pitch * 0.3, p.h * 0.024), top = y0 + p.h * 0.03;
    const a = Math.min(W / 13.5, p.h * 0.06), b = Math.min(W / 10.5, p.h * 0.05);
    const s = clamp(p.s, 0, 1), coins = [];
    for (let i = 0; i < 100; i++) {
      let x = cx + (i % 10 - 4.5) * b, y = y0 + p.h * 0.48 + (Math.floor(i / 10) + 0.5) * b, d = b, m = 0;
      if (i < 52) {
        m = ease(clamp(s * 1.4 - (i / 51) * 0.4, 0, 1));
        x += (cx + (i % 13 - 6) * a - x) * m;
        y += (y0 + p.h * 0.22 + (Math.floor(i / 13) + 0.5) * a - y) * m;
        d += (a - b) * m;
      }
      coins.push({ x, y, r: d * 0.42, m });
    }
    return { W, cx, pitch, r, top, coins, lx: x0 + W + side / 2 };
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col;
      c.save();
      c.fillStyle = col.accent;
      for (let i = 0; i < 10; i++) {
        const x = g.cx + (i - 4.5) * g.pitch;
        c.beginPath(); c.arc(x, g.top + g.r, g.r, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.roundRect(x - g.r * 1.3, g.top + g.r * 2.3, g.r * 2.6, g.r * 2.5, [g.r * 1.2, g.r * 1.2, g.r * 0.3, g.r * 0.3]); c.fill();
      }
      const one = k => {
        c.fillStyle = col.accent; c.beginPath(); c.arc(k.x, k.y, k.r, 0, Math.PI * 2); c.fill();
        c.strokeStyle = col.ink; c.lineWidth = Math.max(2, k.r * 0.14);
        c.beginPath(); c.arc(k.x, k.y, k.r * 0.62, 0, Math.PI * 2); c.stroke();
      };
      for (let i = 52; i < 100; i++) one(g.coins[i]);
      for (let i = 51; i >= 0; i--) one(g.coins[i]);
      c.fillStyle = col.paper; c.strokeStyle = col.accent; c.lineWidth = LINE;
      c.beginPath(); c.roundRect(g.lx - PW / 2, p.y - PH / 2, PW, PH, 22); c.fill(); c.stroke();
      c.fillStyle = col.ink; c.font = "bold 44px Arial"; c.textAlign = "center"; c.textBaseline = "middle";
      words.forEach((w, i) => c.fillText(w, g.lx, p.y + (i - 1) * 50));
      c.restore();
    },
    box(p) {
      const g = geo(p), hw = (PW + LINE) / 2, hh = (PH + LINE) / 2;
      let x0 = g.cx - 4.5 * g.pitch - g.r * 1.3, y0 = g.top, x1 = g.lx + hw, y1 = p.y + hh;
      for (const k of g.coins) {
        x0 = Math.min(x0, k.x - k.r); y0 = Math.min(y0, k.y - k.r);
        x1 = Math.max(x1, k.x + k.r); y1 = Math.max(y1, k.y + k.r);
      }
      return [x0, y0, x1, y1];
    },
    report(p) {
      const g = geo(p);
      return { state: p.s < 0.5 ? "first" : "second", anchors: { people: [g.cx, g.top], label: [g.lx, p.y] } };
    }
  };
})();