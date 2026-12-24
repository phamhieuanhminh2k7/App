function draw(g, t) {
  g.fill(S.col.bg);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // pipe first: it stands behind the bowl
  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w, color: S.col.pipe, soft: true });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 18, color: S.col.bowl, soft: true, shade: true });
  });

  g.at({ id: "tank" }, g => {
    g.line([[260, 380], [260, 740], [820, 740], [820, 380]], { w: 18, color: S.col.tank, soft: true });
  });
}

function drawTop(g, t) {
  g.label("tank", [300, 380], [0, -70], { at: at("tank") });
  g.label("bowl", [380, 960], [-150, -20], { at: at("bowl") });
  g.label("pipe", [240, 1100], [-100, 0], { at: at("pipe") });
}
