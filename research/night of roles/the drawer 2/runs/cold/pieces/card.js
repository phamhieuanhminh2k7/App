KINDS["card"] = (function(){
  const names = ["blank", "named", "facts", "stamped"];
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const ease = u => u * u * (3 - 2 * u);
  const geo = p => {
    const s = cl(p.s, 0, 3), k = Math.min(p.w / 960, p.h / 1100), d = ease(cl(s / 0.6));
    return { s, k, dy: -60 * (1 - d), rot: -0.05 * (1 - d) };
  };
  const layout = (c, text, maxW, maxH, start, min) => {
    const words = String(text || "").split(/\s+/).filter(Boolean);
    let size = Math.max(start, min), lines;
    for (;;) {
      c.font = "bold " + size + "px Arial"; lines = [];
      words.forEach(w => {
        const n = lines.length;
        if (n && c.measureText(lines[n - 1].join(" ") + " " + w).width <= maxW) lines[n - 1].push(w); else lines.push([w]);
      });
      if ((lines.every(l => c.measureText(l.join(" ")).width <= maxW) && lines.length * size * 1.15 <= maxH) || size <= min) break;
      size = Math.max(min, size - 2);
    }
    return { size, lines, count: words.length };
  };
  const write = (c, l, cy, u) => {
    c.font = "bold " + l.size + "px Arial"; c.textAlign = "left"; c.textBaseline = "middle";
    let n = 0;
    l.lines.forEach((line, i) => {
      let x = -c.measureText(line.join(" ")).width / 2;
      const y = cy + (i - (l.lines.length - 1) / 2) * l.size * 1.15;
      line.forEach(w => {
        const a = cl(u * l.count - n); n++;
        c.save(); c.globalAlpha *= a; c.fillText(w, x, y + (1 - a) * 14); c.restore();
        x += c.measureText(w + " ").width;
      });
    });
  };
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, min = 40 / g.k;
      c.save(); c.translate(p.x, p.y); c.scale(g.k, g.k);
      c.save(); c.translate(0, g.dy); c.rotate(g.rot);
      c.fillStyle = "rgba(0,0,0,0.25)"; c.beginPath(); c.roundRect(-388, -438, 800, 900, 32); c.fill();
      c.fillStyle = col.paper; c.beginPath(); c.roundRect(-400, -450, 800, 900, 32); c.fill();
      c.strokeStyle = col.accent; c.lineWidth = 8; c.beginPath(); c.roundRect(-372, -422, 744, 844, 20); c.stroke();
      c.font = "bold " + min + "px Arial";
      const word = Math.max(0, ...String(p.stamp || "").split(/\s+/).map(w => c.measureText(w).width));
      const R = cl(word / 2 + 28, 130, 190), sx = Math.min(245, 370 - R), sy = 420 - R;
      const bottom = sy - R - 15;
      c.fillStyle = col.ink;
      write(c, layout(c, p.title, 680, 300, 120, min), -240, cl((g.s - 0.15) / 0.85));
      const f = cl(g.s - 1);
      c.save(); c.globalAlpha *= f; c.fillStyle = col.accent; c.fillRect(-150, -72, 300, 8); c.restore();
      c.fillStyle = col.ink;
      const h = (bottom + 55) / 2;
      write(c, layout(c, p.serves, 680, h, 64, min), -55 + h / 2, cl(f * 2));
      write(c, layout(c, p.time, 680, h, 64, min), -55 + h * 1.5, cl(f * 2 - 1));
      const u = cl(g.s - 2);
      if (u > 0) {
        const hit = cl(u / 0.65), z = 1 + 0.4 * (1 - hit * hit * hit);
        c.save(); c.globalAlpha *= cl(u * 3); c.translate(sx, sy); c.scale(z, z); c.rotate(-0.2);
        c.fillStyle = col.paper; c.beginPath(); c.arc(0, 0, R, 0, 7); c.fill();
        c.strokeStyle = col.accent; c.lineWidth = 12; c.beginPath(); c.arc(0, 0, R - 8, 0, 7); c.stroke();
        c.lineWidth = 4; c.beginPath(); c.arc(0, 0, R - 24, 0, 7); c.stroke();
        c.fillStyle = col.ink;
        write(c, layout(c, p.stamp, R * 2 - 56, R * 1.2, 76, min), 0, 1);
        c.restore();
      }
      c.restore(); c.restore();
    },
    box(p) {
      const g = geo(p), co = Math.cos(g.rot), si = Math.sin(g.rot);
      const pts = [[-400, -450], [400, -450], [412, 462], [-388, 462], [412, -438], [-400, 450]].map(q => [q[0] * co - q[1] * si, q[0] * si + q[1] * co + g.dy]);
      const xs = pts.map(q => q[0]), ys = pts.map(q => q[1]);
      return [p.x + Math.min(...xs) * g.k, p.y + Math.min(...ys) * g.k, p.x + Math.max(...xs) * g.k, p.y + Math.max(...ys) * g.k];
    },
    report(p) { const g = geo(p); return { state: names[Math.round(g.s)], anchors: { title: [p.x, p.y + (g.dy - 240) * g.k], stamp: [p.x + 240 * g.k, p.y + 290 * g.k] } }; }
  };
})();
