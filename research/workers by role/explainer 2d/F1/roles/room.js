function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.shape([[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.tankFill, line: 0 });
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 14, color: S.col.outline });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.ceramic, line: 0 });
    g.line(S.geo.bowl, { w: 14, color: S.col.outline });
  });

  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 14, color: S.col.outline });
    g.line(P, { w: S.geo.pipe.w, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  g.label("water tank", [540, 300], [0, -150], { at: 0.5 });
  g.label("bowl", [380, 900], [-220, 0], { at: 0.5 });
  g.label("trap", [420, 1260], [-220, 0], { at: 0.5 });
}
