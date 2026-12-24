function draw(t, g) {
  const m = S.at(t);
  if (m.name === 'price') {
    const e = S.enter(t);
    const b = S.box.price.price;
    const cx = b.x + b.w / 2 + e.dx;
    const cy = b.y + b.h / 2 + e.dy;
    g.group("price", () => {
      g.text(S.words.price, cx, cy, S.size.price * e.s, {fill: S.col.INK, bold: true});
    });
  } else if (m.name === 'end') {
    const b = S.box.end.price;
    g.group("price", () => {
      g.text(S.words.price, b.x + b.w / 2, b.y + b.h / 2, S.size.priceEnd, {fill: S.col.INK, bold: true});
    });
  }
}
