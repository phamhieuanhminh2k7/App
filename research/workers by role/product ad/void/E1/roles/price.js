function draw(t, g) {
  // A hair of tolerance so the price is drawn from the very first instant of its moment.
  const tt = (t >= 14.5 - 1e-6 && t < 17) ? Math.max(t, 14.5) : t;
  const m = S.at(tt);
  if (m.name === 'price') {
    const e = S.enter(tt);
    const b = S.box.price.price;
    const cx = b.x + b.w / 2 + e.dx;
    const cy = b.y + b.h / 2 + e.dy;
    const size = S.size.price * e.s;
    g.group("price", () => {
      g.text(S.words.price, cx, cy, size, {fill: S.col.INK, bold: true});
    });
  } else if (m.name === 'end') {
    const b = S.box.end.price;
    g.group("price", () => {
      g.text(S.words.price, b.x + b.w / 2, b.y + b.h / 2, S.size.priceEnd, {fill: S.col.INK, bold: true});
    });
  }
}
