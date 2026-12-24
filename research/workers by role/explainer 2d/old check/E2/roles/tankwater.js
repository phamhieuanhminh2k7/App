function draw(g, t) {
  const T = S.geo.tank;
  const ys = S.floatY(t);
  const pts = [[T.x0, ys], [T.x1, ys], [T.x1, T.y1], [T.x0, T.y1]];
  g.at({ id: "tankwater" }, g => {
    g.shape(pts, { fill: S.col.water, line: 0 });
  });
}
