function draw(t, g) {
  const m = S.now(t);
  const words = S.words[m.name];
  const box = S.box[m.name] && S.box[m.name].sub;
  if (!words || !words.sub || !box) return;
  g.group("sub", () => {
    g.text(words.sub, box.x + box.w / 2, box.y + box.h / 2, S.size.sub, {fill: S.col.INK});
  });
}
