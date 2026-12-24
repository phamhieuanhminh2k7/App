function draw(g, t) {
  const T = S.geo.tank;
  const tankPts = [[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]];

  g.at({ id: "tankwater" }, g => {
    level(g, tankPts, { k: S.tankK(t), color: S.col.water });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.points, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  const open = S.tapOpen(t);
  if (open > 0) {
    const x = 290, top = 384, bottom = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[x, top], [x, bottom]], { w: 14 * open, color: S.col.water, soft: true });
    });
  }
}
