function draw(g, t) {
  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe, { w: 68, color: S.col.chinaEdge });
    g.line(S.geo.pipe, { w: 52, color: S.col.inside });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([...S.geo.bowl, S.geo.bowl[0]], { w: 12, color: S.col.chinaEdge });
    g.line([[388, 900], [388, 1000]], { w: 12, color: S.col.chinaEdge });
    g.line([[472, 900], [472, 1000]], { w: 12, color: S.col.chinaEdge });
  });

  g.at({ id: "tank" }, g => {
    g.shape(S.geo.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[172, 560], [172, 908], [385, 908]], { w: 16, color: S.col.chinaEdge });
    g.line([[628, 560], [628, 908], [475, 908]], { w: 16, color: S.col.chinaEdge });
  });
}

function drawTop(g, t) {
  g.label("tank", [400, 560], [0, -60]);
  g.label("float", [320, 650], [-210, -170]);
  g.label("flap", [478, 892], [242, 38]);
  g.label("bowl", [590, 1100], [100, 90]);
  g.label("bent pipe", [100, 1230], [160, 50]);
}
