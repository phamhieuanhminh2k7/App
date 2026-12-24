S.tankK = t => 0.75 - 0.65 * ease(t, 6.0, 8.4) + 0.10 * ease(t, 14.3, 16.8) + 0.55 * ease(t, 17.2, 19.6);

S.bowlK = t => 0.45 + 0.50 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9) + 0.55 * ease(t, 15.0, 19.6);

S.pipeK = t => (0.36 + 0.44 * ease(t, 8.8, 11.4)) * (1 - ease(t, 12.4, 14.2)) + 0.36 * ease(t, 15.0, 19.6);

S.flapUp = t => ease(t, 3.0, 5.6) * (1 - ease(t, 13.6, 14.2));

S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.0, 5.6));

S.tapOpen = t => ease(t, 14.0, 14.3) * (1 - ease(t, 19.2, 19.6));

S.floatY = t => S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);
