function draw(t, g) {
  if (S.at(t).name !== 'end') return;
  const e = S.enter(t);
  const cx = 540, cy = 1610;
  g.group("button", () => {
    g.at(cx + e.dx, cy + e.dy, e.s, () => {
      g.rect(-320, -80, 640, 160, { fill: S.col.TERRA, r: 40 });
      g.text('Get your SIPPO', 0, 0, S.size.button, { fill: S.col.CREAM, bold: true });
    });
  });
}
