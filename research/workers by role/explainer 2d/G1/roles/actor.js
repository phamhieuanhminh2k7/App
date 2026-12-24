const c01 = v => Math.max(0, Math.min(1, v));

// Tank: drains into the bowl (6.0-8.4), refills after the tap opens (16.8-19.4)
S.tankK = t => {
  const drain = ease(t, 6.0, 8.4), fill = ease(t, 16.8, 19.4);
  return c01(0.8 - 0.68 * drain + 0.68 * fill);
};

// Bowl: rises as tank water pours in (6.0-8.4), is sucked out (11.8-13.6), refills to rest (16.0-18.6)
S.bowlK = t => {
  const up = ease(t, 6.0, 8.4), down = ease(t, 11.8, 13.6), refill = ease(t, 16.0, 18.6);
  return c01(0.5 + 0.3 * up - 0.7 * down + 0.4 * refill);
};

// Pipe: water climbs over the bend (8.8-10.2), stays full, drains back to the resting trap (12.5-15.0)
S.pipeK = t => {
  const rise = ease(t, 8.8, 10.2), drain = ease(t, 12.5, 15.0);
  return c01(0.28 + 0.72 * rise - 0.72 * drain);
};

// Flap: lifts with the chain (3.6-4.6), closes again as the handle returns (13.6-14.4)
S.flapUp = t => c01(ease(t, 3.6, 4.6) - ease(t, 13.6, 14.4));

// Handle: pushed (3.0-3.8), held through the flush, released (13.6-14.2)
S.handleTurn = t => c01(ease(t, 3.0, 3.8) - ease(t, 13.6, 14.2));

// Tap: opens at 14.0-14.4, closes as the tank refills (17.6-19.2)
S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 17.6, 19.2));

// Float rides on the tank water surface, computed exactly as level() does
S.floatY = t => S.surfaceY(S.geo.tankPts, S.tankK(t));


// ===== your file (corrected) =====
function draw(g, t) {
  const P = S.geo.person;
  const k = S.handleTurn(t);

  let mood = "calm";
  if (t >= 11.8 && t < 13.9) mood = "shocked";
  else if (t >= 18.6) mood = "happy";

  // The startle pose threw the body out of the frame; keep him in his place,
  // holding the handle, and show the shock through the face only.
  const pose = (t >= 18.6)
    ? cheer(ease(t, 18.6, 19.4), t)
    : push(k, t);

  man(g, {
    id: "person",
    x: P.x,
    y: P.y,
    h: P.h,
    turn: P.turn,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "long",
    face: { mood: mood },
    do: [pose]
  });
}
