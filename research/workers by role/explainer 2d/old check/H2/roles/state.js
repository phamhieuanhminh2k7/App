// STATE: what happens when. Each function takes second t and returns a value.
// sm(t, a, b) rises smoothly from 0 at second a to 1 at second b.
const sm = (t, a, b) => {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
};
const clampK = v => Math.min(1, Math.max(0, v));

// Tank: full and quiet (0.3-6.0), pours down into the bowl (6.0-8.4),
// settles low while the float drops (14.0-16.8), refills after the tap opens (17.2-19.6).
S.tankK = function (t) {
  const v = 1
    - 0.65 * sm(t, 6.0, 8.4)
    - 0.23 * sm(t, 14.0, 16.8)
    + 0.88 * sm(t, 17.2, 19.6);
  return clampK(v);
};

// Bowl: nearly full at rest, rises to full as the tank pours (6.0-8.4),
// drains through the pipe (11.8-13.9), refills a little by the end (14.3-19.6).
S.bowlK = function (t) {
  const v = 0.8
    + 0.2 * sm(t, 6.0, 8.4)
    - 0.85 * sm(t, 11.8, 13.9)
    + 0.65 * sm(t, 14.3, 19.6);
  return clampK(v);
};

// Pipe (trap): half full at rest, climbs full and over the top (8.8-11.4),
// empties as everything is pulled away (12.0-13.9), refills to half (17.5-19.6).
S.pipeK = function (t) {
  const v = 0.5
    + 0.5 * sm(t, 8.8, 11.4)
    - 1.0 * sm(t, 12.0, 13.9)
    + 0.5 * sm(t, 17.5, 19.6);
  return clampK(v);
};

// Flap: rises as the chain pulls (3.4-4.4), stays up while the tank drains,
// closes again (14.2-16.0).
S.flapUp = function (t) {
  const v = sm(t, 3.4, 4.4) - sm(t, 14.2, 16.0);
  return clampK(v);
};

// Handle: pushed down (3.0-3.8), held (3.8-5.0), returns to rest (5.0-6.0).
S.handleTurn = function (t) {
  const v = sm(t, 3.0, 3.8) - sm(t, 5.0, 6.0);
  return clampK(v);
};

// Tap: open from 14.0 to 19.6, when the water has risen enough to close it.
S.tapOpen = function (t) {
  const v = sm(t, 14.0, 14.4) - sm(t, 19.2, 19.6);
  return clampK(v);
};

// Float: its middle rides on the tank water surface, computed exactly as level() does.
S.floatY = function (t) {
  return S.geo.surfaceY(S.tankK(t));
};
