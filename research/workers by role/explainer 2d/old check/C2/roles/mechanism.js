// ===== mechanism: handle, chain, flap, float, tap =====
function draw(g, t) {
  const geo = S.geo;
  const H = S.handleTurn(t);   // handle turn
  const U = S.flapUp(t);       // flap lift
  const K = S.tapOpen(t);      // tap valve
  // float centre: its bottom sits exactly on the tank water surface from S.floatY
  const surface = S.floatY(t);
  const Y = surface - geo.float.r;

  g.at({ id: "handle" }, g => {
    const grip = geo.gripAt(H);
    const arm = geo.armAt(H);
    const [px, py] = geo.handle.pivot;
    g.line([grip, geo.handle.pivot, arm], { w: 16, color: S.col.handle });
    g.circle(px, py, 14, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    g.line([geo.armAt(H), geo.hookAt(U)], { w: 8, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    const h = geo.flap.hinge;
    const L = geo.flap.len;
    const th = geo.flap.thick / 2;
    const d = geo.flap.deg;
    const pts = [
      [h[0], h[1] - th],
      [h[0] + L, h[1] - th],
      [h[0] + L, h[1] + th],
      [h[0], h[1] + th]
    ].map(p => geo.turn(h, p, d, U));
    g.shape(pts, { fill: S.col.flap, soft: true, line: 0 });
  });

  // float: rides on the tank water surface; its arm runs from the fixed tap pivot to the float's middle
  g.at({ id: "float" }, g => {
    const fx = geo.float.x;
    const r = geo.float.r;
    const ap = geo.tap.armPivot;
    g.line([[ap[0], ap[1]], [fx, Y]], { w: 10, color: S.col.arm });
    g.circle(fx, Y, r, { fill: S.col.float, line: 0 });
  });

  // tap: fixed spout and valve lever, constant size
  g.at({ id: "tap" }, g => {
    const w = geo.tap.wall;
    const m = geo.tap.mouth;
    const ap = geo.tap.armPivot;
    // metal spout from the tank wall
    g.line([w, m], { w: 26, color: S.col.tap });
    g.circle(w[0], w[1], 18, { fill: S.col.tap, line: 0 });
    // valve lever that lifts as the tap opens
    const lev = geo.turn(w, [w[0], w[1] - 40], -45, K);
    g.line([w, lev], { w: 8, color: S.col.tap });
    // fixed pivot of the float arm
    g.circle(ap[0], ap[1], 9, { fill: S.col.arm, line: 0 });
  });
}
