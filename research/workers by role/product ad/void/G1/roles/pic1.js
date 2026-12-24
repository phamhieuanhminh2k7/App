function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p1') return;
  // Days fill one by one from 0.4 s to 3.4 s of p1, then all 30 stay on screen until p1 ends.
  // The grid is drawn on every frame of p1 at full opacity, so the picture is on screen the whole moment.
  const p = S.ease(t, m.from + 0.4, m.from + 3.4);
  const count = Math.round(30 * p);
  g.group("pic1", () => {
    for (let i = 0; i < 30; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const x = 640 + col * 80, y = 760 + row * 80;
      let fill, alpha;
      if (i < count - 1) { fill = S.col.LEAF; alpha = 1; }
      else if (i === count - 1) { fill = S.col.TERRA; alpha = 1; }
      else { fill = S.col.INK; alpha = 0.35; }
      g.rect(x, y, 70, 70, { fill, r: 8, alpha });
    }
  });
}
