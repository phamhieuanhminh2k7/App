function draw(t, g) {
  if (t < 16.5) return;
  const a = S.ease(t, 16.5, 16.9);
  const c = S.col;
  const b = S.box.end.button;
  g.group("button", () => {
    g.rect(b.x, b.y, b.w, b.h, {fill: c.TERRA, r: 24, alpha: a});
    g.text("Buy now", b.x + b.w / 2, b.y + b.h / 2, S.size.button, {fill: c.CREAM, alpha: a, bold: true});
  });
}
