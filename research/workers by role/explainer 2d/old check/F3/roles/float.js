function draw(g, t) {
  const G = S.geo;
  const fx = G.float.x;
  const fy = S.floatY(t);
  const r = G.float.r;

  // The float, with its arm running to the tap's valve.
  g.at({ id: "float" }, g => {
    g.line([[G.tap.x, G.tap.y], [fx, fy]], { w: 8, color: S.col.tap, soft: true });
    g.circle(fx, fy, r, { fill: S.col.float });
  });

  // The tap, fixed on the tank's left wall, with its outlet pointing into the tank.
  g.at({ id: "tap" }, g => {
    g.rect(G.tap.x, G.tap.y, 40, 24, { fill: S.col.tap, round: 6 });
    g.rect(328, 404, 20, 12, { fill: S.col.tap, round: 4 });
  });

  // Water from the tap, only while the tap is open (14.0 to 19.9).
  if (t >= 14.0 && t < 19.9) {
    const k = S.tapOpen(t);
    if (k > 0.001) {
      g.at({ id: "tapflow" }, g => {
        g.line([[328, 412], [328, fy]], { w: 14, color: S.col.water, soft: true, draw: k });
      });
    }
  }
}
