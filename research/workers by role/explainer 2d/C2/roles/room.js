function draw(g, t) {
  g.fill([S.col.wallBg, S.col.wallBg]);
  g.ground(S.geo.groundY, S.col.ground, { hill: 0 });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w + 14, color: S.col.line });
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w, color: S.col.inside });
  });

  g.at({ id: "tank" }, g => {
    const r = S.geo.tank;
    g.rect((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r.x1 - r.x0, r.y1 - r.y0, { fill: S.col.inside, line: 0 });
    g.line([[r.x0, r.y0], [r.x0, r.y1], [470, r.y1]], { w: 22, color: S.col.line });
    g.line([[570, r.y1], [r.x1, r.y1], [r.x1, r.y0]], { w: 22, color: S.col.line });
  });

  g.at({ id: "bowl" }, g => {
    const b = S.geo.bowl;
    g.shape(b, { fill: S.col.inside, line: 0 });
    g.rect(520, 896, 100, 72, { fill: S.col.inside, line: 0 });
    g.line(b, { w: 22, color: S.col.line });
    g.line([[470, 860], [470, 932]], { w: 22, color: S.col.line });
    g.line([[570, 860], [570, 932]], { w: 22, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("water tank", [410, 520], [0, -50], { at: at("tank") });
  g.label("handle", [730, 590], [110, -60], { at: at("handle") });
  g.label("flap", [450, 854], [-150, -10], { at: at("flap") });
  g.label("bowl", [420, 1140], [0, 70], { at: at("bowl") });
  g.label("pipe", [200, 955], [-80, -70], { at: at("pipe") });
  g.label("float", [340, 600], [-190, 30], { at: at("float") });
}
