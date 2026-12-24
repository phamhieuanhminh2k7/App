function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const e = S.enter(t);
  const cx = 540 + e.dx;
  const cy = 1530 + e.dy;
  g.group("button", () => {
    g.rect(cx - 320, cy - 80, 640, 160, { fill: S.col.TERRA, r: 80 });
    g.text(S.words.button, cx, cy, S.words.buttonSize, { fill: S.col.CREAM, bold: true });
  });
}
