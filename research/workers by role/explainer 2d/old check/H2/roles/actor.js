function draw(g, t) {
  // Local smooth step (0 before a, 1 after b). Defined here so this file does not depend on the state file.
  const smooth = (t, a, b) => {
    const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
    return k * k * (3 - 2 * k);
  };

  // Line 1 (0.3-2.6): the person steps in from the right and stops beside the toilet.
  // Kept inside the frame: starts at x 900 (right edge stays under 1080), ends at the sheet's x 880.
  const walkIn = smooth(t, 0.3, 2.6);
  const x = 880 + 20 * (1 - walkIn);

  // Line 2 (3.0-5.6): the arm reaches up to the handle's arm end [790, 300] and pushes it.
  const reach = Math.min(1, Math.max(0,
    smooth(t, 2.6, 3.2) - smooth(t, 5.4, 6.0)));

  // Face: calm while the toilet is full and quiet, happy when the flush is done and the tank refills.
  const mood = t < 11.8 ? "calm" : t < 17.2 ? "happy" : "proud";

  // Gesture: think while he asks (0.3-2.6), reach and push the handle (2.6-5.6),
  // rest, then cheer once the water is back (17.2 on).
  let doList = [];
  if (t < 2.6) {
    doList = [think(1, t)];
  } else if (t < 5.7) {
    doList = [point(reach, [790, 300])];
  } else if (t >= 17.2) {
    doList = [cheer(smooth(t, 17.2, 17.8), t)];
  }

  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: 1340,
      h: 960,
      turn: -1,
      shirt: "#e8604c",
      skin: "#f1c27d",
      hair: "#3a2a1f",
      style: "long",
      face: { mood: mood },
      do: doList
    });
  });
}
