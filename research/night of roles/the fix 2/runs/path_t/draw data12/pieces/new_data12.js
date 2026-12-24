KINDS["new_data12"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => v * v * (3 - 2 * v);
  const R = 17;
  const geo = p => {
    const k = Math.min(p.w / 960, p.h / 1100);
    const s = clamp(p.s || 0, 0, 1);
    const o = ease(clamp(s / 0.45, 0, 1));
    const coins = [];
    for (let i = 0; i < 100; i++) {
      const col = i % 20, row = Math.floor(i / 20);
      const e = ease(clamp((s - 0.12 - (i / 99) * 0.33) / 0.55, 0, 1));
      const tx = (col - 9.5) * 44, ty = -516 + row * 40 + Math.abs(col - 9.5) * 2;
      const a = (1 - e) * (1 - e), b = 2 * (1 - e) * e, d = e * e;
      coins.push({
        x: d * tx,
        y: a * -120 + b * -470 + d * ty + Math.sin((p.t || 0) * 2 + i * 0.7) * 2 * e,
        e: e
      });
    }
    return { k, s, o, coins, nw: 48 + 58 * o, tw: 82 + 62 * o, top: -292 };
  };
  const dot = (c, x, y, r) => { c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, o = g.o, nw = g.nw, tw = g.tw, top = g.top;
      c.save();
      c.translate(p.x, p.y);
      c.scale(g.k, g.k);

      // one hundred people
      c.fillStyle = col.accent;
      for (let i = 0; i < 100; i++) {
        const x = (i % 20 - 9.5) * 46;
        const y = 104 + Math.floor(i / 20) * 90 + Math.sin((p.t || 0) * 1.6 + i * 1.3) * 1.5;
        dot(c, x, y - 21, 12);
        c.beginPath();
        c.roundRect(x - 15, y - 6, 30, 41, [15, 15, 5, 5]);
        c.fill();
      }

      // inside of the open mouth
      c.fillStyle = col.ink;
      c.strokeStyle = col.accent;
      c.lineWidth = 8;
      if (o > 0.01) {
        c.beginPath();
        c.ellipse(0, top, tw, 30 * o, 0, 0, Math.PI * 2);
        c.fill();
        c.stroke();
      }

      // one hundred coins, rising out of the bag
      for (const q of g.coins) {
        if (q.e <= 0) continue;
        c.fillStyle = col.accent;
        dot(c, q.x, q.y, R);
        c.strokeStyle = col.ink;
        c.lineWidth = 3;
        c.beginPath();
        c.arc(q.x, q.y, R * 0.58, 0, Math.PI * 2);
        c.stroke();
      }

      // front of the bag
      c.fillStyle = col.accent;
      c.beginPath();
      c.moveTo(-nw, -218);
      c.bezierCurveTo(-nw - 60, -180, -205, -135, -205, -65);
      c.bezierCurveTo(-205, 10, -140, 34, 0, 34);
      c.bezierCurveTo(140, 34, 205, 10, 205, -65);
      c.bezierCurveTo(205, -135, nw + 60, -180, nw, -218);
      c.lineTo(tw, top);
      c.quadraticCurveTo(0, top - 30 + 90 * o, -tw, top);
      c.closePath();
      c.fill();

      // folds
      c.strokeStyle = col.ink;
      c.lineCap = "round";
      c.lineWidth = 6;
      c.beginPath();
      c.moveTo(-nw * 0.5, -200);
      c.quadraticCurveTo(-60, -180, -75, -150);
      c.moveTo(nw * 0.5, -200);
      c.quadraticCurveTo(60, -180, 75, -150);
      c.stroke();

      // coin mark on the bag
      c.fillStyle = col.paper;
      dot(c, 0, -74, 62);
      c.strokeStyle = col.ink;
      c.lineWidth = 8;
      c.beginPath();
      c.arc(0, -74, 40, 0, Math.PI * 2);
      c.stroke();

      // tie that loosens
      const ry = -218 + 30 * o, rw = nw + 5 + 30 * o;
      c.strokeStyle = col.paper;
      c.lineWidth = 16;
      c.beginPath();
      c.moveTo(-rw, ry);
      c.quadraticCurveTo(0, ry + 14 + 22 * o, rw, ry);
      c.moveTo(rw, ry);
      c.quadraticCurveTo(rw + 34, ry + 4, rw + 20 + 24 * o, ry + 40 + 40 * o);
      c.moveTo(rw, ry);
      c.quadraticCurveTo(rw + 50, ry - 12 + 20 * o, rw + 56, ry + 22 + 40 * o);
      c.stroke();
      c.restore();
    },
    box(p) {
      const g = geo(p);
      let y0 = g.top - 15 + 45 * g.o;
      if (g.o > 0.01) y0 = Math.min(y0, g.top - 30 * g.o - 4);
      for (const q of g.coins) if (q.e > 0) y0 = Math.min(y0, q.y - R);
      return [p.x - 452 * g.k, p.y + y0 * g.k, p.x + 452 * g.k, p.y + 499 * g.k];
    },
    report(p) {
      const g = geo(p);
      return {
        state: g.s < 0.5 ? "first" : "second",
        anchors: {
          bag: [p.x, p.y - 74 * g.k],
          coins: [p.x, p.y - 436 * g.k],
          people: [p.x, p.y + 280 * g.k]
        }
      };
    }
  };
})();