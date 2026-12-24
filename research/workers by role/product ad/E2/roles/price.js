function draw(t, g) {
  const m = S.moment(t);
  if (m.name === 'price') {
    // The price itself pops: grows from 50 to 300 over the first 0.4 s, then holds.
    const e = S.ease(t, m.from, m.from + 0.4);
    const size = 50 + (300 - 50) * e;
    g.group("price", () => {
      g.text(S.price, 540, 1250, size, {fill: S.col.TERRA, bold: true});
    });
  } else if (m.name === 'end') {
    // Still, size 220, centred in its box (x 90..990, y 1080..1380).
    g.group("price", () => {
      g.text(S.price, 540, 1230, 220, {fill: S.col.TERRA, bold: true});
    });
  }
}
