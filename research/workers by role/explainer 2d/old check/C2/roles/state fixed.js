// STATE: what happens when. Each function returns a value for second t.

// Owner's note: a full tank's water top stands halfway down from the rim (y0) to the floor (y1).
// Surface y = y1 + 14 - k*(y1 - y0 + 28) = 660  ->  k = (834 - 660) / 348 = 0.5
S.geo.tankFull = 0.5;

// Tank: full until 6.0, drains to low by 8.4, stays low, refills 14.0 to 19.6.
S.tankK = t =>
  S.geo.tankFull
  - (S.geo.tankFull - S.geo.tankLow) * ease(t, 6.0, 8.4)
  + (S.geo.tankFull - S.geo.tankLow) * ease(t, 14.0, 19.6);

// Bowl: rests, rises 6.0 to 8.4 as the tank pours, drains 11.8 to 13.9 through the trap.
S.bowlK = t =>
  S.geo.bowlRest
  + (S.geo.bowlHigh - S.geo.bowlRest) * ease(t, 6.0, 8.4)
  - (S.geo.bowlHigh - S.geo.bowlLow) * ease(t, 11.8, 13.9);

// Pipe: fills 8.8 to 10.6 to the crest, flows over it, empties back to rest by 13.9.
S.pipeK = t =>
  S.geo.pipeRest
  + (S.geo.pipeCrest - S.geo.pipeRest) * ease(t, 8.8, 10.6)
  - (S.geo.pipeCrest - S.geo.pipeRest) * ease(t, 12.0, 13.9);

// Flap: lifted 3.0 to 4.6 by the chain, closed again 14.3 to 16.0.
S.flapUp = t =>
  ease(t, 3.0, 4.6) - ease(t, 14.3, 16.0);

// Handle: pushed 3.0 to 4.2, released back to rest by 5.6.
S.handleTurn = t =>
  ease(t, 3.0, 4.2) - ease(t, 5.0, 5.6);

// Tap: opens 14.0 to 14.3, closes 17.2 to 17.6 when the float rises.
S.tapOpen = t =>
  ease(t, 14.0, 14.3) - ease(t, 17.2, 17.6);

// Float: rides on the tank water surface, computed exactly as level() does
// (surface y = bottom + 14 - k * (bottom - top + 28)).
S.floatY = t =>
  S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);
