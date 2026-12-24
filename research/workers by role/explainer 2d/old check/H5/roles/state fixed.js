// Owner's note: a full tank's water top sits halfway down from the rim (y0 = 380) to the floor (y1 = 740),
// i.e. y = 560. level() puts the surface at bottom + 14 - k * (bottom - top + 28) = 754 - 388k,
// so the fullest fill level is k = 0.5. FULL scales every tank fill value to that maximum.
const FULL = 0.5;

S.tankK = t => FULL * Math.max(0, Math.min(1, 1 - 0.8 * ease(t, 6.0, 14.3) + 0.75 * ease(t, 14.3, 19.6)));

S.bowlK = t => Math.max(0, Math.min(1, 0.6 + 0.25 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9)));

S.pipeK = t => Math.max(0, Math.min(1, ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9)));

S.flapUp = t => Math.max(0, Math.min(1, ease(t, 3.0, 5.0) - ease(t, 13.0, 14.2)));

S.handleTurn = t => Math.max(0, Math.min(1, ease(t, 3.0, 4.2) - ease(t, 5.6, 6.8)));

S.tapOpen = t => Math.max(0, Math.min(1, ease(t, 14.0, 14.4) - ease(t, 18.9, 19.6)));

S.floatY = t => {
  const ys = S.geo.tankPts.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};
