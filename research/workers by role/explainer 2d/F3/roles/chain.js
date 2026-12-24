function draw(g, t) {
  const H = S.geo.handle;
  const C = S.geo.chain;

  // Handle turns about its pivot: 0 at rest, 36.5 degrees when pushed.
  const k = S.handleTurn(t);
  const a = (36.5 * Math.PI / 180) * k;
  const ca = Math.cos(a), sa = Math.sin(a);
  const P = H.pivot;
  const rot = p => {
    const x = p[0] - P[0], y = p[1] - P[1];
    return [P[0] + x * ca - y * sa, P[1] + x * sa + y * ca];
  };
  const inner = rot(H.inner);   // chain top, moves with the handle
  const end = rot(H.end);

  // Chain bottom hangs on the flap; the flap lifts with flapUp (assumed 70 px of travel).
  const lift = S.flapUp(t);
  const top = inner;
  const bottom = [C.bottom[0], C.bottom[1] - 70 * lift];

  g.at({ id: "handle" }, g => {
    g.line([inner, P, end], { w: 26, color: S.col.handle });
    g.circle(P[0], P[1], 14, { fill: S.col.handle });
    g.circle(end[0], end[1], 18, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([top, bottom], { w: 8, color: S.col.chain });
    const n = 9;
    for (let i = 0; i < n; i++) {
      const f = i / (n - 1);
      const x = top[0] + (bottom[0] - top[0]) * f;
      const y = top[1] + (bottom[1] - top[1]) * f;
      g.circle(x, y, 8, { fill: S.col.chain });
    }
  });
}
