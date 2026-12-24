function draw(g, t) {
  const F = S.geo.float;
  const surf = S.surfY(t);
  const cy = surf - F.r;

  // arm drawn first so it lies behind the float ball
  g.line([F.armPivot, [F.x, surf]], { w: 12, color: S.col.arm });
  g.circle(F.armPivot[0], F.armPivot[1], 12, { fill: S.col.arm });

  g.at({ id: "float" }, g => {
    g.circle(F.x, cy, F.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.line([[900, 590], [830, 605]], { w: 18, color: S.col.tap });
    g.rect(930, 590, 60, 26, { fill: S.col.tap, round: 8 });
  });

  const k = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && k > 0.01) {
    g.at({ id: "tapflow" }, g => {
      g.line([[830, 612], [830, surf]], { w: 14, color: S.col.water, soft: true });
    });
  }
}
