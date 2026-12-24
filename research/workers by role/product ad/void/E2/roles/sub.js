function draw(t, g) {
  const m = S.moment(t);
  const txt = S.sub[m.name];
  if (!txt || !S.box[m.name] || !S.box[m.name].sub) return;
  g.group("sub", () => {
    g.text(txt, 540, 390, 56, {fill: S.col.INK});
  });
}
