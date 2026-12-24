// Mechanism: handle, chain, flap, float (with its arm) and the metal tap.
// Positions come from the shared sheet S.geo; the timing comes from the state functions.

function handleEnd(t) {
  const P = S.geo.handle.pivot;
  const A0 = S.geo.handle.armEnd;
  const th = S.handleTurn(t) * 35 * Math.PI / 180;
  const dx = A0.x - P.x;
  const dy = A0.y - P.y;
  return [
    P.x + dx * Math.cos(th) - dy * Math.sin(th),
    P.y + dx * Math.sin(th) + dy * Math.cos(th)
  ];
}

function flapCentreY(t) {
  return S.geo.flap.y - S.flapUp(t) * 70;
}

function flapTopPoint(t) {
  const c = S.geo.chain.to;
  return [c.x, flapCentreY(t) - 12];
}

function draw(g, t) {
  const P = S.geo.handle.pivot;
  const E = handleEnd(t);
  const F = flapTopPoint(t);

  // Handle: lever pivoting on the tank's outer right wall.
  g.at({ id: "handle" }, g => {
    g.line([[P.x, P.y], E], { w: 18, color: S.col.handle });
    g.circle(P.x, P.y, 16, { fill: S.col.handle });
    g.circle(E[0], E[1], 13, { fill: S.col.handle });
  });

  // Chain: from the handle's arm end down to the top of the flap.
  g.at({ id: "chain" }, g => {
    const A = E;
    const B = F;
    g.line([A, B], { w: 7, color: S.col.chain });
    const n = 9;
    for (let i = 1; i < n - 1; i++) {
      const k = i / (n - 1);
      const x = A[0] + (B[0] - A[0]) * k;
      const y = A[1] + (B[1] - A[1]) * k;
      g.oval(x, y, 18, 12, { fill: i % 2 ? S.col.chain : S.col.metal });
    }
  });

  // Flap: rubber flap over the drain, sitting on the tank floor when closed.
  g.at({ id: "flap" }, g => {
    const fy = flapCentreY(t);
    g.rect(S.geo.flap.x, fy, S.geo.flap.w, S.geo.flap.h, { fill: S.col.flap, round: 10 });
  });

  // Float with its arm to the tap valve. The float rides on the tank water surface.
  g.at({ id: "float" }, g => {
    const cx = S.geo.float.x;
    const r = S.geo.float.r;
    const cy = S.floatY(t) - 20;
    g.line([[cx, cy], [620, 245]], { w: 6, color: S.col.metal });
    g.circle(cx, cy, r, { fill: S.col.float });
  });

  // Metal tap on the tank's top rim.
  g.at({ id: "tap" }, g => {
    g.rect(600, 245, 40, 30, { fill: S.col.metal, round: 8 });
    g.rect(600, 267, 16, 16, { fill: S.col.metal, round: 4 });
  });
}
