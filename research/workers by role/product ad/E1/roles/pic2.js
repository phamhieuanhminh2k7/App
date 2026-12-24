function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p2') return;
  const C = S.col;
  const box = S.box.p2.pic2;
  const yLevel = S.waterY(box, t);
  const e = S.ease(t, 7.2, 8.6);
  const x0 = box.x + 130;
  const top = box.y + 60;
  const bot = box.y + box.h - 60;
  g.group("pic2", () => {
    // scale ruler
    g.rect(x0, top, 14, bot - top, {fill: C.INK, r: 7, alpha: e});
    for (let i = 0; i <= 10; i++) {
      const y = top + i * (bot - top) / 10;
      const len = i % 5 === 0 ? 60 : 32;
      g.rect(x0 + 14, y - 3, len, 6, {fill: C.INK, alpha: e});
    }
    // reading pointer: marker on the ruler at the water surface
    g.circle(x0 + 7, yLevel, 16, {fill: C.WATER, alpha: e});
    // level line reaching across to the right, growing in (kept inside the box)
    g.rect(x0 + 110, yLevel - 5, 140 * e, 10, {fill: C.WATER, r: 5, alpha: e});
  });
}
