// STATE: what happens when. Each function takes the second t.

S.tankK = function (t) {
  // full 0.5 until 6.0 (surface half-way down the tank, y 710); drains to 0.18 by 13.6; refills to 0.5 by 18.6
  return 0.5 - 0.32 * ease(t, 6.0, 13.6) + 0.32 * ease(t, 14.3, 18.6);
};

S.bowlK = function (t) {
  // rest 0.6; rises to 0.9 by 8.4; emptied to 0.12 by 13.9; back to 0.6 by 19.6
  return 0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.78 * ease(t, 11.8, 13.9) + 0.48 * ease(t, 17.6, 19.6);
};

S.pipeK = function (t) {
  // rest 0.25; fills to 0.9 by 11.0 (over the bend); pulled down to 0.25 by 13.9
  return 0.25 + 0.65 * ease(t, 8.8, 11.0) - 0.65 * ease(t, 11.8, 13.9);
};

S.flapUp = function (t) {
  // closed 0; lifts 3.6 to 4.4; stays up while draining; closed again 14.2 to 15.4
  return ease(t, 3.6, 4.4) - ease(t, 14.2, 15.4);
};

S.handleTurn = function (t) {
  // rest 0; pushed 3.0 to 3.6; held until 5.6; released by 6.4
  return ease(t, 3.0, 3.6) - ease(t, 5.6, 6.4);
};

S.tapOpen = function (t) {
  // closed until 14.2; open by 14.6; closes 18.4 to 18.8 when the float reaches full
  return ease(t, 14.2, 14.6) - ease(t, 18.4, 18.8);
};

S.floatY = function (t) {
  // y of the tank water surface, same as level() computes it for S.geo.tankPts
  const ys = S.geo.tankPts.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};
