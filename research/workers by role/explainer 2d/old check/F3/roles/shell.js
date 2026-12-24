function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.groundY, S.col.ground, { hill: 30 });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.points, { w: S.geo.pipe.w, color: S.col.pipe });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl });
  });

  g.at({ id: "tank" }, g => {
    g.shape([[300, 360], [620, 360], [620, 690], [300, 690]], { fill: S.col.tank });
    g.line([[300, 360], [300, 690], [620, 690], [620, 360]], { w: 10, color: S.col.outline });
  });
}
