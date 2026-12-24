function draw(g, t) {
  const T = S.geo.tank;
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const tap = S.geo.tap;

  // float: rides on the tank water surface (S.floatY). From 17.2 to 19.6 the water rises and the float rises with it.
  // Kept inside the tank walls, with its arm up to the tap.
  g.at({ id: "float" }, g => {
    g.inside(c => c.rect(T.x0, T.y0, T.x1 - T.x0, T.y1 - T.y0), g => {
      g.line([[fx + fr - 6, fy - 6], [tap.x - 40, tap.y + 10]], { w: 8, color: "#8a949b", soft: true });
      g.circle(fx, fy, fr, { fill: S.col.float });
    });
  });

  // tap: fixed on the tank's inner back wall
  g.at({ id: "tap" }, g => {
    g.rect(tap.x, tap.y, 80, 28, { fill: S.col.tap, round: 8 });
    g.rect(tap.x - 30, tap.y - 6, 24, 16, { fill: S.col.tap, round: 6 });
  });

  // tapflow: water from the tap, only while the tap is open
  const k = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && k > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const startY = tap.y + 16;
      const endY = startY + (fy - startY) * k;
      g.line([[tap.x, startY], [tap.x, endY]], { w: 14, color: S.col.water, soft: true });
    });
  }
}
