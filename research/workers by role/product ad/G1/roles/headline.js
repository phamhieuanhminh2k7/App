function draw(t, g) {
  const m = S.moment(t);
  const word = S.words.headline[m.name];
  if (!word) return; // price: the headline draws nothing
  // end headline is static (no move); hook, p1, p2, p3 use the moment's entrance move
  const e = m.name === 'end' ? { dx: 0, dy: 0, k: 1 } : S.enter(t);
  const size = S.words.headSize * e.k;
  g.group("headline", () => {
    g.text(word, 540 + e.dx, 230 + e.dy, size, { fill: S.col.INK, bold: true });
  });
}
