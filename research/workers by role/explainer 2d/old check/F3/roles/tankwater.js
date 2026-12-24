function draw(g, t) {
  const tank = S.geo.tank;
  const k = S.tankK(t);
  const top = tank.y0, bottom = tank.y1;
  const sy = bottom + 14 - k * (bottom - top + 28);
  const surf = Math.max(top, Math.min(bottom, sy));
  g.at({ id: "tankwater" }, g => {
    g.shape([[tank.x0, surf], [tank.x1, surf], [tank.x1, bottom], [tank.x0, bottom]], { fill: S.col.water, line: 0 });
  });
}
