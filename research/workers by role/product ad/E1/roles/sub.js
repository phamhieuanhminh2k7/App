function draw(t, g) {
  const m = S.at(t);
  const txt = S.words.sub[m.name];
  const box = S.box[m.name] && S.box[m.name].sub;
  if (!txt || !box) return;
  g.group("sub", () => {
    g.text(txt, box.x + box.w / 2, box.y + box.h / 2, S.size.sub, { fill: S.col.INK });
  });
}
