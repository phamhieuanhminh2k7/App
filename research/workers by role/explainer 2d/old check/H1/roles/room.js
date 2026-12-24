function draw(g, t) {
  g.fill([S.col.sky, "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Tank: open box with walls and a floor, no water
  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], {
      w: 14,
      color: dark(S.col.tank),
      soft: true
    });
  });

  // Bowl: outline only, empty
  g.at({ id: "bowl" }, g => {
    const pts = S.geo.bowl.concat([S.geo.bowl[0]]);
    g.line(pts, { w: 12, color: dark(S.col.bowl), soft: true });
  });

  // Pipe: bent tube outline with empty interior
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 12, color: dark(S.col.pipe), soft: true });
    g.line(P, { w: S.geo.pipe.w - 12, color: "#dfe8ee", soft: true });
  });
}

function drawTop(g, t) {
  g.label("tank", [260, 500], [-170, 0], { at: at("tank") });
  g.label("bowl", [330, 930], [-200, 0], { at: at("bowl") });
  g.label("pipe", [850, 1100], [100, -120], { at: at("pipe") });
}
