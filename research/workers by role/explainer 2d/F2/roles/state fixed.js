// State functions: what happens when (seconds), following the narrator's lines.
// Relies on K() and S.geo from the shared sheet.

// Tank: full until the push (6.0), drains fast through line 3, stays low through the flush,
// then refills from the tap in lines 6-7.
// Full = half the tank height, so the water top sits halfway down from the rim to the floor.
S.tankK = t => K(t, [[0, 0.5], [6.0, 0.5], [8.0, 0.05], [14.3, 0.05], [17.2, 0.125], [19.6, 0.375]]);

// Bowl: rises during line 3 (6.0-8.4), stays full through the pipe filling,
// then drains fast during line 5 (11.8-13.9).
S.bowlK = t => K(t, [[0, 0.5], [6.0, 0.5], [8.4, 1], [11.8, 1], [13.9, 0.1], [19.6, 0.6]]);

// Pipe: empty at rest, fills and climbs during line 4 (8.8-11.4), drains with the bowl in line 5.
S.pipeK = t => K(t, [[0, 0.2], [8.8, 0.2], [11.4, 1], [13.9, 1], [14.8, 0.2], [19.6, 0.2]]);

// Flap: closed at rest, goes fully up during line 2 (3.0-5.6), closes after the flush.
S.flapUp = t => K(t, [[0, 0], [3.0, 0], [4.2, 1], [8.4, 1], [10.0, 0]]);

// Handle: pushed during line 2 (3.0-5.6), returns to rest after the flap is up.
S.handleTurn = t => K(t, [[0, 0], [3.0, 0], [3.9, 1], [5.6, 1], [6.4, 0]]);

// Tap: opens at the drop of the float (14.0), runs through line 6, closes in line 7.
S.tapOpen = t => K(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

// Float centre = tank water surface, exactly as level() computes it for the tank rectangle.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
