function draw(g, t) {
  const k = S.flapUp(t);
  const lift = 60 * k;
  const f = S.geo.flap;
  g.at({ x: f.x, y: f.y - lift, id: "flap" }, g => {
    g.rect(0, 0, f.w, f.h, { fill: S.col.flap, round: 12 });
  });
}
