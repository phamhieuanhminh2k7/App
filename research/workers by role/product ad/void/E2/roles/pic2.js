function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p2') return;
  const c = S.col;
  const top = 1074.5, bot = 1380.5;          // glass top and bottom on screen in p2
  const yOf = k => bot - (bot - top) * k;    // height 0..1 -> screen y
  const L = S.level(t);
  const yS = bot - 306 * L;                  // water surface, read by the pointer
  const u = t - m.from;
  const e = S.ease(t, 7, 7.4);               // pointer slides in during the first 0.4 s
  const slide = 60 * (1 - e);                // only moves; always fully visible
  const px = 716 + slide;
  const pulse = 0.5 + 0.5 * Math.sin(2 * Math.PI * u / 1.0);   // keeps moving for the whole of p2
  const bob = 4 * Math.sin(2 * Math.PI * u / 2.0);             // gentle vertical sway of the reading marker

  g.group("pic2", () => {
    // scale spine beside the window, visible from the first instant of p2
    g.line(740, top, 740, bot, {stroke: c.INK, width: 6, alpha: 1});
    for (const k of [0, 0.25, 0.5, 0.75, 1]) {
      const y = yOf(k);
      g.line(740, y, 775, y, {stroke: c.INK, width: 6, alpha: 1});
    }
    // reading line from the pointer across to the right edge of the box
    g.line(px, yS, 1000, yS, {stroke: c.WATER, width: 4, alpha: 1});
    // pulsing ring at the pointer tip, moving for the whole moment
    g.circle(px, yS, 14 + 6 * pulse, {fill: c.WATER, alpha: 0.25 + 0.2 * pulse});
    // pointer that reads the water surface, with a gentle sway
    g.poly([[px, yS + bob], [px + 40, yS - 22 + bob], [px + 40, yS + 22 + bob]],
           {fill: c.WATER, alpha: 1});
  });
}
