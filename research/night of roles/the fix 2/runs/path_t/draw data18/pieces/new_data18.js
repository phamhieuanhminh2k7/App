KINDS["new_data18"] = (function(){
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = v => v * v * (3 - 2 * v);
  const geo = p => {
    const ch = Math.min(p.h / 12.2, p.w / 7.6);
    const cw = Math.min(p.w / 10, ch * 1.15);
    const bw = Math.min(cw * 0.76, ch * 0.64);
    const k = ease(clamp(p.s || 0, 0, 1));
    const gap = ch * 1.05 * k;
    const top = p.y - (10 * ch + 2 * gap) / 2;
    const rowY = r => top + r * ch + (r >= 1 ? gap : 0) + (r >= 5 ? gap : 0) + ch / 2;
    const colX = i => p.x + (i - 4.5) * cw;
    return { ch, cw, bw, k, rowY, colX };
  };
  const rgb = hex => {
    let h = String(hex).replace("#", "");
    if (h.length === 3) h = h.split("").map(x => x + x).join("");
    return [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16));
  };
  const apart = (a, b) => {
    const x = rgb(a), y = rgb(b);
    return Math.hypot(x[0] - y[0], x[1] - y[1], x[2] - y[2]);
  };
  // colour for the poorest fifty: must show on the ground and differ from the other two groups
  const restColour = col => {
    const score = v => Math.min(apart(v, col.ground), apart(v, col.accent), apart(v, col.second));
    const list = [col.paper, col.third, col.ink];
    return list.find(v => score(v) > 80) || list.reduce((a, b) => score(b) > score(a) ? b : a);
  };
  function person(c, x, y, ch, bw, colour) {
    c.fillStyle = colour;
    c.beginPath();
    c.arc(x, y - ch * 0.23, ch * 0.19, 0, Math.PI * 2);
    c.fill();
    c.beginPath();
    c.roundRect(x - bw / 2, y - ch * 0.01, bw, ch * 0.43, [bw * 0.48, bw * 0.48, ch * 0.06, ch * 0.06]);
    c.fill();
  }
  return {
    draw(c, p) {
      const g = geo(p), col = p.col, rest = restColour(col);
      c.save();
      for (let r = 0; r < 10; r++) {
        const colour = r === 0 ? col.accent : r < 5 ? col.second : rest;
        for (let i = 0; i < 10; i++) person(c, g.colX(i), g.rowY(r), g.ch, g.bw, colour);
      }
      c.restore();
    },
    box(p) {
      const g = geo(p), half = Math.max(g.bw / 2, g.ch * 0.19);
      return [g.colX(0) - half, g.rowY(0) - g.ch * 0.42, g.colX(9) + half, g.rowY(9) + g.ch * 0.42];
    },
    report(p) {
      const g = geo(p);
      return {
        state: (p.s || 0) < 0.5 ? "first" : "second",
        anchors: {
          richest: [p.x, g.rowY(0)],
          middle: [p.x, (g.rowY(1) + g.rowY(4)) / 2],
          poorest: [p.x, (g.rowY(5) + g.rowY(9)) / 2]
        }
      };
    }
  };
})();