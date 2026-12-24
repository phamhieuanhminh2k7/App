function draw(t, g) {
  if (S.at(t).name !== 'end') return;
  const e = S.enter(t);
  const box = S.box.end.button;
  const cx = box.x + box.w / 2;
  const cy = box.y + box.h / 2;
  g.group("button", () => {
    g.at(cx + e.dx, cy + e.dy, e.s, () => {
      g.rect(-320, -80, 640, 160, { fill: S.col.TERRA, r: 40 });
      g.text(S.words.button, 0, 0, S.size.button, { fill: S.col.CREAM, bold: true });
    });
  });
}
