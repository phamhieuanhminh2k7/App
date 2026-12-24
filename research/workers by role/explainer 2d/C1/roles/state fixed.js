// Tank: full at rest, drains 6.0-8.4 to low, refills 17.2-19.6.
// Owner's fix: a full tank's water top sits halfway down from the rim (y 520) to the floor (y 850),
// which is y 685. level() gives y = 864 - k * 358, so k = 0.5.
S.geo.tankFullK = 0.5;   // surface y 685

S.tankK = t => S.geo.tankFullK
  - (S.geo.tankFullK - S.geo.tankLowK) * ease(t, 6.0, 8.4)
  + (S.geo.tankFullK - S.geo.tankLowK) * ease(t, 17.2, 19.6);

// Bowl: rises 6.0-8.4 as tank water pours in, falls 11.8-13.9 as it is pulled away.
S.bowlK = t => S.geo.bowlRestK
  + (S.geo.bowlHighK - S.geo.bowlRestK) * ease(t, 6.0, 8.4)
  - (S.geo.bowlHighK - S.geo.bowlLowK) * ease(t, 11.8, 13.9);

// Pipe: from still water (pipeRest, below the crest at 0.43) it climbs steadily
// 8.8-11.4 to full. The water passes the crest about 9.3 s and spills over the top.
// Empties 11.8-13.9, still water (pipeRest) again by 19.6.
S.pipeK = t => {
  const up = clamp(lin(t, 8.8, 11.4), 0, 1);
  return S.geo.pipeRest
    + (1 - S.geo.pipeRest) * up
    - ease(t, 11.8, 13.9)
    + S.geo.pipeRest * ease(t, 16.8, 19.6);
};

// Flap: lifts 3.2-4.6, stays up, closes 14.3-16.0.
S.flapUp = t => ease(t, 3.2, 4.6) - ease(t, 14.3, 16.0);

// Handle: pushed 3.0-4.0, held while the flap is up, released 14.3-15.0.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 14.3, 15.0);

// Tap: open 14.0-14.5 until 19.0-19.6.
S.tapOpen = t => ease(t, 14.0, 14.5) - ease(t, 19.0, 19.6);

// Float: centre sits on the tank water surface, y = 864 - k * 358 (same as level() for tankPts).
S.floatY = t => (850 + 14) - S.tankK(t) * (850 - 520 + 28);
