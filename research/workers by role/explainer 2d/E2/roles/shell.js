function draw(g, t) {
  const C = S.col, G = S.geo;
  g.fill(C.bg);
  g.ground(G.groundY, C.floor);

  // pipe: behind the bowl, so drawn first
  g.at({ id: "pipe" }, g => {
    const P = G.pipe.pts;
    g.line(P, { w: G.pipe.w, color: C.pipe });
    g.line(P, { w: G.pipe.inner, color: C.inside });
  });

  // tank: inner space, left wall, right wall, floor with the gap for the neck
  g.at({ id: "tank" }, g => {
    g.rect(400, 680, 500, 360, { fill: C.inside, line: 0 });
    g.rect(141, 689, 18, 378, { fill: C.porcelain });
    g.rect(659, 689, 18, 378, { fill: C.porcelain });
    g.rect(276, 869, 288, 18, { fill: C.porcelain });
    g.rect(589, 869, 158, 18, { fill: C.porcelain });
  });

  // bowl: porcelain wall outside the inner shape, neck under the flap
  g.at({ id: "bowl" }, g => {
    const B = G.bowl;
    let cx = 0, cy = 0;
    B.forEach(p => { cx += p[0]; cy += p[1]; });
    cx /= B.length; cy /= B.length;
    const outer = B.map(([x, y]) => {
      const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy);
      return [x + dx / d * 18, y + dy / d * 18];
    });
    g.shape(outer, { fill: C.porcelain });
    g.rect(465, 905, 108, 90, { fill: C.porcelain });
    g.shape(B, { fill: C.inside });
    g.rect(465, 905, 90, 90, { fill: C.inside });
  });
}
