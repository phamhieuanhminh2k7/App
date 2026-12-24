function draw(g, t) {
  // ground first: sky and grass, painted to every edge
  g.fill([S.col.skyTop, S.col.skyBottom]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // tank: open box outline with a floor, empty
  g.at({ id: "tank" }, g => {
    const box = [[140, 400], [140, 660], [500, 660], [500, 400]];
    g.line(box, { w: 24, color: dark(S.col.tankWall), soft: true });
    g.line(box, { w: 12, color: S.col.tankWall, soft: true });
  });

  // bowl: outline basin, empty
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, line: 12 });
  });

  // trap: the bent pipe as an empty outlined channel starting in the bowl
  g.at({ id: "pipe" }, g => {
    const pts = S.geo.pipe.pts;
    g.line(pts, { w: S.geo.pipe.w + 14, color: dark(S.col.pipe), soft: true });
    g.line(pts, { w: S.geo.pipe.w - 14, color: S.col.skyBottom, soft: true });
  });
}

function drawTop(g, t) {
  // labels lie over everybody, kept above y 1370 and inside x 40..1040
  g.label("Water tank", [140, 400], [-40, -70]);
  g.label("Bowl", [530, 880], [110, -30]);
  g.label("Bent pipe", [400, 1100], [-150, 60]);
}
