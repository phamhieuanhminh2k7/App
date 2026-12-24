function draw(t, g) {
  const m = S.moment(t);
  const txt = S.sub[m.name];
  const box = S.box[m.name] && S.box[m.name].sub;
  if (!txt || !box) return;
  g.group("sub", () => {
    const size = m.name === 'hook' ? 56 : 44;
    // Keep the line inside its own box (x 60..1020, y 340..440), centred on the box.
    const w = txt.length * 0.58 * size;
    const half = Math.min(w / 2, box.w / 2);
    const cx = Math.min(box.x + box.w - half, Math.max(box.x + half, box.x + box.w / 2));
    g.text(txt, cx, 390, size, {fill: S.col.INK});
  });
}
