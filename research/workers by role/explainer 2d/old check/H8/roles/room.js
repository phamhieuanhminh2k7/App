function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    g.line([[340, 400], [340, 680], [740, 680], [740, 400]], { w: 14, color: "#6b7785" });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 14, color: "#6b7785" });
  });

  g.at({ id: "pipe" }, g => {
    pipe(g, S.geo.pipe.points, { w: S.geo.pipe.w, full: 0, color: "#6b7785" });
  });
}

function drawTop(g, t) {
  g.label("water tank", [540, 400], [0, -70], {});
  g.label("bowl", [300, 950], [-200, 0], {});
  g.label("trap pipe", [660, 1220], [0, 80], {});
}
