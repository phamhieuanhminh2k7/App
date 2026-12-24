// STATE: what happens when. Times are the narrator's seconds.

// Tank: full at start, drains into the bowl 6.0-8.4, tap adds 0.025 at 14.3-16.8,
// refill 17.2-19.6 brings it back to full. Full = 0.5, so the water top sits
// halfway down from the rim (y 240) to the floor (y 600), at y 420, as level() computes it.
S.tankK = t =>
  0.5 - 0.275 * ease(t, 6.0, 8.4) + 0.025 * ease(t, 14.3, 16.8) + 0.25 * ease(t, 17.2, 19.6);

// Bowl: 0.6 at rest, rises 6.0-8.4, drained 11.8-13.9.
S.bowlK = t =>
  0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4, emptied 12.0-13.9.
S.pipeK = t =>
  ease(t, 8.8, 11.4) - ease(t, 12.0, 13.9);

// Flap: lifts with the chain 3.6-4.8, closes again 13.2-14.4.
S.flapUp = t =>
  ease(t, 3.6, 4.8) - ease(t, 13.2, 14.4);

// Handle: pushed 3.0-3.8, back at rest 4.8-5.6.
S.handleTurn = t =>
  ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

// Tap: open 14.0-14.3 until 17.2, closed by 17.9.
S.tapOpen = t =>
  ease(t, 14.0, 14.3) - ease(t, 17.2, 17.9);

// Float centre = tank water surface, computed exactly as level() does:
// y = bottom + 14 - k * (bottom - top + 28), top = tank y0, bottom = tank y1.
S.floatY = t => {
  const tank = S.geo.tank;
  const k = S.tankK(t);
  return tank.y1 + 14 - k * (tank.y1 - tank.y0 + 28);
};
