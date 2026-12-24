function draw(g, t) {
  const bowlPts = S.geo.bowl;
  const pipeGeo = S.geo.pipe;
  const tankBox = [[340, 400], [740, 400], [740, 680], [340, 680]];

  // Water in the tank: rises and falls with S.tankK, same surface the float rides on.
  g.at({ id: "tankwater" }, g => {
    level(g, tankBox, { k: S.tankK(t), color: S.col.water, glass: S.col.glass });
  });

  // Water in the bowl: rises 6.0-8.4, empties 11.8-13.9.
  g.at({ id: "bowlwater" }, g => {
    level(g, bowlPts, { k: S.bowlK(t), color: S.col.water, glass: S.col.glass });
  });

  // Water in the bent pipe: fills 8.8-11.4, drains 11.8-13.9.
  g.at({ id: "pipewater" }, g => {
    pipe(g, pipeGeo.points, {
      w: pipeGeo.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  // Stream from the tap: only while the tap is open (not before 14.0, gone before 19.9).
  // Colour matched to the rendered tank water, rgb(137,197,236) = #89c5ec.
  if (t >= 14.0 && t <= 19.9) {
    g.at({ id: "tapflow" }, g => {
      const k = S.tapOpen(t);
      const surY = S.floatY(t);
      stream(g, [[350, 372], [350, surY]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, kk) => {
          g.circle(0, 0, 9 * k + 1, { fill: "#89c5ec", line: 0 });
        }
      });
    });
  }
}
