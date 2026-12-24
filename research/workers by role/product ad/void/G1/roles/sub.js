function draw(t, g) {
  const m = S.moment(t);
  const txt = S.words.sub[m.name];
  if (!txt) return;
  const b = S.box[m.name].sub;
  g.group("sub", () => {
    g.text(txt, b.x + b.w / 2, b.y + b.h / 2, S.words.subSize, { fill: S.col.INK, bold: true });
  });
}
