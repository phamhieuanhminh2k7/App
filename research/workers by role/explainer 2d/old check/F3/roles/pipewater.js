function draw(g, t) {
  const k = S.pipeK(t);
  const P = S.geo.pipe;
  g.at({ id: "pipewater" }, g => {
    if (k > 0.001) {
      pipe(g, P.points, {
        w: P.w,
        full: k,
        moved: t * 120 * during(t, 11.4, 13.9),
        color: S.col.water
      });
    }
  });
}
