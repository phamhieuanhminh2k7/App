(() => {
  // CLOCK: when each thing happens (seconds from the narrator's lines)
  const GEO = S.geo;

  const sm = (t, a, b) => {
    const k = Math.max(0, Math.min(1, (t - a) / (b - a)));
    return k * k * (3 - 2 * k);
  };
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

  // full tank: water top halfway down from the rim (y0) to the floor (y1)
  const halfY = (GEO.tank.y0 + GEO.tank.y1) / 2;                       // 750
  const F = (GEO.tankSurface(0) - halfY) /
            (GEO.tankSurface(0) - GEO.tankSurface(1));                 // 164 / 328 = 0.5
  const TL = GEO.tankLow;
  const BL = GEO.bowlLow, BR = GEO.bowlRest, BH = GEO.bowlHigh;
  const PR = GEO.pipeRest;

  // smallest flap lift that keeps the chain from stretching for a given handle turn
  const chainLen = dist(GEO.armEnd(0), GEO.flapTip(0));
  const minUp = turn => {
    for (let u = 0; u <= 1.0001; u += 0.005) {
      if (dist(GEO.armEnd(turn), GEO.flapTip(u)) <= chainLen) return +u.toFixed(3);
    }
    return 1;
  };

  // tank: full at rest, drains 6.0-8.4 (line 3), refills 14.3-19.6 (lines 6-7)
  S.tankK = t => F - (F - TL) * sm(t, 6.0, 8.4) + (F - TL) * sm(t, 14.3, 19.6);

  // bowl: rises as the tank pours 6.0-8.4 (line 3), drains 11.8-13.9 (line 5), refills 14.0-16.8
  S.bowlK = t =>
    BR + (BH - BR) * sm(t, 6.0, 8.4)
       - (BH - BL) * sm(t, 11.8, 13.9)
       + (BR - BL) * sm(t, 14.0, 16.8);

  // pipe: fills and climbs over the bend 8.8-11.4 (line 4), empties 11.8-13.9 (line 5), refills 14.2-16.8
  S.pipeK = t =>
    PR + (1 - PR) * sm(t, 8.8, 11.4)
       - sm(t, 11.8, 13.9)
       + PR * sm(t, 14.2, 16.8);

  // handle: pushed 3.0-3.8, held, released by 5.6 (line 2)
  S.handleTurn = t => sm(t, 3.0, 3.8) - sm(t, 4.8, 5.6);

  // flap: lifts 3.2-4.2 (line 2), stays up while the tank drains, closes 13.8-14.6 (line 6);
  // never lower than the chain needs for the current handle turn
  S.flapUp = t =>
    Math.min(1, Math.max(
      sm(t, 3.2, 4.2) - sm(t, 13.8, 14.6),
      minUp(S.handleTurn(t))
    ));

  // tap: opens 14.0-14.3 (line 6), pours until 19.0, closes by 19.6 (line 7)
  S.tapOpen = t => sm(t, 14.0, 14.3) - sm(t, 19.0, 19.6);

  // float: rides exactly on the tank water surface, computed as level() does
  S.floatY = t => GEO.tankSurface(S.tankK(t));
})();
