function draw(t, g) {
  const inPrice = t >= 13.5 && t < 16.5;
  const inEnd = t >= 16.5 && t <= 20;

  if (inPrice) {
    const p = S.ease(t, 13.5, 13.9);
    const x = 650 + 130 * p;
    g.group("price", () => {
      g.text("$24", x, 700, S.size.price, {fill: S.col.INK, bold: true});
    });
  } else if (inEnd) {
    g.group("price", () => {
      g.text("$24", 540, 1060, S.size.price, {fill: S.col.INK, bold: true});
    });
  }
}
