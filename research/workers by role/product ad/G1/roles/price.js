function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'price' && m.name !== 'end') return;
  const b = S.box[m.name].price;
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;
  g.group("price", () => {
    if (m.name === 'price') {
      const e = S.enter(t);
      g.text(S.words.price, cx + e.dx, cy + e.dy, S.words.priceSize.price * e.k,
        { fill: S.col.TERRA, bold: true });
    } else {
      g.text(S.words.price, cx, cy, S.words.priceSize.end,
        { fill: S.col.TERRA, bold: true });
    }
  });
}
