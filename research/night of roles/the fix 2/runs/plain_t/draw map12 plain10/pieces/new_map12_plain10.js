KINDS["new_map12_plain10"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const geo = p => {
    const k = Math.min(p.w / 960, p.h / 1100);
    return { k, x0: p.x - 480 * k, y0: p.y - 550 * k };
  };
  // tunnel runs from lower left (south, mountains) to upper right (north, city)
  const A = [150, 850], B = [810, 370];
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s || 0, 0, 1), t = p.t || 0;
      const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy), ang = Math.atan2(dy, dx);
      c.save();
      c.translate(g.x0, g.y0);
      c.scale(g.k, g.k);
      c.lineCap = "round";
      c.lineJoin = "round";

      // tunnel: paper walls around a light inside
      const line = (w, style) => {
        c.strokeStyle = style; c.lineWidth = w;
        c.beginPath(); c.moveTo(A[0], A[1]); c.lineTo(B[0], B[1]); c.stroke();
      };
      line(330, col.paper);
      line(290, col.third);
      c.save();
      c.globalAlpha *= 0.55;
      line(290, col.ink);
      c.restore();

      c.save();
      c.translate(A[0], A[1]);
      c.rotate(ang);

      // road
      c.strokeStyle = col.paper; c.lineWidth = 12;
      c.beginPath(); c.moveTo(0, 105); c.lineTo(L, 105); c.stroke();

      // truck, drives up the slope
      const u = 150 + (L - 300) * s;
      c.translate(u, 105);

      // tank with water
      const tank = () => { c.beginPath(); c.roundRect(-145, -170, 185, 110, 50); };
      c.fillStyle = col.paper; tank(); c.fill();
      c.save();
      tank(); c.clip();
      c.fillStyle = col.accent;
      c.beginPath();
      c.moveTo(-150, -55);
      for (let x = -150; x <= 45; x += 5) c.lineTo(x, -130 + 8 * Math.sin(x / 22 + t * 4 + s * 12));
      c.lineTo(45, -55);
      c.closePath(); c.fill();
      c.restore();
      c.strokeStyle = col.ink; c.lineWidth = 7; tank(); c.stroke();

      // chassis
      c.fillStyle = col.paper;
      c.fillRect(-150, -62, 290, 24);

      // cab
      c.fillStyle = col.second;
      c.beginPath(); c.roundRect(50, -160, 100, 122, [30, 45, 10, 10]); c.fill();
      c.strokeStyle = col.ink; c.stroke();
      c.fillStyle = col.paper;
      c.beginPath(); c.roundRect(83, -142, 52, 48, 10); c.fill(); c.stroke();

      // wheels turn with distance
      for (const x of [-105, -35, 100]) {
        c.fillStyle = col.ink;
        c.beginPath(); c.arc(x, -34, 34, 0, Math.PI * 2); c.fill();
        c.strokeStyle = col.paper; c.lineWidth = 6; c.stroke();
        const a = (u - 150) / 34;
        c.beginPath();
        for (let i = 0; i < 2; i++) {
          const b = a + i * Math.PI / 2;
          c.moveTo(x - 20 * Math.cos(b), -34 - 20 * Math.sin(b));
          c.lineTo(x + 20 * Math.cos(b), -34 + 20 * Math.sin(b));
        }
        c.stroke();
      }
      c.restore();
      c.restore();
    },
    box(p) {
      const g = geo(p), r = 165;
      return [g.x0 + (A[0] - r) * g.k, g.y0 + (B[1] - r) * g.k, g.x0 + (B[0] + r) * g.k, g.y0 + (A[1] + r) * g.k];
    },
    report(p) {
      const g = geo(p), s = clamp(p.s || 0, 0, 1);
      const dx = B[0] - A[0], dy = B[1] - A[1], L = Math.hypot(dx, dy);
      const f = (150 + (L - 300) * s) / L;
      return {
        state: s < 0.5 ? "first" : "second",
        anchors: { truck: [g.x0 + (A[0] + dx * f) * g.k, g.y0 + (A[1] + dy * f) * g.k] }
      };
    }
  };
})();