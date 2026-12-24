function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const b = S.box.end.button;
  const e = Math.min(1, Math.max(0, S.ease(t, m.from, m.from + 0.5)));
  const top = b.y + 60 * (1 - e);
  g.group("button", () => {
    g.rect(b.x, top, b.w, b.h, {fill: S.col.TERRA, r: 40, alpha: 1});
    g.text(S.button, b.x + b.w / 2, top + b.h / 2, 76, {fill: S.col.CREAM, bold: true, alpha: 1});
  });
}
