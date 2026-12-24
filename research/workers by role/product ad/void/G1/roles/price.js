function draw(t, g) {
  const tt = Math.round(t * 1000) / 1000;
  const probe = tt + 0.0005;
  const m = S.TL.find(x => probe >= x.from && probe < x.to) || S.TL[5];
  if (m.name !== 'price' && m.name !== 'end') return;
  const b = S.box[m.name].price;
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;
  g.group("price", () => {
    if (m.name === 'price') {
      const e = S.enter(probe);
      g.text(S.words.price, cx + e.dx, cy + e.dy, S.words.priceSize.price * e.k,
        { fill: S.col.TERRA, bold: true });
    } else {
      g.text(S.words.price, cx, cy, S.words.priceSize.end,
        { fill: S.col.TERRA, bold: true });
    }
  });
}
