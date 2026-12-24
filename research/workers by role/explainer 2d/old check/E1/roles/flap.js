function draw(g, t) {
  const f = S.geo.flap;
  const ang = f.deg * S.flapUp(t);
  const P = p => S.turnPt(f.hinge, p, ang);
  const floor = S.geo.tank.y1;
  const bottomOff = floor - f.hinge[1];
  g.at({ id: "flap" }, g => {
    g.shape([
      P([0, bottomOff - f.thick]),
      P([-f.len, bottomOff - f.thick]),
      P([-f.len, bottomOff]),
      P([0, bottomOff])
    ], { fill: S.col.flap, soft: false });
    const r = P(f.ring);
    g.circle(r[0], r[1], 7, { fill: S.col.outline });
  });
}
