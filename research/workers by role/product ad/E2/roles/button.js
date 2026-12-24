function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const e = S.ease(t, m.from, m.from + 0.4);
  const top = 1460 + 60 * (1 - e);
  g.group("button", () => {
    g.rect(190, top, 700, 180, {fill: S.col.TERRA, r: 40});
    g.text(S.button, 540, top + 90, 76, {fill: S.col.CREAM, bold: true});
  });
}
