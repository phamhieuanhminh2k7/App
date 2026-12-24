function draw(g, t) {
  const k = S.flapUp(t);
  g.at({ x: 500, y: 632 - 70 * k, id: "flap" }, g => {
    g.rect(0, 0, 120, 14, { fill: S.col.flap, round: 7 });
  });
}
