// State timeline. Times are the narrator's seconds.

S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 5.6, 6.2);

S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.2);

S.tankK = t => {
  if (t < 6.0) return 1;
  if (t < 8.4) return mix(1, 0.3, ease(t, 6.0, 8.4));
  if (t < 14.0) return mix(0.3, 0.15, ease(t, 8.4, 14.0));
  if (t < 16.8) return mix(0.15, 0.2, ease(t, 14.0, 16.8));
  return mix(0.2, 1, ease(t, 17.2, 19.6));
};

// Water fill to pass to level(). A full tank (1) stands halfway down from
// the rim to the floor: level() puts the surface at bottom + 14 - k * (bottom - top + 28),
// so k = 0.5 gives y = 614 - 184 = 430, which is the halfway point between rim 260 and floor 600.
S.tankLevel = t => S.tankK(t) * 0.5;

S.bowlK = t => {
  if (t < 6.0) return 0.75;
  if (t < 8.4) return mix(0.75, 0.95, ease(t, 6.0, 8.4));
  if (t < 11.8) return 0.95;
  if (t < 13.9) return mix(0.95, 0.1, ease(t, 11.8, 13.9));
  return 0.1;
};

// The pipe starts empty at 8.8 and climbs steadily to full at 11.4,
// so the water visibly rises up the pipe and over the top of the bend.
S.pipeK = t => {
  if (t < 8.8) return 0;
  if (t < 11.4) return mix(0, 1, ease(t, 8.8, 11.4));
  if (t < 13.9) return 1;
  if (t < 15.0) return mix(1, 0, ease(t, 13.9, 15.0));
  return 0;
};

S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.4, 19.8);

// Same formula as level(), using the same fill that level() receives (S.tankLevel),
// so the float rides exactly on the tank water's surface.
S.floatY = t => {
  const top = S.geo.tank.y0;
  const bottom = S.geo.tank.y1;
  const k = S.tankLevel(t);
  return bottom + 14 - k * (bottom - top + 28);
};
