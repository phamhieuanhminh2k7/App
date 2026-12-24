function draw(g, t) {
  const G = S.geo;

  // Background, wall and ground, painted first.
  g.fill([S.col.sky, S.col.wall]);
  g.ground(G.groundY, S.col.ground);

  // Tank: empty open-topped box with a floor.
  g.at({ id: "tank" }, g => {
    g.shape(G.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[100, 620], [100, 930], [560, 930], [560, 620]], { w: 12, color: S.col.chinaLine });
  });

  // Bowl and short flush duct: empty, outlined, open at the top (no rim line from point 0 to 1).
  g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: S.col.inside, line: 0 });
    g.line([[640, 1040], [620, 1120], [560, 1190], [420, 1200], [340, 1180], [305, 1140], [300, 1040]],
      { w: 12, color: S.col.chinaLine, soft: true });
    g.line(G.duct.pts, { w: G.duct.w + 12, color: S.col.chinaLine, soft: true });
    g.line(G.duct.pts, { w: G.duct.w, color: S.col.inside, soft: true });
  });

  // Trap (bent pipe): empty tube with an outline, water can stand inside it later.
  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.pts, { w: G.pipe.w + 12, color: S.col.chinaLine, soft: true });
    g.line(G.pipe.pts, { w: G.pipe.w, color: S.col.inside, soft: true });
  });
}

function drawTop(g, t) {
  const a = ease(t, 0.5, 1.2);
  g.at({ a }, g => {
    g.text("water tank", 330, 560, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("handle", 620, 560, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("bowl", 470, 1262, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("trap pipe", 240, 1275, { size: 60, color: S.col.ink, plate: S.col.plate });
  });
}
