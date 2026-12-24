function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p3') return;
  const C = S.col;
  const box = S.box.p3.pic3;
  // entrance: slide_right, same move as the p3 headline
  const en = S.enter(t);
  // 0..1 progress of the plug being pulled out of the socket
  const p = S.ease(t, m.from + 0.4, m.from + 2.0);
  // 0..1 progress of the crossing-out mark
  const c = S.ease(t, m.from + 2.0, m.from + 2.4);
  const px = 130 + 170 * p;   // plug body x (local units, box is 0..420 wide)
  const py = 360 + 120 * p;   // plug body y (box is 0..750 high)
  const ex = px + 90, ey = py + 30;   // cord start, kept inside the box

  g.group("pic3", () => {
    g.at(box.x + en.dx, box.y, 1, () => {
      // wall socket plate
      g.rect(60, 200, 300, 300, { fill: C.INK, r: 30 });
      g.rect(120, 260, 26, 90, { fill: C.CREAM, r: 6 });
      g.rect(274, 260, 26, 90, { fill: C.CREAM, r: 6 });
      g.circle(210, 430, 22, { fill: C.CREAM });

      // cord from the plug down to the floor (stays inside x 0..420)
      g.line(ex, ey, ex - 30, ey + 30, { stroke: C.INK, width: 10 });
      g.line(ex - 30, ey + 30, ex - 30, ey + 160, { stroke: C.INK, width: 10 });
      g.line(ex - 30, ey + 160, ex - 70, ey + 200, { stroke: C.INK, width: 10 });

      // plug prongs and body
      g.rect(px - 40, py + 12, 44, 10, { fill: C.INK, r: 3 });
      g.rect(px - 40, py + 38, 44, 10, { fill: C.INK, r: 3 });
      g.rect(px, py, 90, 60, { fill: C.WATER, r: 12 });

      // crossed out mark
      if (c > 0) {
        g.line(90, 260, 330, 500, { stroke: C.TERRA, width: 28, alpha: c });
        g.line(330, 260, 90, 500, { stroke: C.TERRA, width: 28, alpha: c });
      }
    });
  });
}
