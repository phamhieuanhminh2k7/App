function draw(t, g) {
  const m = S.moment(t);
  const txt = S.words.sub[m.name];
  if (!txt) return;
  const b = S.box[m.name].sub;
  // Smaller size (still >= 44) so the line fits to the right of the product.
  const size = 56;
  const w = txt.length * 0.58 * size;
  let cx = b.x + b.w / 2;
  if (m.name !== 'hook') {
    // Right-aligned to the box edge, so the line stays clear of the product at its left side.
    cx = b.x + b.w - w / 2;
  }
  g.group("sub", () => {
    g.text(txt, cx, b.y + b.h / 2, size, { fill: S.col.INK, bold: true });
  });
}
