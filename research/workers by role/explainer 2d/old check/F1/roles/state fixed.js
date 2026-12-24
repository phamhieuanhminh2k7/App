// STATE: what happens when (narrator's seconds)
// Full tank = 0.5 on the level() scale, so its water top sits halfway down from the rim (y 530).

S.tankK = t => 0.5 - 0.325 * ease(t, 6.0, 8.4) + 0.275 * ease(t, 14.3, 19.2);

S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.2, 13.9));

S.flapUp = t => ease(t, 3.6, 4.4) * (1 - ease(t, 14.2, 15.6));

S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.4, 6.4));

S.tapOpen = t => ease(t, 14.0, 14.6) * (1 - ease(t, 19.0, 19.6));

// float centre sits ON the tank water surface, same formula as level()
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
