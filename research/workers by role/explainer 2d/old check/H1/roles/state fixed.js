// State: what happens when. Every function takes a second t and returns a value in 0..1 (floatY returns y in px).
// Timings follow the narrator's lines 1 to 7.

// Tank level as level() reads it: 0.5 = full. The surface of a full tank is then
// halfway down from the rim (y 530) instead of above it.
S.tankK = t => 0.5 * c01(1 - 0.6 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.6));

S.bowlK = t => c01(0.5 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9));

S.pipeK = t => c01(ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9));

S.flapUp = t => c01(ease(t, 3.0, 4.2) * (1 - ease(t, 13.6, 14.9)));

S.handleTurn = t => c01(ease(t, 3.0, 3.8) * (1 - ease(t, 13.4, 14.2)));

S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 19.2, 19.6));

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = tank y0 and bottom = tank y1.
S.floatY = t => {
  const k = S.tankK(t), T = S.geo.tank;
  const top = T.y0, bottom = T.y1;
  return bottom + 14 - k * (bottom - top + 28);
};
