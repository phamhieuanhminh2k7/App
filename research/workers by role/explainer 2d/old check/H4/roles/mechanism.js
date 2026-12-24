// MECHANISM: handle, chain, flap, float, tap
// Parts drawn only in their named groups. Geometry and state from the sheet.

function draw(g, t) {
  const G = S.geo;
  const hx0 = G.handle.pivot[0], hy0 = G.handle.pivot[1];
  const hEnd = G.handle.end;
  const turn = S.handleTurn(t);

  // Handle arm end swings down a little when pushed (rotation about pivot).
  const ang = turn * 18 * Math.PI / 180;
  const ex = hx0 + (hEnd[0] - hx0) * Math.cos(ang);
  const ey = hy0 + (hEnd[1] - hy0) + (hEnd[0] - hx0) * Math.sin(ang);
  const armEnd = [ex, ey];

  // Flap rises with chain: from closed (y 588) to lifted (y 520).
  const fk = S.flapUp(t);
  const flapY = G.flap.y - 68 * fk;
  const flapX = G.flap.x;

  // Chain runs from the handle arm end to the flap top.
  const chainTop = armEnd;
  const chainBottom = [flapX, flapY - G.flap.h / 2];

  // Float centre rides ON the tank water surface, using the same formula as level():
  // surface = bottom + 14 - k * (bottom - top + 28), with the same k as the tank water.
  const tank = G.tank;
  const kTank = Math.max(0, Math.min(1, S.tankK(t)));
  const surfaceY = tank.y1 + 14 - kTank * (tank.y1 - tank.y0 + 28);
  const fx = G.float.x;
  const fy = surfaceY;

  // Tap opening: tap lever swings a little when open.
  const tapK = S.tapOpen(t);
  const tapX = G.tap.x, tapY = G.tap.y;

  g.at({ id: "handle" }, g => {
    g.line([[hx0, hy0], armEnd], { w: 22, color: S.col.handle, soft: true });
    g.circle(hx0, hy0, 26, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([chainTop, chainBottom], { w: 8, color: S.col.chain, soft: true, dash: [20, 12] });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapX, flapY, G.flap.w, G.flap.h, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.circle(fx, fy, G.float.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tapX, tapY, 36, 70, { fill: S.col.tap, round: 8 });
    g.line([[tapX + 18, tapY - 4], [tapX + 18 + 26 * tapK, tapY - 4 - 22 * tapK]], { w: 10, color: S.col.tap, soft: true });
  });
}
