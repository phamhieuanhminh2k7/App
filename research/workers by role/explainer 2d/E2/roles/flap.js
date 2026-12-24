function draw(g, t) {
  const k = S.flapUp(t);
  const a = k * 55 * Math.PI / 180;
  const h = S.geo.flap.hinge;
  const L = S.geo.flap.len;
  const th = S.geo.flap.th / 2;
  const u = [Math.cos(a), -Math.sin(a)];
  const n = [Math.sin(a), Math.cos(a)];
  const P = (s, o) => [h[0] + u[0] * s + n[0] * o, h[1] + u[1] * s + n[1] * o];

  g.at({ id: "flap" }, g => {
    g.shape([P(0, th), P(0, -th), P(L, -th), P(L, th)], { fill: S.col.flap, line: 0 });
    g.circle(h[0], h[1], 9, { fill: S.col.edge, line: 0 });
  });
}
