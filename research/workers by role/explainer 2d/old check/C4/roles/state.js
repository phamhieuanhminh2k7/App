// Stage timing for the flush. Every function takes a second t and returns a value on the sheet's scale.
// Motion uses ease() so each change starts and ends softly inside its narrator line.

S.tankK = t => {
  const D = S.geo.tankFull - S.geo.tankLow;
  // Tank drains during line 3 (6.0-8.4) and refills during line 7 (17.2-19.6).
  return S.geo.tankFull - D * ease(t, 6.0, 8.4) + D * ease(t, 17.2, 19.6);
};

S.bowlK = t => {
  const up = S.geo.bowlHigh - S.geo.bowlRest;
  const down = S.geo.bowlHigh - S.geo.bowlEmpty;
  // Bowl rises during line 3 (6.0-8.4), then empties during line 5 (11.8-13.9).
  return S.geo.bowlRest + up * ease(t, 6.0, 8.4) - down * ease(t, 11.8, 13.9);
};

S.pipeK = t => {
  const rise = 1 - S.geo.pipeRest;
  // Pipe fills from the bowl end during line 4 (8.8-11.4), passing over the crest,
  // then empties as the water is sucked away during line 5 (11.8-13.9).
  return S.geo.pipeRest + rise * ease(t, 8.8, 11.4) - rise * ease(t, 12.0, 13.9);
};

S.flapUp = t => ease(t, 3.2, 3.9) - ease(t, 14.2, 15.0);

S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 14.0, 14.8);

S.tapOpen = t => ease(t, 14.0, 14.4) - ease(t, 19.0, 19.5);

S.floatY = t => {
  const P = S.geo.tankPts;
  const top = Math.min(...P.map(p => p[1]));
  const bottom = Math.max(...P.map(p => p[1]));
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};
