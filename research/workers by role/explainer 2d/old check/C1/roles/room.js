function draw(g, t) {
  const G = S.geo;

  g.ground(G.groundY, S.col.ground, { hill: 0 });

  g.at({ id: "tank" }, g => {
    g.shape(G.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[170, 500], [170, 840], [650, 840], [650, 500]], { w: 12, color: S.col.line });
  });

  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.pts, { w: G.pipe.w + 12, color: S.col.line });
    g.line(G.pipe.pts, { w: G.pipe.w - 12, color: S.col.inside });
  });

  g.at({ id: "bowl" }, g => {
    g.line(G.down.pts, { w: G.down.w, color: S.col.inside });
    g.shape(G.bowl, { fill: S.col.inside, line: 0 });
    g.line([...G.bowl, G.bowl[0]], { w: 12, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("tank", [300, 500], [0, -60]);
  g.label("float", [320, 600], [-190, 330]);
  g.label("flap", [495, 830], [-165, 100]);
  g.label("bowl", [610, 1190], [40, 95]);
  g.label("bent pipe", [255, 1077], [-145, 43]);
}
