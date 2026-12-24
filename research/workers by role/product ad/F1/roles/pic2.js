function draw(t, g) {
  // pic2 is only on screen during p2 (6.5 to 10 s); draw nothing otherwise
  if (t < 6.5 || t >= 10) return;

  g.group("pic2", () => {
    // Water level rises, then falls, while the reader's pointer follows it.
    const f = 0.35 + 0.4 * S.ease(t, 6.8, 8.6) - 0.25 * S.ease(t, 8.8, 10);
    const lv = Math.max(0.1, Math.min(0.9, f));
    const top = 248, bot = 672, H = bot - top;
    const wy = bot - lv * H;

    // Window frame, inner glass, water, and base
    g.rect(250, 240, 100, 440, {fill: S.col.INK, r: 12});
    g.rect(258, 248, 84, 424, {fill: S.col.CREAM, r: 6});
    g.rect(258, wy, 84, bot - wy, {fill: S.col.WATER});
    g.rect(220, 680, 140, 18, {fill: S.col.INK, r: 6});

    // Scale ticks beside the window
    for (let k = 1; k <= 3; k++) {
      const y = bot - k * H / 4;
      g.line(362, y, 382, y, {stroke: S.col.INK, width: 4});
    }

    // Reading pointer at the current level
    g.poly([[392, wy], [366, wy - 14], [366, wy + 14]], {fill: S.col.TERRA});
  });
}
