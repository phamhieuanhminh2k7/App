function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p1') return;
  const p = Math.min(1, Math.max(0, (t - 3.4) / 3));
  g.group("pic1", () => {
    // Track and sun showing the days moving along
    g.line(760, 700, 1000, 700, {stroke: S.col.INK, width: 4, alpha: 0.3});
    g.circle(760 + 240 * p, 700, 26, {fill: S.col.TERRA});
    // 30 day marks, each one turns green when its day has passed
    for (let d = 0; d < 30; d++) {
      const c = d % 6, r = Math.floor(d / 6);
      const x = 760 + c * 50, y = 800 + r * 100;
      const done = (d + 1) / 30 <= p;
      g.circle(x, y, 22, done ? {fill: S.col.LEAF} : {fill: S.col.INK, alpha: 0.15});
    }
  });
}
