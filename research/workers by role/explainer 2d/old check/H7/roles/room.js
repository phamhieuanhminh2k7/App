function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground.y, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    g.line([[330, 170], [330, 470], [700, 470], [700, 170]], { w: 18, color: S.col.tank });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 18, color: S.col.bowl });
  });

  g.at({ id: "pipe" }, g => {
    pipe(g, S.geo.pipe.points, { w: S.geo.pipe.w, full: 0, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  g.label("Tank", [330, 300], [-180, 0]);
  g.label("Bowl", [730, 780], [190, 0]);
  g.label("Trap pipe", [800, 1100], [150, 0]);
}
