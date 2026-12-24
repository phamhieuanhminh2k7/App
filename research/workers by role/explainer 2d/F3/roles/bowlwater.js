function draw(g, t) {
  const pts = S.geo.bowl;
  const k = S.bowlK(t);
  g.at({ id: "bowlwater" }, g => {
    level(g, pts, { k: k, color: S.col.water });
  });
}
