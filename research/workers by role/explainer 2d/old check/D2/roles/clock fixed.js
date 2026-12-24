// CLOCK: what happens when. Only sheet numbers (S.k, S.geo, S.pts) are used.

// Full tank level: the water top sits halfway from the rim (tank y0) to the floor (S.pts.tank.floorY).
const TANK_TOP = S.geo.tank.water[0][1], TANK_BOT = S.geo.tank.water[2][1];
const TANK_MID = (S.geo.tank.y0 + S.pts.tank.floorY) / 2;   // (620 + 920) / 2 = 770
const TANK_FULL = (TANK_BOT + 14 - TANK_MID) / (TANK_BOT - TANK_TOP + 28);   // same rule as levelY, about 0.519

// Handle: pushed 3.0-3.9 s (line 2), held through the pour and the suck, released 11.6-12.6 s.
S.handleTurn = t => ease(t, 3.0, 3.9) * (1 - ease(t, 11.6, 12.6));

// Flap: lifted by the chain as far as the chain length allows at this handle turn.
S.flapUp = t => S.pts.flapUpFor(S.handleTurn(t));

// Tank: full at rest, drains 6.0-8.4 s (line 3), refills 14.5-19.0 s (lines 6-7).
S.tankK = t => TANK_FULL
  - (TANK_FULL - S.k.tankLow) * ease(t, 6.0, 8.4)
  + (TANK_FULL - S.k.tankLow) * ease(t, 14.5, 19.0);

// Bowl: rest, rises from the pour 6.0-8.4 s, drains 11.8-13.9 s (line 5) into the pipe.
S.bowlK = t => S.k.bowlRest
  + (S.k.bowlHigh - S.k.bowlRest) * ease(t, 6.0, 8.4)
  - (S.k.bowlHigh - S.k.bowlEmpty) * ease(t, 11.8, 13.9);

// Pipe: rest, fills and climbs over the crest 8.8-11.0 s (line 4), empties 12.4-14.0 s.
S.pipeK = t => S.k.pipeRest
  + (S.k.pipeFull - S.k.pipeRest) * ease(t, 8.8, 11.0)
  - (S.k.pipeFull - S.k.pipeRest) * ease(t, 12.4, 14.0);

// Tap: opens 14.3-14.6 s as the float drops (line 6), closes 18.9-19.3 s as the float rises (line 7).
S.tapOpen = t => ease(t, 14.3, 14.6) * (1 - ease(t, 18.9, 19.3));

// Float: the ball's centre sits on the tank water surface, computed exactly as level() does.
S.floatY = t => S.geo.levelY(S.geo.tank.water, S.tankK(t));
