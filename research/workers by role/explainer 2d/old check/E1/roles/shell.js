function draw(g, t) {
  const P = S.col.porcelain, IN = S.col.inside, OL = S.col.outline;

  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "pipe" }, g => {
    const pts = S.geo.pipe.pts;
    g.line(pts, { w: S.geo.pipe.w + 32, color: P, line: 0 });
    g.line(pts, { w: S.geo.pipe.w, color: IN, line: 0 });
  });

  g.at({ id: "bowl" }, g => {
    g.shape([[470, 1230], [620, 1230], [630, 1320], [460, 1320]], { fill: P, line: 0 });
    g.shape([[314, 944], [666, 944], [666, 1148], [644, 1236], [460, 1248], [354, 1168]], { fill: P, line: 0 });
    g.shape(S.geo.bowl, { fill: IN, line: 0 });
  });

  g.at({ id: "tank" }, g => {
    g.rect(670, 720, 460, 320, { fill: IN, line: 0 });
    g.rect(570, 920, 70, 80, { fill: IN, line: 0 });
    g.rect(432, 720, 16, 320, { fill: P, line: 0 });
    g.rect(916, 720, 16, 320, { fill: P, line: 0 });
    g.rect(471.5, 888, 95, 16, { fill: P, line: 0 });
    g.rect(768.5, 888, 295, 16, { fill: P, line: 0 });
    g.rect(527, 920, 16, 80, { fill: P, line: 0 });
    g.rect(613, 920, 16, 80, { fill: P, line: 0 });
  });
}
