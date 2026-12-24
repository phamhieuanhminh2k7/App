function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    const k = Math.max(0, Math.min(1, S.bowlK(t)));
    level(g, S.geo.bowl, { k: k, color: S.col.water, fill: S.col.water, line: 0 });
  });
}
