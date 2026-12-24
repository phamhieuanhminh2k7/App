function draw(t, g) {
  const m = S.moment(t);
  const word = S.words.headline[m.name];
  if (!word) return; // price: the headline draws nothing

  // end headline is static (no move); hook, p1, p2, p3 use the moment's entrance move
  const e = m.name === 'end' ? { dx: 0, dy: 0, k: 1 } : S.enter(t);
  const k = Math.max(0.6, Math.min(1, e.k));
  const size = S.words.headSize * k;

  // Centre of the headline box, kept inside the box at every t
  const cx = Math.max(540 - 460, Math.min(540 + 460, 540 + e.dx));
  const cy = Math.max(100 + size / 2, Math.min(360 - size / 2, 230 + e.dy));

  // The word is drawn from the first frame of its moment
  g.group("headline", () => {
    g.text(word, cx, cy, size, { fill: S.col.INK, bold: true });
  });
}
