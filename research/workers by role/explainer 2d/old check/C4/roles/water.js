function draw(g, t) {
  const W = S.col.water;

  // Tank water: rises and falls with the tank level state.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the falling stream in the flush duct while the tank pours.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: W });
    const a = ease(t, 5.6, 6.2) - ease(t, 8.2, 8.8);
    if (a > 0.01) {
      stream(g, S.geo.duct.pts, {
        n: 9,
        moved: t * 200,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: W, line: 0 })
      });
    }
  });

  // Pipe water: fills over the crest, then is pulled away.
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.pts, { w: 48, full: S.pipeK(t), color: W });
  });

  // Tap stream: drawn only while the tap is open. Filled with the same level()
  // routine as the tank water, so it has exactly the same blue.
  if (S.tapOpen(t) > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const surf = 944 - S.tankK(t) * 338;
      level(g, [[123, 668], [133, 668], [133, surf], [123, surf]], { k: 1, color: W });
    });
  }
}
