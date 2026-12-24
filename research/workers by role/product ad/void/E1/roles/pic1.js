function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p1') return;
  const p = Math.min(1, Math.max(0, (t - 3.4) / 3));
  g.group("pic1", () => {
    // Track and sun showing the days moving along
    g.line(660, 700, 980, 700, {stroke: S.col.INK, width: 6});
    g.circle(660 + 320 * p, 700, 26, {fill: S.col.TERRA});
    // 30 day marks, each one turns green when its day has passed
    for (let d = 0; d < 30; d++) {
      const c = d % 6, r = Math.floor(d / 6);
      const x = 660 + c * 64, y = 800 + r * 100;
      const done = (d + 1) / 30 <= p;
      g.circle(x, y, 26, {fill: done ? S.col.LEAF : S.col.INK});
    }
  });
}
