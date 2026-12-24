function draw(g, t) {
  const G = S.geo, C = S.col;

  g.fill([C.bgTop, C.bgBottom]);
  g.ground(G.groundY, C.ground, { hill: 0 });

  g.at({ id: "tank" }, g => {
    const T = G.tank;
    const w = T.wall;
    // empty inside of the tank
    g.rect((T.x0 + T.x1) / 2, (T.y0 + T.y1) / 2, T.x1 - T.x0, T.y1 - T.y0, { fill: C.inside, line: 0 });
    // open-top box: left wall, floor, right wall (no lid)
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: w, color: C.line });
  });

  g.at({ id: "bowl" }, g => {
    const B = G.bowl.pts;
    // empty inside of the bowl
    g.shape(B, { fill: C.inside, line: 0 });
    // walls only; the open top (between the first and second point) has no outline
    g.line([B[0], B[5], B[4], B[3], B[2], B[1]], { w: 10, color: C.line });
    // the flush channel from the tank outlet into the bowl
    g.line(G.flush.pts, { w: G.flush.w + 10, color: C.line });
    g.line(G.flush.pts, { w: G.flush.w, color: C.inside });
  });

  g.at({ id: "pipe" }, g => {
    const P = G.pipe;
    // outline, pipe wall, then empty inside
    g.line(P.pts, { w: P.w + 12, color: C.line });
    g.line(P.pts, { w: P.w, color: C.pipe });
    g.line(P.pts, { w: P.w - 12, color: C.inside });
  });
}

function drawTop(g, t) {
  const C = S.col;
  g.text("tank", 700, 590, { size: 56, color: C.text, plate: C.plate });
  g.text("bowl", 470, 1270, { size: 56, color: C.text, plate: C.plate });
  g.text("pipe", 960, 1150, { size: 56, color: C.text, plate: C.plate });
}
