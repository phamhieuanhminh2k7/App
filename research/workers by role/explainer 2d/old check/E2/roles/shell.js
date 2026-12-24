function draw(g, t) {
  const C = S.col, G = S.geo;
  const T = G.tank;

  // Background and floor
  g.fill(C.sky);
  g.ground(G.ground, C.floor, { hill: 0 });

  // Flush duct: tank outlet down into the bowl (water is drawn later by bowlwater)
  g.line(G.flushDuct, { w: 62, color: C.line });
  g.line(G.flushDuct, { w: 54, color: C.china });

  // Tank: open-top walls, floor with the outlet hole left open
  g.at({ id: "tank" }, g => {
    const top = T.y0 - 18, bottom = T.y1 + 18;
    const cy = (top + bottom) / 2, h = bottom - top;
    // empty inner space
    g.rect((T.x0 + T.x1) / 2, (T.y0 + T.y1) / 2, T.x1 - T.x0, T.y1 - T.y0, { fill: C.inside, line: 0 });
    // left and right walls, 18 thick
    g.rect(T.x0 - 9, cy, 18, h, { fill: C.china, line: 0 });
    g.rect(T.x1 + 9, cy, 18, h, { fill: C.china, line: 0 });
    // floor, split around the outlet hole
    const fy = T.y1 + 9;
    const o = G.outlet;
    g.rect((T.x0 - 18 + o.x0) / 2, fy, o.x0 - (T.x0 - 18), 18, { fill: C.china, line: 0 });
    g.rect((o.x1 + T.x1 + 18) / 2, fy, (T.x1 + 18) - o.x1, 18, { fill: C.china, line: 0 });
  });

  // Pipe (the bent trap): hollow tube starting at the bowl.
  // Its lower end stops at y 1300 so the rounded ends stay above the subtitle zone (y 1385).
  const pipePts = G.pipe.pts.slice(0, -1).concat([[905, 1300]]);
  g.at({ id: "pipe" }, g => {
    g.line(pipePts, { w: G.pipe.w + 24, color: C.china });
    g.line(pipePts, { w: G.pipe.w, color: C.inside });
  });

  // Bowl: pedestal, china wall, empty inner bowl
  g.at({ id: "bowl" }, g => {
    const c = [540, 1010], k = 1.08;
    // outer wall: scale the inner outline outward, keep the pipe opening exact
    const O = G.bowl.map(p => (p[0] === 660)
      ? p
      : [c[0] + (p[0] - c[0]) * k, c[1] + (p[1] - c[1]) * k]);
    g.shape(G.pedestal, { fill: C.china, line: 0 });
    g.shape(O, { fill: C.china, line: 0 });
    g.shape(G.bowl, { fill: C.inside, line: 0 });
  });
}
