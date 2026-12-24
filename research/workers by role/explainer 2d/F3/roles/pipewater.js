function draw(g, t) {
  const k = S.pipeK(t);
  g.at({ id: "pipewater" }, g => {
    if (k <= 0.001) return;
    g.inside(c => c.rect(560, 840, 350, 250), g => {
      pipe(g, S.geo.pipe.points, {
        w: S.geo.pipe.w,
        full: k,
        moved: t * 200,
        color: S.col.water,
        line: 0
      });
    });
  });
}
