function draw(g, t) {
  const closed = p => p.concat([p[0]]);

  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground);

  g.at({ id: "tank" }, g => {
    g.rect(430, 490, 420, 380, { fill: S.col.tank, line: 0 });
    g.rect(228, 490, 16, 380, { fill: S.col.tankWall, line: 0 });
    g.rect(632, 490, 16, 380, { fill: S.col.tankWall, line: 0 });
    g.rect(430, 688, 420, 16, { fill: S.col.tankWall, line: 0 });
  });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.points, { w: S.geo.pipe.w, color: S.col.pipe, line: 0 });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, line: 0 });
    g.line(closed(S.geo.bowl), { w: 8, color: S.col.bowlEdge });
  });
}
