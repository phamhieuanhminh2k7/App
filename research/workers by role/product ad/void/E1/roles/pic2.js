function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p2') return;
  const C = S.col;
  const box = S.box.p2.pic2;
  const yLevel = S.waterY(box, t);
  const e = S.ease(t, 7.0, 8.6);
  const x0 = box.x + 40;
  const top = box.y + 60;
  const bot = box.y + box.h - 60;
  g.group("pic2", () => {
    // scale ruler, fully visible from the first instant of p2
    g.rect(x0, top, 14, bot - top, {fill: C.INK, r: 7});
    for (let i = 0; i <= 10; i++) {
      const y = top + i * (bot - top) / 10;
      const len = i % 5 === 0 ? 60 : 32;
      g.rect(x0 + 14, y - 3, len, 6, {fill: C.INK});
    }
    // reading sweep: a water-coloured bar scans down the ruler to the water surface
    const sweepH = (yLevel - top) * (0.35 + 0.65 * e);
    g.rect(x0 + 3, top, 8, Math.max(0, sweepH), {fill: C.WATER, alpha: 0.6});
    // reading pointer: marker on the ruler at the water surface, visible from the first instant
    g.circle(x0 + 7, yLevel, 16, {fill: C.WATER});
    // level line reaching across to the right, fully visible from the first instant
    g.rect(x0 + 130, yLevel - 5, 220, 10, {fill: C.WATER, r: 5});
  });
}
