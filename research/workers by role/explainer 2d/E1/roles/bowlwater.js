function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
    if (t >= 6.0 && t < 8.6) {
      const k = ease(t, 6.0, 7.0);
      g.line([[492, 925], [485, 945]], { w: 44, color: S.col.water, soft: true, draw: k });
    }
  });
}
