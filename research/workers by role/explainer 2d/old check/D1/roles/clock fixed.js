(() => {
  const G = S.geo;

  // Piecewise smooth track: keys are [second, value]. Holds the first value before
  // the first key and the last value after the last key.
  const track = (t, keys) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      const [b, vb] = keys[i];
      if (t <= b) {
        const [a, va] = keys[i - 1];
        const k = b > a ? (t - a) / (b - a) : 1;
        const s = k * k * (3 - 2 * k);
        return va + (vb - va) * s;
      }
    }
    return keys[keys.length - 1][1];
  };
  const clamp01 = v => Math.max(0, Math.min(1, v));

  // hand on the handle: 0 away, 1 on the tip
  S.reach = t => clamp01(track(t, [
    [0, 0], [2.6, 0], [3.0, 1], [14.6, 1], [15.0, 0]
  ]));

  // handle pushed: 0 rest, 1 pushed; only moves while S.reach is 1
  S.handleTurn = t => clamp01(track(t, [
    [0, 0], [3.0, 0], [4.4, 1], [13.6, 1], [14.1, 0]
  ]));

  // flap linked 1:1 to the handle turn (P.linkUp = turn)
  S.flapUp = t => S.handleTurn(t);

  // tank: full and quiet, drains 6.0-8.4, low at the tap opening, refills 17.2-19.6
  // full = 0.50: the water top sits halfway between the rim (486) and the floor (872), y 679
  S.tankK = t => clamp01(track(t, [
    [0, 0.50], [6.0, 0.50], [8.4, 0.40], [14.3, 0.40],
    [16.8, 0.10], [17.2, 0.10], [19.6, 0.50]
  ]));

  // bowl: rest, rises 6.0-8.4, falls 11.8-13.9, refills after the flap closes
  S.bowlK = t => clamp01(track(t, [
    [0, 0.46], [6.0, 0.46], [8.4, 0.72], [11.8, 0.72],
    [13.9, 0.12], [14.4, 0.12], [17.0, 0.46]
  ]));

  // pipe: rest, fills 8.8-11.4 to full, drains 11.8-13.9, refills to rest
  S.pipeK = t => clamp01(track(t, [
    [0, 0.30], [8.8, 0.30], [11.4, 1], [11.8, 1],
    [13.9, 0.15], [14.4, 0.15], [17.0, 0.30]
  ]));

  // tap open only from 14.0, closed again by 19.6 (tapflow gone before 19.9)
  S.tapOpen = t => clamp01(track(t, [
    [0, 0], [14.0, 0], [14.4, 1], [19.2, 1], [19.6, 0]
  ]));

  // float rides on the tank water surface, same formula as level()
  S.floatY = t => S.surfaceY(G.tankPoly, S.tankK(t));
})();
