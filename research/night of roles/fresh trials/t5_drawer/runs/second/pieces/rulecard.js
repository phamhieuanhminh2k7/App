KINDS["rulecard"] = (function(){
  const names = ["blank", "one", "two", "three"];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const font = s => "bold " + s + "px Arial";
  function fit(c, text, maxW, maxH, size) {
    for (let s = size; ; s -= 2) {
      s = Math.max(s, 40);
      c.font = font(s);
      const lines = [];
      let ok = true;
      for (const word of String(text).split(/\s+/).filter(Boolean)) {
        const t = lines.length ? lines[lines.length - 1] + " " + word : word;
        if (lines.length && c.measureText(t).width <= maxW) lines[lines.length - 1] = t;
        else lines.push(word);
        if (c.measureText(word).width > maxW) ok = false;
      }
      if (s === 40 || (ok && lines.length * s * 1.15 <= maxH)) return { s, lines };
    }
  }
  function write(c, text, x, y, maxW, maxH, size) {
    const f = fit(c, text, maxW, maxH, size);
    c.font = font(f.s);
    f.lines.forEach((l, i) => c.fillText(l, x, y + (i - (f.lines.length - 1) / 2) * f.s * 1.15));
  }
  function geo(p) {
    const W = p.w * 0.96, H = p.h * 0.96, left = p.x - W / 2, top = p.y - H / 2;
    const head = H * 0.2, row = (H - head - 30) / 3;
    return { W, H, left, top, head, row, mid: i => top + head + row * (i + 0.5) };
  }
  function hand(c, col, kind) {
    const limbs = [
      [[10, 55, 10, 92, 52], [5, 35, 12, -80, 24], [30, 38, 52, -66, 24], [42, 50, 78, -34, 22], [-5, 50, 22, 45, 48]],
      [[0, 55, 0, 92, 60], [-28, 10, -28, -75, 34], [-18, 20, 40, 20, 34], [-18, 48, 34, 48, 34]],
      [[5, 55, 5, 92, 52], [-10, 25, -44, -78, 28], [15, 25, 40, -78, 28], [-4, 40, 14, 40, 62]]
    ][kind];
    c.lineCap = "round";
    for (const edge of [true, false]) {
      c.strokeStyle = edge ? col.ink : col.second;
      for (const [x1, y1, x2, y2, w] of limbs) {
        c.lineWidth = edge ? w + 12 : w;
        c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke();
      }
      if (kind === 0) {
        c.lineWidth = edge ? 34 : 22;
        c.beginPath(); c.arc(-30, 12, 30, 0, Math.PI * 2); c.stroke();
      }
    }
    c.strokeStyle = col.ink;
    c.lineWidth = 6;
    c.beginPath();
    if (kind === 1) { c.moveTo(-10, 34); c.lineTo(48, 34); }
    if (kind === 2) { c.moveTo(-30, 30); c.quadraticCurveTo(0, 22, 18, 45); }
    c.stroke();
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, s = clamp(p.s, 0, 3);
      c.save();
      c.fillStyle = col.paper;
      c.beginPath(); c.roundRect(g.left, g.top, g.W, g.H, 44); c.fill();
      c.clip();
      c.textAlign = "center";
      c.textBaseline = "middle";
      c.fillStyle = col.ink;
      write(c, p.title, p.x, g.top + g.head / 2, g.W - 80, g.head - 30, 92);
      c.fillRect(g.left + 40, g.top + g.head - 5, g.W - 80, 6);
      for (let i = 0; i < 3; i++) {
        const q = clamp(s - i, 0, 1);
        if (q <= 0) continue;
        const e = q * q * (3 - 2 * q), y = g.mid(i);
        c.save();
        c.globalAlpha *= e;
        c.translate((1 - e) * g.W * 0.1, 0);
        const lit = i === 1 ? clamp(s - 2, 0, 1) : 0;
        if (lit > 0) {
          c.save();
          c.globalAlpha *= lit;
          c.fillStyle = col.accent;
          c.beginPath(); c.roundRect(g.left + 24, y - g.row / 2 + 10, g.W - 48, g.row - 20, 30); c.fill();
          c.restore();
        }
        const k = Math.min(g.row / 220, g.W * 0.3 / 220);
        c.save();
        c.translate(g.left + g.W * 0.18, y);
        c.scale(k, k);
        hand(c, col, i);
        c.restore();
        c.fillStyle = col.ink;
        c.textAlign = "left";
        c.textBaseline = "middle";
        write(c, (p.words || [])[i] || "", g.left + g.W * 0.34, y, g.W * 0.54, g.row - 40, 88);
        c.restore();
      }
      c.restore();
    },
    box(p) { const g = geo(p); return [g.left, g.top, g.left + g.W, g.top + g.H]; },
    report(p) {
      const g = geo(p);
      return { state: names[Math.round(clamp(p.s, 0, 3))], anchors: { first: [p.x, g.mid(0)], second: [p.x, g.mid(1)], third: [p.x, g.mid(2)] } };
    }
  };
})();
