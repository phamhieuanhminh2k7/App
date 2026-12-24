function draw(g, t) {
  // Tank water: the tank is an open box, so its glass shape follows the tank walls.
  const tankShape = [[330, 170], [330, 470], [700, 470], [700, 170]];
  g.at({ id: "tankwater" }, g => {
    level(g, tankShape, { k: S.tankK(t), color: S.col.water });
  });

  // Bowl water: fills the bowl outline, drains through the pipe.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  // Pipe water: starts inside the bowl, climbs the trap, empties as it is pulled away.
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.points, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  // Tap flow: timing comes from S.tapOpen; the colour matches the tank water as it is shown.
  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0.01) {
    const shownWater = tint(S.col.water, "#ffffff", 0.4);
    g.at({ id: "tapflow" }, g => {
      const top = [S.geo.tap.x, S.geo.tap.y + 10];
      const bottom = [S.geo.tap.x, S.floatY(t) + 6];
      stream(g, [top, bottom], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9 * open, { fill: shownWater, line: 0 })
      });
    });
  }
}
