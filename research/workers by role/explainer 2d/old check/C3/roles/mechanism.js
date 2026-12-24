function draw(g, t) {
  const pi = Math.PI / 180;
  const H = S.geo.handle, F = S.geo.flap, C = S.geo.chain, FL = S.geo.float, TP = S.geo.tap, TK = S.geo.tank;

  // Handle: inner arm end (goes up) and outer knob (goes down)
  const ha = S.handleTurn(t) * H.maxDeg * pi;
  const piv = H.pivot;
  const inner = [piv[0] - H.armLen * Math.cos(ha), piv[1] - H.armLen * Math.sin(ha)];
  const knob = [piv[0] + H.knobLen * Math.cos(ha), piv[1] + H.knobLen * Math.sin(ha)];

  // Flap: free tip from hinge
  const fa = S.flapUp(t) * F.maxDeg * pi;
  const tip = [F.hinge[0] + F.len * Math.cos(fa), F.hinge[1] - F.len * Math.sin(fa)];

  // Chain: from handle inner arm end to flap tip, sagging when slack
  const L = Math.hypot(C.closedBottom[0] - C.closedTop[0], C.closedBottom[1] - C.closedTop[1]);
  const d = Math.hypot(tip[0] - inner[0], tip[1] - inner[1]);
  const slack = Math.max(0, L - d);
  const sag = slack > 0 ? Math.sqrt(3 * d * slack / 8) : 0;
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const s = i / 8;
    chainPts.push([
      inner[0] + (tip[0] - inner[0]) * s,
      inner[1] + (tip[1] - inner[1]) * s + 4 * sag * s * (1 - s)
    ]);
  }

  // Float: centre sits on the water surface (sheet formula)
  const fy = S.floatY(t);
  const fc = [FL.x, fy];

  g.at({ id: "handle" }, g => {
    g.line([inner, piv, knob], { w: 22, color: S.col.handle });
    g.circle(piv[0], piv[1], 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 8, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([F.hinge, tip], { w: F.thick, color: S.col.flap });
  });

  // Tap body stays fixed in size: only the fixed metal spout and mount
  g.at({ id: "tap" }, g => {
    g.rect(TP.at[0] - 6, TP.at[1], 28, 24, { fill: S.col.tap, round: 6 });
    g.line([TP.at, TP.mouth], { w: 12, color: S.col.tap });
  });

  // Float with its arm: kept inside the tank interior so it never lies over the tank walls
  g.inside(c => c.rect(TK.x0, TK.y0, TK.x1 - TK.x0, TK.y1 - TK.y0), g => {
    g.at({ id: "float" }, g => {
      g.line([TP.pivot, fc], { w: 8, color: S.col.tap });
      g.circle(fc[0], fc[1], FL.r, { fill: S.col.float });
    });
  });
}
