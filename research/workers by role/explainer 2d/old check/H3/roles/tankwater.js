function draw(g, t) {
  const T = S.geo.tank;
  const k = S.tankK(t);
  // Surface height from the same formula as the shared sheet, kept inside the tank walls.
  let sy = T.y1 + 14 - k * (T.y1 - T.y0 + 28);
  if (sy < T.y0) sy = T.y0;
  if (sy > T.y1) sy = T.y1;
  g.at({ id: "tankwater" }, g => {
    g.shape([[T.x0, sy], [T.x1, sy], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.water, line: 0 });
  });
}
