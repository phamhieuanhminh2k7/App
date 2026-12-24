function draw(g, t) {
  // Handle: pivot and rest end from the shared sheet.
  const p = S.geo.handle.pivot;
  const restEnd = S.geo.handle.end;
  const L = Math.hypot(restEnd[0] - p[0], restEnd[1] - p[1]);
  const base = Math.atan2(restEnd[1] - p[1], restEnd[0] - p[0]);
  const turn = S.handleTurn(t);
  const a = base - turn * (20 * Math.PI / 180);
  const end = [p[0] + L * Math.cos(a), p[1] + L * Math.sin(a)];

  // Flap top follows the flap as it lifts (flap rest top y = 666).
  // The flap rises 70 points at full lift; the chain's lower end sits
  // 6 points into the flap top so the two always touch.
  const lift = S.flapUp(t);
  const fx = S.geo.chain.to[0];
  const fy = 666 - 70 * lift + 6;

  g.at({ id: "handle" }, g => {
    g.line([p, end], { w: 14, color: S.col.handle, line: 0 });
    g.circle(p[0], p[1], 12, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    // Hangs slightly: the middle sags down a little.
    const mid = [(end[0] + fx) / 2, (end[1] + fy) / 2 + 12];
    g.line([end, mid, [fx, fy]], { w: 6, color: S.col.chain, line: 0 });
  });
}
