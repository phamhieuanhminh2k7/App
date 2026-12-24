function draw(g, t) {
  const F = S.geo.flap;
  const k = S.flapUp(t);
  g.at({ x: F.x, y: F.y - 80 * k, r: -25 * k, id: "flap" }, g => {
    g.rect(0, 0, F.w, F.h, { fill: S.col.flap, round: 6, line: 0 });
  });
}
