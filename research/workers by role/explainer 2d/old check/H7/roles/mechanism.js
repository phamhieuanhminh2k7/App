function draw(g, t) {
  const T = S.geo.tank, B = S.geo.bowl, H = S.geo.handle, C = S.geo.chain, F = S.geo.flap, FL = S.geo.float, TP = S.geo.tap;
  const handleA = S.handleTurn(t) * -28;
  const endX = H.end[0], endY = H.end[1];
  const pv = H.pivot;
  const rot = (x, y, a) => {
    const r = a * Math.PI / 180, dx = x - pv[0], dy = y - pv[1];
    return [pv[0] + dx * Math.cos(r) - dy * Math.sin(r), pv[1] + dx * Math.sin(r) + dy * Math.cos(r)];
  };
  const armEnd = rot(endX, endY, handleA);
  const flapK = S.flapUp(t);
  const flapY = F.y - flapK * 60;
  const flapX = F.x;
  const surfaceY = S.floatY(t);
  const floatCY = surfaceY - FL.r;
  const tapK = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([pv, armEnd], { w: 22, color: S.col.handle, line: 0 });
    g.circle(pv[0], pv[1], 16, { fill: S.col.handle });
  });

  const chainTop = armEnd;
  const chainBot = [flapX, flapY - F.h / 2];
  g.at({ id: "chain" }, g => {
    g.line([chainTop, chainBot], { w: 6, color: S.col.chain, line: 0 });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapX, flapY, F.w, F.h, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.circle(FL.x, floatCY, FL.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(TP.x, TP.y, 60, 22, { fill: S.col.tap, round: 6 });
    g.rect(TP.x + 30, TP.y + 14, 14, 28, { fill: S.col.tap, round: 4 });
  });
}
