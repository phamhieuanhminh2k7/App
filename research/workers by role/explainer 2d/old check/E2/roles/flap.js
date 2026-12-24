function draw(g, t) {
  const H = S.geo.flap.hinge;
  const tip = S.flapTip(t);
  g.at({ id: "flap" }, g => {
    g.line([H, tip], { w: 18, color: S.col.flap, soft: true });
    g.circle(H[0], H[1], 11, { fill: S.col.flap });
  });
}
