// Shared state. Each function takes the video second t and returns 0..1 (floatY returns a y).

S.tankK = t => 1 - 0.9 * ease(t, 6.0, 8.4) + 0.9 * ease(t, 16.8, 19.6);

S.bowlK = t => 0.6 + 0.4 * ease(t, 6.0, 8.4) - 1.0 * ease(t, 11.8, 13.9);

S.pipeK = t => 0.3 + 0.7 * ease(t, 8.8, 11.4) - 1.0 * ease(t, 11.8, 13.9);

S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.0);

S.handleTurn = t => ease(t, 3.0, 4.2) - ease(t, 12.5, 13.5);

S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 19.6);

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const G = S.geo.tank;
  return G.y1 + 14 - S.tankK(t) * (G.y1 - G.y0 + 28);
};
