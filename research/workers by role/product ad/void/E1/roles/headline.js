function draw(t, g) {
  const m = S.at(t);
  const n = m.name;
  if (n !== 'hook' && n !== 'p1' && n !== 'p2' && n !== 'p3' && n !== 'end') return;

  const box = S.box[n].headline;
  const lines = S.words.headline[n];
  const size = (n === 'hook' || n === 'end') ? S.size.name : S.size.headline;

  // Entrance applies in hook, p1, p2, p3 only; in end the headline sits in place.
  const e = (n === 'end') ? { dx: 0, dy: 0, s: 1 } : S.enter(t);

  const cx = box.x + box.w / 2;   // 540
  const cy = box.y + box.h / 2;

  g.group('headline', () => {
    lines.forEach((line, i) => {
      const offset = (i - (lines.length - 1) / 2) * S.size.line;
      const x = cx + e.dx;
      const y = cy + e.dy + offset * e.s;
      g.text(line, x, y, size * e.s, { fill: S.col.INK, alpha: 1, bold: true });
    });
  });
}
