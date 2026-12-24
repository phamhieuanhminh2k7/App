function draw(g, t) {
  const T = S.geo.tank;
  const pts = [[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]];
  g.at({ id: "tankwater" }, g => {
    level(g, pts, { k: S.tankK(t), color: S.col.water });
  });
}
