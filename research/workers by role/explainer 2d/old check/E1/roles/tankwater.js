function draw(g, t) {
  const top = S.surfY(t);
  g.at({ id: "tankwater" }, g => {
    g.shape([[440, top], [900, top], [900, 880], [440, 880]], { fill: S.col.water, line: 0 });
  });
}
