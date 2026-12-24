function draw(g, t) {
  // ----- handle: turns around its pivot when pushed -----
  const P = S.geo.handle.pivot;
  const hk = S.handleTurn(t);
  const th0 = Math.atan2(-20, 70);          // rest angle, so the arm end is S.geo.handle.armEnd
  const L = Math.hypot(70, 20);
  const th = th0 + hk * 0.698;              // pushed: about 40 degrees down
  const end = [P[0] + L * Math.cos(th), P[1] + L * Math.sin(th)];

  // ----- flap: closed on the tank floor, lifts when the chain pulls -----
  const fk = S.flapUp(t);
  const fcx = S.geo.flap.x;
  const fcy = S.geo.flap.y - 90 * fk;       // flap centre
  const top = [fcx, fcy - S.geo.flap.h / 2]; // top of the flap, where the chain ends

  // ----- float: its centre is the tank water surface, rising with the fill -----
  const ys = S.geo.tankPts.map(p => p[1]);
  const topY = Math.min(...ys);
  const botY = Math.max(...ys);
  const fill = S.tankK(t);
  const fy = botY + 14 - fill * (botY - topY + 28);   // same surface as level()
  const fx = S.geo.float.x;

  g.at({ id: "handle" }, g => {
    g.line([P, end], { w: 14, color: S.col.handle });
    g.circle(P[0], P[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const n = 9;
    g.line([end, top], { w: 6, color: S.col.chain });
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const x = end[0] + (top[0] - end[0]) * u;
      const y = end[1] + (top[1] - end[1]) * u;
      g.circle(x, y, 6, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.rect(fcx, fcy, S.geo.flap.w, S.geo.flap.h, { fill: S.col.flap, round: 6 });
  });

  g.at({ id: "tap" }, g => {
    g.rect(S.geo.tap.x, S.geo.tap.y + 2, 60, 22, { fill: S.col.tap, round: 8 });
    g.rect(S.geo.tap.x, S.geo.tap.y + 24, 16, 14, { fill: S.col.tap });
  });

  g.at({ x: fx, y: fy, id: "float" }, g => {
    // float arm: from the ball up to the tap body (ball stays on the water surface)
    g.line([[0, 0], [S.geo.tap.x + 30 - fx, S.geo.tap.y + 12 - fy]], { w: 8, color: S.col.tap });
    g.circle(0, 0, S.geo.float.r, { fill: S.col.float });
  });
}
