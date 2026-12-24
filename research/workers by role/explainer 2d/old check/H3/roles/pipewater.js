function draw(g, t) {
  const P = S.geo.pipe;
  const k = S.pipeK(t);
  g.at({ id: "pipewater" }, g => {
    if (k > 0.001) {
      g.line(P.points, { w: P.w - 14, color: S.col.water, line: 0, soft: false, draw: k });
    }
  });
}
