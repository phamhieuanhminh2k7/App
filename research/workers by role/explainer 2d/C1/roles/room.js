function draw(g, t) {
  g.fill(S.col.sky);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "tank" }, g => {
    g.rect(330, 685, 420, 330, { fill: S.col.inside, line: 0 });
    g.rect(128, 685, 16, 330, { fill: S.col.porcelain });
    g.rect(532, 685, 16, 330, { fill: S.col.porcelain });
    g.rect(255, 850, 270, 16, { fill: S.col.porcelain });
    g.rect(500, 850, 80, 16, { fill: S.col.porcelain });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([[360, 950], [360, 1110]], { w: 10, color: S.col.ink });
    g.line([[360, 1180], [380, 1190], [500, 1200], [610, 1170], [695, 1070], [720, 950]], { w: 10, color: S.col.ink });
  });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe, { w: 84, color: S.col.ink });
    g.line(S.geo.pipe, { w: 70, color: S.col.porcelain });
    g.line(S.geo.pipe, { w: 54, color: S.col.inside });
  });
}

function drawTop(g, t) {
  g.label("tank", [330, 520], [-120, -40], { at: at("tank") });
  g.label("handle", [600, 590], [70, -90], { at: at("handle") });
  g.label("tap", [120, 545], [-70, -50], { at: at("tap") });
  g.label("bowl", [360, 950], [-150, -30], { at: at("bowl") });
  g.label("pipe", [175, 1180], [-100, 0], { at: at("pipe") });
}
