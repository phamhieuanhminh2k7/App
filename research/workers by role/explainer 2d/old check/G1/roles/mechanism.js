function rot(p, c, deg) {
  const a = deg * Math.PI / 180;
  const dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
}

function draw(g, t) {
  const P = S.geo.handlePivot;
  const hd = -25 * S.handleTurn(t);
  const outer = rot(S.geo.handleEnd, P, hd);
  const armTop = rot(S.geo.armEnd, P, hd);

  // flap: lifts 3.6-4.4, stays up while draining, closes again 14.2-15.4 (back to 0 degrees, lying on the floor)
  const H = S.geo.flap.hinge;
  const liftK = Math.max(0, Math.min(1, ease(t, 3.6, 4.4)));
  const closeK = 1 - Math.max(0, Math.min(1, ease(t, 14.2, 15.4)));
  const flapK = Math.max(0, Math.min(1, liftK * closeK));
  const fd = 70 * flapK;
  const free = rot([H[0] - S.geo.flap.len, H[1]], H, fd);
  const fb = rot([H[0] - S.geo.chainAtFlap, H[1]], H, fd);

  // float: rides ON the tank water surface, rises with it while the tank refills (14.3-18.6)
  const fx = S.geo.float.x;
  const surf = S.floatY(t);
  const fy = surf - 19;
  const TP = S.geo.tap.pivot;

  g.at({ id: "handle" }, g => {
    g.line([outer, armTop], { w: 14, color: S.col.metal });
    g.circle(P[0], P[1], 14, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line([armTop, fb], { w: 10, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([H, free], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(H[0], H[1], 9, { fill: S.col.metal });
  });

  g.at({ id: "float" }, g => {
    g.line([TP, [fx, fy]], { w: 8, color: S.col.metal });
    g.circle(fx, fy, S.geo.float.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.line([[1000, 590], [930, 590], [S.geo.tap.spout[0], S.geo.tap.spout[1]]], { w: 22, color: S.col.metal });
  });
}
