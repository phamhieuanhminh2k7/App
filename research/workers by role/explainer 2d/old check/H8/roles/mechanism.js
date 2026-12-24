// Mechanism: handle, chain, flap, float, tap.
// Each part is drawn in its own named group; positions follow the shared state.

function draw(g, t) {
  const hk = S.handleTurn(t);          // 0..1 handle pushed
  const fk = S.flapUp(t);              // 0..1 flap open
  const tapK = S.tapOpen(t);

  // float centre rides on the tank water surface, same formula as level()
  const tg = S.geo.tank;
  const surfK = S.tankK(t);
  const fy = tg.y1 + 14 - surfK * (tg.y1 - tg.y0 + 28);

  const hp = S.geo.handle.pivot;       // [770, 420]
  const he = S.geo.handle.end;         // [880, 420]
  const arm = he[0] - hp[0];
  const ang = hk * 28 * Math.PI / 180;
  const armTip = [
    hp[0] + arm * Math.cos(ang),
    hp[1] + arm * Math.sin(ang)
  ];

  // flap: closed on tank floor (its top at y 670), lifts when open
  const fl = S.geo.flap;
  const flapCx = fl.x;
  const flapCy = fl.y - fk * 90;
  const flapTopY = flapCy - fl.h / 2;

  // chain: from the handle arm tip to the flap top
  const chainStart = armTip;
  const chainEnd = [flapCx, flapTopY];

  g.at({ id: "handle" }, g => {
    g.line([hp, armTip], { w: 16, color: S.col.handle, line: 0 });
    g.circle(hp[0], hp[1], 14, { fill: S.col.handle, line: 0 });
    g.circle(armTip[0], armTip[1], 9, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    const n = 9;
    const pts = [];
    for (let i = 0; i <= n; i++) {
      const k = i / n;
      pts.push([
        chainStart[0] + (chainEnd[0] - chainStart[0]) * k,
        chainStart[1] + (chainEnd[1] - chainStart[1]) * k + Math.sin(k * Math.PI) * 6 * (1 - fk)
      ]);
    }
    g.line(pts, { w: 6, color: S.col.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapCx, flapCy, fl.w, fl.h, { fill: S.col.flap, round: 8, line: 0 });
  });

  g.at({ id: "float" }, g => {
    const fx = S.geo.float.x;
    const fr = S.geo.float.r;
    // float arm: from a pivot on the tank's inner wall down to the ball
    const armPivot = [tg.x1 - 20, tg.y0 + 40];
    g.line([armPivot, [fx, fy]], { w: 8, color: S.col.handle, line: 0 });
    g.circle(fx, fy, fr, { fill: S.col.float, line: 0 });
  });

  g.at({ id: "tap" }, g => {
    const tp = S.geo.tap;
    // metal spout at the tank's wall, above the water
    g.rect(tp.x, tp.y, 60, 22, { fill: S.col.tap, round: 6, line: 0 });
    g.rect(tp.x - 24, tp.y + 14, 18, 40, { fill: S.col.tap, round: 6, line: 0 });
  });

  g.at({ id: "tapflow" }, g => {
    if (t < 14.0 || t > 19.9) return;
    const k = tapK;
    if (k <= 0) return;
    const tp = S.geo.tap;
    const topY = tp.y + 60;
    const botY = topY + 200 * k;
    g.line([[tp.x - 24, topY], [tp.x - 24, botY]], { w: 10, color: S.col.water, soft: true });
  });
}
