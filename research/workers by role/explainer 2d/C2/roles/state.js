S.tankK = t => S.geo.tankFull - (S.geo.tankFull - S.geo.tankLow) * (ease(t, 14.3, 16.8) - lin(t, 17.2, 19.6));

S.bowlK = t => S.geo.bowlFull
  + (0.82 - S.geo.bowlFull) * ease(t, 6.0, 8.4)
  - (0.82 - S.geo.bowlLow) * ease(t, 11.8, 13.9);

S.pipeK = t => S.geo.pipeRest
  + (0.62 - S.geo.pipeRest) * (ease(t, 8.8, 11.4) - ease(t, 13.9, 15.5));

S.flapUp = t => ease(t, 3.8, 5.2) * (1 - ease(t, 13.9, 14.4));

S.handleTurn = t => ease(t, 3.0, 4.0) * (1 - ease(t, 13.8, 14.3));

S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

S.floatY = t => S.surfaceY(S.geo.tankPts, S.tankK(t));
