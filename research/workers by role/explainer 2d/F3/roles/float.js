function draw(g, t) {
  const F = S.geo.float;
  const TP = S.geo.tap;
  const fy = S.floatY(t);

  // float: ball on the tank water surface, arm running up to the tap
  g.at({ id: "float", x: F.x, y: fy }, g => {
    g.line([[0, 0], [TP.x - F.x, TP.y - fy]], { w: 8, color: S.col.chain });
    g.circle(0, 0, F.r, { fill: S.col.float, line: 0 });
  });

  // tap: body on the tank's left wall, spout pointing into the tank
  g.at({ id: "tap" }, g => {
    g.rect(320, TP.y, 40, 24, { fill: S.col.tap, round: 6 });
    g.line([[TP.x, TP.y], [385, TP.y]], { w: 14, color: S.col.tap });
  });

  // water stream from the tap, only while the tap is open
  if (t >= 14.0 && t < 19.9 && S.tapOpen(t) > 0.001) {
    g.at({ id: "tapflow" }, g => {
      g.line([[385, TP.y + 8], [385, fy]], { w: 10, color: S.col.water });
    });
  }
}
