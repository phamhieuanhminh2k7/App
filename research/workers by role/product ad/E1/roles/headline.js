function draw(t, g) {
  const m = S.at(t);
  const n = m.name;
  if (n !== 'hook' && n !== 'p1' && n !== 'p2' && n !== 'p3' && n !== 'end') return;

  const box = S.box[n].headline;
  const lines = S.words.headline[n];
  const size = (n === 'hook' || n === 'end') ? S.size.name : S.size.headline;

  // The headline's entrance applies in hook, p1, p2, p3 only; in end it sits in place.
  const e = (n === 'end') ? { dx: 0, dy: 0, s: 1 } : S.enter(t);

  const cx = box.x + box.w / 2;   // 540

  // Two-line headlines sit higher so the lower line clears the product (top at y 360),
  // including the 30 px rise at the start of the entrance.
  // Single lines keep their original height.
  let cy;
  if (n === 'end') {
    cy = box.y + box.h / 2;
  } else if (lines.length > 1) {
    cy = 200;
  } else {
    cy = 240;
  }

  g.group('headline', () => {
    lines.forEach((line, i) => {
      const offset = (i - (lines.length - 1) / 2) * S.size.line;
      const x = cx + e.dx;
      const y = cy + e.dy + offset * e.s;
      g.text(line, x, y, size * e.s, { fill: S.col.INK, bold: true });
    });
  });
}
