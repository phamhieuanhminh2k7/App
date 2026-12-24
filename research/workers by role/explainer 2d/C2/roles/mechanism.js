function draw(g, t) {
  const turn = S.handleTurn(t);
  const up = S.flapUp(t);
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const pivot = S.geo.handle.pivot;
  const armEnd = S.armEndAt(turn);
  const grip = S.gripAt(turn);
  const tip = S.flapTipAt(up);
  const hinge = S.geo.flap.hinge;

  g.at({ id: "tap" }, g => {
    g.line([[140, 530], S.geo.tap.wall, S.geo.tap.mouth], { w: 22, color: S.col.tap });
    g.circle(S.geo.tap.wall[0], S.geo.tap.wall[1], 12, { fill: S.col.tap });
  });

  g.at({ id: "handle" }, g => {
    g.line([armEnd, pivot, grip], { w: 14, color: S.col.handle });
    g.circle(pivot[0], pivot[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([armEnd, tip], { w: 6, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(hinge[0], hinge[1], 10, { fill: S.col.flap });
  });

  g.at({ id: "float" }, g => {
    g.line([S.geo.tap.armFrom, [fx, fy]], { w: 8, color: S.col.arm });
    g.circle(fx, fy, fr, { fill: S.col.float });
  });
}
