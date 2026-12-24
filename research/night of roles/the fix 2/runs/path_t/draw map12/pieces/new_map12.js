KINDS["new_map12"] = (function(){
  const names = ["first", "second"];
  const ANG = Math.atan2(-480, 880), CY = 80, HALF = 440, BORE = 140, R = 36;
  const HILL = [[-475,470],[-475,80],[-300,-90],[-150,-60],[90,-420],[230,-300],[330,-440],[475,-290],[475,470]];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const scale = p => Math.min(p.w / 960, p.h / 1100);
  const along = p => { const s = clamp(p.s, 0, 1); return -255 + 450 * (s * s * (3 - 2 * s)); };
  function poly(c, pts, fill) {
    c.fillStyle = fill; c.beginPath();
    pts.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1]));
    c.closePath(); c.fill();
  }
  function shape(c, x, y, w, h, r, fill, line) {
    c.beginPath(); c.roundRect(x, y, w, h, r);
    c.fillStyle = fill; c.fill();
    if (line) { c.strokeStyle = line; c.lineWidth = 8; c.stroke(); }
  }
  function wheel(c, x, turn, col) {
    c.fillStyle = col.ink; c.beginPath(); c.arc(x, -R, R, 0, Math.PI * 2); c.fill();
    c.strokeStyle = col.paper; c.lineWidth = 7; c.stroke();
    c.lineWidth = 6; c.beginPath();
    for (let i = 0; i < 3; i++) {
      const a = turn + i * Math.PI / 3, dx = Math.cos(a) * (R - 10), dy = Math.sin(a) * (R - 10);
      c.moveTo(x - dx, -R - dy); c.lineTo(x + dx, -R + dy);
    }
    c.stroke();
  }
  function truck(c, p, u) {
    const col = p.col, turn = (u + 255) / R, t = p.t || 0;
    shape(c, -168, -70, 326, 30, 10, col.paper);
    shape(c, -168, -192, 214, 128, 52, col.paper);
    c.save();
    c.beginPath(); c.roundRect(-154, -178, 186, 100, 40); c.clip();
    c.fillStyle = col.ink; c.fillRect(-154, -178, 186, 100);
    c.fillStyle = col.accent; c.beginPath(); c.moveTo(-154, -70);
    for (let x = -154; x <= 34; x += 8) c.lineTo(x, -142 + 11 * Math.sin(x / 26 + turn * 0.7 + t * 3) - (x + 60) * 0.08);
    c.lineTo(34, -70); c.closePath(); c.fill();
    c.restore();
    shape(c, -88, -208, 54, 22, 8, col.paper);
    c.fillStyle = col.accent; c.strokeStyle = col.paper; c.lineWidth = 8;
    c.beginPath(); c.moveTo(56, -50); c.lineTo(56, -166); c.lineTo(114, -166); c.lineTo(164, -108); c.lineTo(164, -50); c.closePath(); c.fill(); c.stroke();
    poly(c, [[76,-148],[108,-148],[138,-110],[76,-110]], col.paper);
    shape(c, 150, -84, 20, 22, 6, col.paper, col.ink);
    wheel(c, -112, turn, col); wheel(c, -30, turn, col); wheel(c, 104, turn, col);
  }
  return {
    draw(c, p) {
      const col = p.col, k = scale(p), u = along(p);
      c.save();
      c.translate(p.x, p.y); c.scale(k, k);
      poly(c, HILL, col.third);
      poly(c, [[90,-420],[154,-364],[118,-340],[86,-364],[48,-359]], col.paper);
      poly(c, [[330,-440],[390,-380],[352,-366],[322,-388],[288,-374]], col.paper);
      c.translate(0, CY); c.rotate(ANG);
      shape(c, -HALF, -BORE, HALF * 2, BORE * 2, 60, col.ink);
      c.save();
      c.beginPath(); c.roundRect(-HALF, -BORE, HALF * 2, BORE * 2, 60); c.clip();
      c.save(); c.globalAlpha *= 0.22;
      poly(c, [[u + 165, 66], [u + 390, 0], [u + 390, BORE]], col.paper);
      c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 6; c.beginPath(); c.moveTo(-HALF, BORE - 8); c.lineTo(HALF, BORE - 8); c.stroke();
      c.translate(u, BORE - 10);
      truck(c, p, u);
      c.restore();
      c.strokeStyle = col.paper; c.lineWidth = 14; c.beginPath(); c.roundRect(-HALF, -BORE, HALF * 2, BORE * 2, 60); c.stroke();
      c.restore();
    },
    box(p) { const k = scale(p); return [p.x - 475 * k, p.y - 440 * k, p.x + 475 * k, p.y + 470 * k]; },
    report(p) {
      const k = scale(p), u = along(p), v = 40;
      return {
        state: names[Math.round(clamp(p.s, 0, 1))],
        anchors: { truck: [p.x + (u * Math.cos(ANG) - v * Math.sin(ANG)) * k, p.y + (CY + u * Math.sin(ANG) + v * Math.cos(ANG)) * k] }
      };
    }
  };
})();