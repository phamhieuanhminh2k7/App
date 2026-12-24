// Water only: tank water, bowl water, pipe water and the stream from the tap.
// All timing comes from the shared sheet (S.tankK, S.bowlK, S.pipeK, S.tapOpen, S.floatY).

function draw(g, t) {
  const tankK = S.tankK(t);
  const bowlK = S.bowlK(t);
  const pipeK = S.pipeK(t);
  const tapK = S.tapOpen(t);

  // Tank water: the rectangle of the tank (x 240-600, y 260-620).
  const tankPts = [[240, 260], [600, 260], [600, 620], [240, 620]];
  // Bowl water: the glass shape of the bowl.
  const bowlPts = [[330, 760], [510, 760], [580, 900], [540, 1010], [300, 1010], [260, 900]];
  // Pipe water: the inside of the bent pipe (70 wide, legs at x 420 and x 760, bend at y 1140).
  const tubePts = [[385, 1000], [455, 1000], [455, 1105], [725, 1105], [725, 1000], [795, 1000], [795, 1175], [385, 1175]];

  g.at({ id: "tankwater" }, g => {
    level(g, tankPts, { k: tankK, color: S.col.water });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, bowlPts, { k: bowlK, color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    level(g, tubePts, { k: pipeK, color: S.col.water });
  });

  // Tap stream: from the spout tip (tap at x 600, y 430, spout points left) down to the tank water surface.
  if (t >= 14.0 && t < 19.9 && tapK > 0.01) {
    // Surface of the tank water, the same value level() uses for the tank rectangle.
    const sy = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[570, 444], [570, sy]], { w: 14, color: S.col.water, soft: true, draw: tapK });
    });
  }
}
