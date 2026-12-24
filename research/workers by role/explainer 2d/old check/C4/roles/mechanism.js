function draw(g, t) {
  const G = S.geo;
  const C = S.col;
  const hT = S.handleTurn(t);
  const fU = S.flapUp(t);
  const deg2rad = d => d * Math.PI / 180;

  // Handle geometry: rotate outer/inner ends about pivot by +25*hT degrees
  const rot = (p, deg) => {
    const a = deg2rad(deg);
    const dx = p[0] - G.handle.pivot[0];
    const dy = p[1] - G.handle.pivot[1];
    return [
      G.handle.pivot[0] + dx * Math.cos(a) - dy * Math.sin(a),
      G.handle.pivot[1] + dx * Math.sin(a) + dy * Math.cos(a)
    ];
  };
  const handleDeg = G.handle.deg * hT;
  const innerNow = rot(G.handle.inner, handleDeg);
  const outerNow = rot(G.handle.outer, handleDeg);

  // Flap geometry: plate from hinge, turned by -deg*flapUp degrees (free end goes up)
  const fa = deg2rad(-G.flap.deg * fU);
  const hx = G.flap.hinge[0], hy = G.flap.hinge[1];
  const flapEnd = [hx + G.flap.len * Math.cos(fa), hy + G.flap.len * Math.sin(fa)];
  const chainPt = [hx + G.flap.chainAt * Math.cos(fa), hy + G.flap.chainAt * Math.sin(fa)];

  // Chain: straight line from handle inner end to flap chain point
  const chainPts = [innerNow, chainPt];

  // Float: ball centre rides on tank water surface
  const fx = G.float.x;
  const fy = S.floatY(t);

  // Tap open/closed
  const tapO = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([G.handle.pivot, outerNow], { w: 22, color: C.metalDark, soft: true });
    g.line([G.handle.pivot, innerNow], { w: 14, color: C.metal, soft: true });
    g.circle(G.handle.pivot[0], G.handle.pivot[1], 16, { fill: C.metalDark });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 8, color: C.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.shape([
      [hx, hy - G.flap.thick / 2],
      [flapEnd[0], flapEnd[1] - G.flap.thick / 2],
      [flapEnd[0], flapEnd[1] + G.flap.thick / 2],
      [hx, hy + G.flap.thick / 2]
    ], { fill: C.flap, soft: true });
  });

  g.at({ id: "float" }, g => {
    const arm = G.floatArm;
    g.line([arm, [fx, fy]], { w: 10, color: C.metalDark, soft: true });
    g.circle(fx, fy, G.float.r, { fill: C.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(G.tap.x - 10, G.tap.y - 14, 28, 28, { fill: C.metal, round: 6 });
    g.line([[G.tap.x + 18, G.tap.y], G.tap.mouth], { w: 12, color: C.metalDark, soft: true });
  });

  if (tapO > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const top = G.tank.y0 + 0;
      const surf = fy - G.float.r;
      const x = G.tap.mouth[0];
      const y0 = G.tap.mouth[1];
      const y1 = S.tankK ? (G.tank.y1 - (G.tank.y1 - G.tank.y0) * 0.0) : y0;
      g.line([[x, y0], [x, Math.max(y0 + 10, G.tank.y0 + 40)]], { w: 10 * tapO, color: C.water, soft: true, draw: tapO });
    });
  }
}
