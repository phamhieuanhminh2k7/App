function draw(g, t) {
  const h = S.geo.handle, P = h.pivot;
  // the handle's own timing comes from S.handleTurn, the shared sheet's function
  const turn = S.handleTurn(t);
  const a = h.maxDeg * turn * Math.PI / 180;
  const K = [P[0] - h.knobLen * Math.cos(a), P[1] + h.knobLen * Math.sin(a)];   // outer knob, left of the tank wall
  const A = [P[0] + h.armLen * Math.cos(a), P[1] - h.armLen * Math.sin(a)];     // inner end of the handle arm, inside the tank
  const B = S.flapTip(t);                                                       // free tip of the flap, over the hole

  // chain first (frame order: chain before handle)
  g.at({ id: "chain" }, g => {
    g.line([A, B], { w: 7, color: S.col.chain, soft: true });
    const n = 9;
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      g.circle(A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, 8, { fill: S.col.chain, line: 0 });
    }
  });

  // handle lever: knob outside the wall, pivot on the wall, arm inside the tank
  g.at({ id: "handle" }, g => {
    g.line([K, P, A], { w: 16, color: S.col.handle, soft: true });
    g.circle(P[0], P[1], 14, { fill: S.col.handle, line: 0 });
    g.circle(K[0], K[1], 16, { fill: S.col.handle, line: 0 });
  });
}
