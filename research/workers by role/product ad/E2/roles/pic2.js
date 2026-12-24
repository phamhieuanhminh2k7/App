function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p2') return;
  const c = S.col;
  const top = 1074.5, bot = 1380.5;          // glass top and bottom on screen in p2
  const yOf = k => bot - (bot - top) * k;    // height 0..1 -> screen y
  const L = S.level(t);
  const yS = bot - 306 * L;                  // water surface, read by the pointer
  const e = S.ease(t, 7, 7.4);               // pointer slides in during the first 0.4 s
  const slide = 60 * (1 - e);
  const fadeTicks = S.ease(t, 7.3, 8);       // scale marks appear after the pointer
  const drop = S.ease(t, 7, 8);              // pointer travels down the scale to the water
  const bob = 12 * Math.sin(2 * Math.PI * (t - 7.4) / 1.6) * S.ease(t, 7.4, 7.8);
  const py = top + (yS - top) * drop + bob;  // keeps moving through the whole moment

  // All of pic2 sits right of x 920, clear of the product (right edge at most 815).
  const spineX = 980;
  const tipX = 920 + slide;
  const backX = tipX + 36;

  g.group("pic2", () => {
    // scale spine beside the window, ticks extend left from the spine
    g.line(spineX, top, spineX, bot, {stroke: c.INK, width: 6, alpha: fadeTicks});
    for (const k of [0, 0.25, 0.5, 0.75, 1]) {
      const y = yOf(k);
      g.line(spineX - 35, y, spineX, y, {stroke: c.INK, width: 6, alpha: fadeTicks});
    }
    // reading line from the pointer across to the right edge of the box
    g.line(backX, py, 1000, py, {stroke: c.WATER, width: 4, alpha: e});
    // pointer that reads the water surface
    g.poly([[tipX, py], [backX, py - 22], [backX, py + 22]],
           {fill: c.WATER, alpha: e});
  });
}
