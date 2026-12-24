function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p2') return;

  const L = Math.max(0, Math.min(1, S.level(t)));
  const innerTop = 70, innerH = 500, innerX = 120, innerW = 180;
  const innerBottom = innerTop + innerH;
  const yW = innerBottom - innerH * L;

  // the marker travels up from the base to the water line, then rests on it
  const e = S.ease(t, m.from + 0.4, m.from + 2.4);
  const yStart = 560;
  const yy = yStart + (yW - yStart) * e;

  g.group("pic2", () => {
    g.at(620, 700, 1, () => {
      // gauge outline (INK edge)
      g.rect(100, 50, 220, 540, {fill: S.col.INK, r: 36});
      // gauge window (CREAM)
      g.rect(innerX, innerTop, innerW, innerH, {fill: S.col.CREAM, r: 16});
      // water from the bottom, height = innerH * level
      g.rect(innerX, yW, innerW, innerH * L, {fill: S.col.WATER});
      // base
      g.rect(90, 600, 240, 40, {fill: S.col.TERRA, r: 12});
      // moving marker reading the water line
      g.poly([[332, yy], [356, yy - 14], [356, yy + 14]], {fill: S.col.INK});
      g.line(356, yy, 400, yy, {stroke: S.col.INK, width: 8});
    });
  });
}
