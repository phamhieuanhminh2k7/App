function draw(t, g) {
  if (S.at(t).name !== 'p3') return;
  const C = S.col, cx = 820;
  const e = S.ease(t, 11, 12);          // plug drifts down into its spot
  const xa = S.ease(t, 12.4, 13);       // red cross appears: nothing goes in
  const bob = Math.sin((t - 11) * 4) * 4;
  const py = 700 + 100 * e + bob;       // plug stays above the outlet, never touching it

  g.group('pic3', () => {
    // wall outlet, on screen for the whole of p3
    g.rect(cx - 130, 1000, 260, 280, {fill: C.INK, r: 40});
    g.rect(cx - 70, 1050, 40, 70, {fill: C.CREAM, r: 8});
    g.rect(cx + 30, 1050, 40, 70, {fill: C.CREAM, r: 8});

    // plug, hovering above the outlet with a gap, visible from the first instant
    g.rect(cx - 30, py + 80, 14, 40, {fill: C.LEAF});
    g.rect(cx + 16, py + 80, 14, 40, {fill: C.LEAF});
    g.rect(cx - 50, py, 100, 80, {fill: C.LEAF, r: 14});

    // red cross over the gap: nothing is plugged in
    g.line(cx - 32, 928, cx + 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
    g.line(cx + 32, 928, cx - 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
  });
}
