function draw(t, g) {
  const m = S.moment(t);
  const H = S.headline[m.name];
  if (!H) return;
  const k = S.ease(t, m.from, m.from + 0.4);
  let x = 540, y = 210, size = H.size;
  if (m.name === 'hook') {
    // start at 0.3 of full size (48 high) so the word is never below 44
    size = H.size * (0.3 + 0.7 * k);
  } else if (m.name === 'p1') {
    // starts left of centre and slides to 540; start offset kept at 45 so the 870-wide line stays inside the box
    x = 540 + 45 * (1 - k);
  } else if (m.name === 'p2') {
    // rests higher (y 130) so the headline stays above the product's top edge (221) at every instant; rise starts at y+60 = 190
    y = 130 + 60 * (1 - k);
  } else if (m.name === 'p3') {
    x = 540 - 60 * (1 - k);
  }
  g.group("headline", () => {
    g.text(H.text, x, y, size, { fill: S.col.INK, bold: true });
  });
}
