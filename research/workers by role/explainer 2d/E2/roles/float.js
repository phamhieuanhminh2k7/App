function draw(g, t) {
  const fx = S.geo.float.x;          // 300
  const r = S.geo.float.r;           // 55
  const ax = S.geo.tap.armFrom;      // [195, 535], where the arm meets the tap

  // float height: rides on the tank water, sinks while the tap runs, then rides up again
  const tank = S.geo.tank;
  const lowY = S.surfaceY(0.2, tank.y0, tank.y1);           // low-water surface
  const sunk = lowY + 8 * ease(t, 14.3, 15.2);               // float drops a little as the tap opens
  let fy = S.floatY(t);
  if (t >= 14.3 && t < 16.8) fy = sunk;
  if (t >= 16.8) fy = mix(sunk, S.floatY(t), ease(t, 16.8, 17.6));

  // tap, on the left wall of the tank
  g.at({ id: "tap" }, g => {
    g.line([[168, 530], [196, 530], [206, 550]], { w: 14, color: S.col.tap, soft: true });
    g.rect(150, 528, 44, 30, { fill: S.col.tap, round: 8 });
  });

  // water coming out of the tap, only while the tap is open
  if (t >= 14.0 && t <= 19.9 && S.tapOpen(t) > 0.02) {
    const nx = S.geo.tap.nozzle[0];  // 205
    const ny = S.geo.tap.nozzle[1];  // 550
    const sy = S.surfaceY(S.tankK(t), tank.y0, tank.y1);
    const L = sy - ny;
    g.at({ id: "tapflow" }, g => {
      g.line([[nx, ny], [nx, sy]], { w: 12, color: S.col.water, soft: true });
      for (let i = 0; i < 4; i++) {
        const k = ((t * 1.4) + i / 4) % 1;
        g.circle(nx, ny + k * L, 7, { fill: S.col.water });
      }
    });
  }

  // float with its arm
  g.at({ x: fx, y: fy, id: "float" }, g => {
    g.line([[ax[0] - fx, ax[1] - fy], [0, 0]], { w: 12, color: S.col.arm, soft: true });
    g.circle(0, 0, r, { fill: S.col.float });
  });
}
