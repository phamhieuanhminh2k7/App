const sm = (t, a, b) => {
  if (t <= a) return 0;
  if (t >= b) return 1;
  const u = (t - a) / (b - a);
  return u * u * (3 - 2 * u);
};

// Owner's note: a full tank's water top is halfway down from the rim (y 500) to the floor (y 840).
// Surface y = 854 - k * 368, so k = 0.5 gives y 670, halfway.
S.geo.tankFull = 0.5;

S.tankK = t => {
  const span = S.geo.tankFull - S.geo.tankLow;
  return S.geo.tankFull - span * sm(t, 6.0, 8.4) + span * sm(t, 17.2, 19.6);
};

S.bowlK = t => {
  const rest = S.geo.bowlRest, high = S.geo.bowlHigh, low = S.geo.bowlLow;
  return rest + (high - rest) * sm(t, 6.0, 8.4) - (high - low) * sm(t, 11.8, 13.9);
};

S.pipeK = t => {
  return S.geo.pipeRest + 0.45 * sm(t, 8.8, 11.4) - 0.6 * sm(t, 11.8, 13.9);
};

S.flapUp = t => sm(t, 3.4, 4.6) - sm(t, 13.9, 14.5);

S.handleTurn = t => sm(t, 3.0, 3.8) - sm(t, 5.2, 5.8);

S.tapOpen = t => sm(t, 14.0, 14.3) - sm(t, 19.2, 19.6);

S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
