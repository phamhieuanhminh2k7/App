KINDS["new_data12_plain43"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const geo = p => {
    const u = Math.min(p.w / 800, p.h / 940);
    const s = clamp(p.s || 0, 0, 1);
    const e = s * s * (3 - 2 * s);
    const bob = Math.sin((p.t || 0) * 2) * 4 * e;
    const top = Math.min(-702.5 - 10 * e, -678 - 170 * e + bob);
    return { u, e, bob, top, cx: p.x, base: p.y + 390 * u };
  };

  function coin(c, col, x, y, r, tilt) {
    c.save();
    c.translate(x, y);
    c.rotate(tilt);
    c.fillStyle = col.accent;
    c.beginPath(); c.arc(0, 0, r, 0, Math.PI * 2); c.fill();
    c.strokeStyle = col.ink;
    c.lineWidth = r * 0.11;
    c.beginPath(); c.arc(0, 0, r * 0.7, 0, Math.PI * 2); c.stroke();
    c.fillStyle = col.ink;
    c.beginPath(); c.roundRect(-r * 0.09, -r * 0.38, r * 0.18, r * 0.76, r * 0.08); c.fill();
    c.restore();
  }

  return {
    draw(c, p) {
      const g = geo(p), col = p.col, u = g.u, e = g.e;
      c.save();
      c.translate(g.cx, g.base);
      c.scale(u, u);

      c.fillStyle = "rgba(0,0,0,0.25)";
      c.beginPath(); c.ellipse(0, 0, 330, 30, 0, 0, Math.PI * 2); c.fill();

      const neckY = -530;
      const open = 75 + 90 * e;

      // back of the mouth
      c.fillStyle = col.paper;
      c.beginPath();
      c.moveTo(-70, neckY);
      c.quadraticCurveTo(-open - 30, neckY - 60, -open - 20, neckY - 150);
      c.quadraticCurveTo(0, neckY - 195 - 20 * e, open + 20, neckY - 150);
      c.quadraticCurveTo(open + 30, neckY - 60, 70, neckY);
      c.closePath(); c.fill();

      // dark inside of the opening
      c.fillStyle = col.ink;
      c.beginPath(); c.ellipse(0, neckY - 145, open, 10 + 34 * e, 0, 0, Math.PI * 2); c.fill();

      // coins rising out of the mouth
      const rise = [[-92, 105, -0.3], [5, 170, 0.08], [98, 90, 0.32]];
      for (let i = 0; i < rise.length; i++) {
        const q = rise[i];
        coin(c, col, q[0] * (0.35 + 0.65 * e), neckY - 90 - q[1] * e + g.bob, 58, q[2] * e);
      }

      // front lip
      c.fillStyle = col.paper;
      c.beginPath();
      c.moveTo(-70, neckY);
      c.quadraticCurveTo(-open - 30, neckY - 60, -open - 20, neckY - 150);
      c.quadraticCurveTo(0, neckY - 90 + 10 * e, open + 20, neckY - 150);
      c.quadraticCurveTo(open + 30, neckY - 60, 70, neckY);
      c.closePath(); c.fill();

      // body
      c.beginPath();
      c.moveTo(-72, neckY - 5);
      c.bezierCurveTo(-130, -440, -320, -330, -320, -170);
      c.bezierCurveTo(-320, -40, -220, 0, 0, 0);
      c.bezierCurveTo(220, 0, 320, -40, 320, -170);
      c.bezierCurveTo(320, -330, 130, -440, 72, neckY - 5);
      c.closePath(); c.fill();

      c.fillStyle = "rgba(0,0,0,0.1)";
      c.beginPath();
      c.moveTo(130, -390);
      c.bezierCurveTo(250, -300, 320, -240, 320, -170);
      c.bezierCurveTo(320, -40, 220, 0, 20, 0);
      c.bezierCurveTo(230, -60, 270, -220, 130, -390);
      c.closePath(); c.fill();

      // tie band
      c.fillStyle = col.second;
      c.beginPath(); c.roundRect(-96, neckY - 22, 192, 46, 23); c.fill();
      c.strokeStyle = col.second;
      c.lineWidth = 18; c.lineCap = "round";
      c.beginPath();
      c.moveTo(60, neckY);
      c.quadraticCurveTo(140 + 20 * e, neckY + 20, 145 + 35 * e, neckY + 110);
      c.moveTo(60, neckY);
      c.quadraticCurveTo(95, neckY + 50, 90 + 15 * e, neckY + 130);
      c.stroke();

      coin(c, col, 0, -220, 120, 0);
      c.restore();
    },
    box(p) {
      const g = geo(p), u = g.u;
      return [g.cx - 330 * u, g.base + g.top * u, g.cx + 330 * u, g.base + 30 * u];
    },
    report(p) {
      const g = geo(p);
      return {
        state: (p.s || 0) < 0.5 ? "first" : "second",
        anchors: { top: [g.cx, g.base + g.top * g.u], coin: [g.cx, g.base - 220 * g.u] }
      };
    }
  };
})();