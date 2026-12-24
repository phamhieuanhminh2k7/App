function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const e = S.enter(t);
  const b = S.box.end.button;
  const cx = b.x + b.w / 2 + e.dx;
  const cy = b.y + b.h / 2 + e.dy;
  g.group("button", () => {
    g.rect(cx - 320, cy - 80, 640, 160, { fill: S.col.TERRA, r: 80, alpha: 1 });
    g.text(S.words.button, cx, cy, S.words.buttonSize, { fill: S.col.CREAM, bold: true, alpha: 1 });
  });
}
