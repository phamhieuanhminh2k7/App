function draw(g, t) {
  g.fill([S.col.sky, S.col.sky]);
  g.ground(S.geo.ground.y, S.col.ground);

  // Pipe (trap): drawn first so it sits behind the bowl.
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 12, color: S.col.outline });
    g.line(P, { w: S.geo.pipe.w - 12, color: S.col.pipe });
  });

  // Tank: open-top box with a floor at y1.
  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.shape([[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.tank, line: 0 });
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 12, color: S.col.outline });
  });

  // Bowl: outline open at the top, rim at rimY.
  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    g.shape(B.points, { fill: S.col.bowl, line: 0 });
    g.line(B.points, { w: 12, color: S.col.outline });
  });
}

function drawTop(g, t) {
  g.label("Tank", [440, 400], [0, -200]);
  g.label("Bowl", [200, 1000], [-150, -40]);
  g.label("Trap pipe", [520, 1250], [-240, 40]);
}
