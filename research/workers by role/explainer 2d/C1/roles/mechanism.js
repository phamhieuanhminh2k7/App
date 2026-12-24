function draw(g, t) {
  const turn = S.handleTurn(t);
  const arm = S.geo.handleAt(S.geo.armEnd, turn);
  const grip = S.geo.handleAt(S.geo.grip, turn);
  const up = S.flapUp(t);
  const tip = S.geo.flapTip(up);
  const hinge = S.geo.flapHinge;
  const fy = S.floatY(t);
  const fx = S.geo.floatX;
  const k = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([arm, grip], { w: 22, color: S.col.handle });
    g.circle(S.geo.pivot[0], S.geo.pivot[1], 16, { fill: S.col.ink });
  });

  g.at({ id: "chain" }, g => {
    g.line([arm, tip], { w: 6, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: S.geo.flapThick, color: S.col.flap });
  });

  g.at({ id: "float" }, g => {
    g.line([S.geo.tapPivot, [fx, fy]], { w: 8, color: S.col.tap });
    g.circle(fx, fy, S.geo.floatR, { fill: S.col.float });
  });

  // The tap is a fitting outside the tank's left wall (wall at x 120).
  // Its spout ends just short of the wall so it does not lie over the tank.
  g.at({ id: "tap" }, g => {
    const end = [108, 545];
    g.line([[76, 545], end], { w: 22, color: "#ffffff" });
    g.line([[76, 545], end], { w: 18, color: S.col.tap });
    const tab = [88 - 4 * k, 545 - 24 * (1 - k)];
    g.line([end, tab], { w: 8, color: S.col.tap });
  });
}
