function draw(g, t) {
  // Ground first: sky, then grass to the ground line.
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Tank: open box outline with a floor, empty.
  g.at({ id: "tank" }, g => {
    const pts = [[480, 330], [480, 620], [800, 620], [800, 330]];
    g.line(pts, { w: 22, color: dark(S.col.tank) });
    g.line(pts, { w: 14, color: S.col.tank });
  });

  // Bowl: outline only, empty.
  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 20, color: dark(S.col.bowl) });
    g.line(S.geo.bowl, { w: 12, color: S.col.bowl });
  });

  // Pipe (trap): two walls of the bent tube, empty.
  g.at({ id: "pipe" }, g => {
    const wall1 = [[655, 1180], [655, 1285], [915, 1285], [915, 1075], [960, 1075]];
    const wall2 = [[725, 1180], [725, 1215], [845, 1215], [845, 1005], [960, 1005]];
    g.line(wall1, { w: 16, color: dark(S.col.pipe) });
    g.line(wall2, { w: 16, color: dark(S.col.pipe) });
    g.line(wall1, { w: 10, color: S.col.pipe });
    g.line(wall2, { w: 10, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  // Labels: 1 to 3 words each, never the words the subtitle shows at the same time.
  g.label("tank", [800, 470], [120, -160], { at: at("why") });
  g.label("bowl", [830, 950], [130, -120], { at: at("why") });
  g.label("trap", [930, 1005], [0, -80], { at: at("why") });
}
