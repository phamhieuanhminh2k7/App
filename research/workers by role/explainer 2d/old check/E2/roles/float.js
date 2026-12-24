function draw(g, t) {
  const F = S.geo.float, T = S.geo.tap;
  const y = S.floatY(t);

  g.at({ id: "float" }, g => {
    g.line([F.armFrom, [F.x, y]], { w: 12, color: S.col.metal, soft: true });
    g.circle(F.x, y, F.r, { fill: S.col.float });
    g.circle(F.x - 16, y - 16, 12, { fill: light(S.col.float) });
  });

  g.at({ id: "tap" }, g => {
    g.line([[T.x, T.y], T.spout], { w: 26, color: S.col.metal, soft: true });
    g.circle(T.x + 18, T.y, 22, { fill: S.col.metal });
  });

  if (t >= 14.0 && t <= 19.9) {
    g.at({ id: "tapflow", a: S.tapOpen(t) }, g => {
      g.line([T.spout, [T.spout[0], y]], { w: 14, color: S.col.water, soft: true });
    });
  }
}
