// Tank: full .75 (y 633) -> lowest .16 (y 838) at 6.0-8.4, back up to full at 16.9-19.4
S.tankK = t =>
  0.75
  - 0.59 * ease(t, 6.0, 8.4)
  + 0.59 * ease(t, 16.9, 19.4);

// Bowl: rest .45, fills while the tank pours (6.0-8.4), sucked empty (11.8-13.9), refilled slowly after
S.bowlK = t =>
  0.45
  + 0.35 * ease(t, 6.0, 8.4)
  - 0.65 * ease(t, 11.8, 13.9)
  + 0.15 * ease(t, 13.9, 19.6);

// Pipe: rest .2; climbs and goes over the crest (8.8-11.4) to .55; pulled full (11.8-13.9); drains back to rest .2 (14-15)
S.pipeK = t =>
  0.2
  + 0.35 * ease(t, 8.8, 11.4)
  + 0.45 * ease(t, 11.8, 13.9)
  - 0.8 * ease(t, 14.0, 15.0);

S.tapOpen = t => ease(t, 14.0, 14.4) - ease(t, 18.6, 19.0);

S.flapUp = t => ease(t, 3.4, 4.4) - ease(t, 13.8, 14.8);

S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.6, 5.4);

// Float centre rides on the tank water surface, same formula as level()
S.floatY = t =>
  S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);
