// State functions: each takes the video second t and returns a smooth value.

// Tank: nearly full (0.95) at rest, drains to 0.05 exactly over line 3 (6.0-8.4),
// stays low while the float is down and the tap is open, refills exactly over line 7 (17.2-19.6).
S.tankK = t => 0.95 - 0.9 * ease(t, 6.0, 8.4) + 0.85 * ease(t, 17.2, 19.6);

// Bowl: rest 0.5, rises to full (1.0) exactly over line 3 (6.0-8.4),
// is emptied through the pipe exactly over line 5 (11.8-13.9), refills at the end.
S.bowlK = t => 0.5 + 0.5 * ease(t, 6.0, 8.4) - 0.98 * ease(t, 11.8, 13.9) + 0.95 * ease(t, 15.5, 19.5);

// Pipe: fills and climbs over the top exactly over line 4 (8.8-11.4), then empties as the bowl is pulled away.
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.0, 13.9));

// Flap: goes up with the chain during line 2, closes again in line 6.
S.flapUp = t => ease(t, 3.6, 4.4) - ease(t, 14.3, 15.2);

// Handle: pushed during line 2, returns to rest after the flush.
S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 5.8, 6.4);

// Tap: open from 14.0 until it closes at 19.0-19.5.
S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

// Float: the y of the tank water surface, computed exactly as level() does it.
// level() surface y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
