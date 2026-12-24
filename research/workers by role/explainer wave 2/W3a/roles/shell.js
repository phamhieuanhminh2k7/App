function draw(g, t) {
  g.fill(["#fbfaf7", "#ece8df"]);
  g.ground(1250, S.col.ground, { hill: 0 });

  g.at({ id: "fridge" }, g => {
    // cabinet body, cut open
    g.rect(S.geo.fridge.x, S.geo.fridge.y, S.geo.fridge.w, S.geo.fridge.h, {
      fill: S.col.fridge,
      round: 28,
      shade: true
    });
    // inside cavity, the open part
    g.rect(540, 630, 520, 640, {
      fill: ["#dfe9f1", "#c6d6e3"],
      round: 18
    });
    // cut edge of the wall
    g.rect(540, 630, 520, 640, {
      fill: null,
      line: 6,
      color: "#9aa8b5",
      round: 18
    });
    // shelf inside
    g.rect(540, 720, 500, 16, {
      fill: "#c9d3dc",
      round: 6
    });
  });
}
