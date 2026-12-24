function draw(g, t) {
  const G = S.geo;
  const C = S.col;

  // ground and sky first
  g.fill(C.sky);
  g.ground(G.groundY, C.ground);

  // pipe (the trap): drawn first so it lies behind the bowl
  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.points, { w: G.pipe.w, color: C.pipe, soft: true });
  });

  // bowl: closed outline standing on the ground
  g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: C.bowl, soft: true });
  });

  // tank: cut-open box, shell only (left wall, right wall, floor)
  const T = G.tank;
  const th = 16;
  g.at({ id: "tank" }, g => {
    // left wall
    g.rect(T.x0 - th / 2, (T.y0 + T.y1 + th) / 2, th, T.y1 - T.y0 + th, { fill: C.tank, round: 0 });
    // right wall
    g.rect(T.x1 + th / 2, (T.y0 + T.y1 + th) / 2, th, T.y1 - T.y0 + th, { fill: C.tank, round: 0 });
    // floor
    g.rect((T.x0 + T.x1) / 2, T.y1 + th / 2, T.x1 - T.x0 + 2 * th, th, { fill: C.tank, round: 0 });
  });
}
