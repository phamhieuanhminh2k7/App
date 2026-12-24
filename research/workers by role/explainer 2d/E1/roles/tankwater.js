function draw(g, t) {
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: S.col.water });
  });
}
