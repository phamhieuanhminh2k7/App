function draw(g, t) {
  // HANDLE: one rigid lever through the right tank wall, turning about its pivot
  const hk = S.handleTurn(t);
  const hA = S.armEnd(hk);
  const hO = S.outEnd(hk);
  const hP = S.geo.handle.pivot;
  g.at({ id: "handle" }, g => {
    g.line([hA, hP, hO], { w: 16, color: S.col.metal });
    g.circle(hP[0], hP[1], 16, { fill: S.col.metalDark });
  });

  // CHAIN: from the handle's arm end to the flap tip, hanging with a small sag
  const fk = S.flapUp(t);
  const hinge = S.geo.flap.hinge;
  const tipK = S.flapTip(fk);
  const A = hA;
  const B = tipK;
  const sag = 10;
  const M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 2 * sag];
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const u = i / 8;
    const x = (1 - u) * (1 - u) * A[0] + 2 * (1 - u) * u * M[0] + u * u * B[0];
    const y = (1 - u) * (1 - u) * A[1] + 2 * (1 - u) * u * M[1] + u * u * B[1];
    chainPts.push([x, y]);
  }
  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 7, color: S.col.chain });
    chainPts.forEach(p => g.circle(p[0], p[1], 6, { fill: S.col.chain }));
  });

  // FLAP: a lid from its hinge to its tip, lying on the tank floor at rest
  g.at({ id: "flap" }, g => {
    g.line([hinge, tipK], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(hinge[0], hinge[1], 9, { fill: S.col.metalDark });
  });

  // FLOAT: rides on the tank water surface, with its arm up to the tap
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  g.at({ id: "float" }, g => {
    g.line([S.geo.floatArm, [fx, fy]], { w: 8, color: S.col.metal });
    g.circle(fx, fy, fr, { fill: S.col.float });
  });

  // TAP: metal tap body on the left tank wall, with a small lever that lifts when it opens
  const tapOpen = S.tapOpen(t);
  const tapX = S.geo.tap.x;
  const tapY = S.geo.tap.y;
  const wallX = S.geo.tap.wallX;
  const leverPivot = [195, 566];
  const leverTip = S.rot([195, 540], leverPivot, -tapOpen * 40);
  g.at({ id: "tap" }, g => {
    g.line([[wallX, tapY], [tapX, tapY]], { w: 20, color: S.col.metal });
    g.circle(leverPivot[0], leverPivot[1], 7, { fill: S.col.metalDark });
    g.line([leverPivot, leverTip], { w: 8, color: S.col.metalDark });
  });
}
