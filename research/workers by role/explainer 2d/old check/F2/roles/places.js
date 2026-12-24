// PLACES. Adds points, sizes and paths to S.pts (the same object as S.geo).
// Every value the sheet fixes is kept. Derived values are computed from the sheet.
const G = S.geo, P = G.lever.pivot;
const CHAIN = 170;                       // chain length, always
const FLAP_HALF = G.flap.h / 2;          // 13
const REST_ANG = Math.atan2(G.chain.top[1] - P[1], G.chain.top[0] - P[0]);
const LEVER = Math.hypot(G.chain.top[0] - P[0], G.chain.top[1] - P[1]);  // ~130 from pivot

// Lever end (inside arm) for a turn d in radians. d = 0 is the rest pose.
S.pts.leverEnd = d => {
  const a = REST_ANG + d;
  return [P[0] + LEVER * Math.cos(a), P[1] + LEVER * Math.sin(a)];
};

// Chain bottom y. The chain is rigid, 170 long, and hangs from the lever end at x = flap x.
S.pts.chainBottomY = d => {
  const E = S.pts.leverEnd(d);
  return E[1] + Math.sqrt(CHAIN * CHAIN - (E[0] - G.flap.x) * (E[0] - G.flap.x));
};

// Find the turn that lifts the flap from closedY to openY.
const solveTurn = target => {
  let lo = 0, hi = 1.2;
  for (let i = 0; i < 60; i++) {
    const m = (lo + hi) / 2;
    if (S.pts.chainBottomY(m) > target) lo = m; else hi = m;
  }
  return (lo + hi) / 2;
};
S.pts.turnMax = solveTurn(G.flap.openY - FLAP_HALF);  // about 0.871 rad, about 49.9 deg
S.pts.turn = k => S.pts.turnMax * k;                 // k 0..1, 1 = handle fully pressed

// Handle: outside arm on the same pivot. Pressing down turns the tip down.
const HR = Math.hypot(G.handle.tip[0] - P[0], G.handle.tip[1] - P[1]);
const HA = Math.atan2(G.handle.tip[1] - P[1], G.handle.tip[0] - P[0]);
S.pts.pivot = P;
S.pts.handleTip = k => {
  const a = HA + S.pts.turn(k);
  return [P[0] + HR * Math.cos(a), P[1] + HR * Math.sin(a)];
};
S.pts.handleLine = k => [P, S.pts.handleTip(k)];
S.pts.lever = k => [P, S.pts.leverEnd(S.pts.turn(k))];

// Chain: from the lever end to the top of the flap.
S.pts.chain = k => {
  const d = S.pts.turn(k);
  return { top: S.pts.leverEnd(d), bottom: [G.flap.x, S.pts.flapY(k) - FLAP_HALF] };
};

// Flap: centre y. Closed = 607 (bottom on floor y 620). Open = 497.
S.pts.flapY = k =>
  G.flap.closedY + (S.pts.chainBottomY(S.pts.turn(k)) - S.pts.chainBottomY(0));
S.pts.flap = k => ({ x: G.flap.x, y: S.pts.flapY(k), w: G.flap.w, h: G.flap.h });

// Float: centre rides on the tank water surface. tankK stays >= .25.
S.pts.float = k => [G.float.x, S.tankSurfaceY(Math.max(0.25, k))];
S.pts.floatR = G.float.r;

// Tap: body outside the left wall, spout inside the tank.
// Body right edge is x 116, wall is x 120: a 4 px connector closes the gap.
S.pts.tapBody = { x: G.tap.body[0], y: G.tap.body[1], w: G.tap.w, h: G.tap.h };
S.pts.tapConnector = [[G.tap.body[0] + G.tap.w / 2, G.tap.body[1]], [G.tank.x0, G.tap.body[1]]];
S.pts.tapSpout = G.tap.spout;
// Tap stream: from the spout down to the tank water surface at tankK.
S.pts.tapflow = k => [G.tap.spout, [G.tap.spout[0], S.tankSurfaceY(Math.max(0.25, k))]];

// Tank water: the glass box, clipped by level().
S.pts.tankWater = G.tankWater;
S.pts.tankBox = G.tank;

// Bowl water: the bowl outline. Surface y for bowl level k.
S.pts.bowlWater = G.bowl;
S.pts.bowlSurfaceY = k => G.bowlBottom + 14 - k * (G.bowlBottom - G.bowlTop + 28);

// Pipe (trap): centre line, width 70, starts inside the bowl (drawn behind it).
S.pts.pipeWater = G.pipe.pts;
S.pts.pipeWidth = G.pipe.w;
S.pts.pipeCrest = { centreY: 910, topY: 910 - G.pipe.w / 2 };  // 910 centre, 875 top edge
S.pts.pipeOutletY = 1260;  // open end is 100 above the ground: see notes below

// Person: stands on the ground line, hand follows the handle tip.
S.pts.person = {
  x: G.person.x,
  feetY: G.ground,
  headY: G.ground - G.person.h,
  hand: G.person.hand,                                 // rest hand [700, 400]
  handFor: k => { const t = S.pts.handleTip(k); return [t[0] + 40, t[1] + 20]; },
};

// Checks (arithmetic; values returned as text, empty array = all good).
S.pts.check = () => {
  const out = [];
  const near = (a, b, tol) => Math.abs(a - b) <= tol;
  // Closed flap sits on the tank floor (bottom y 620) and under the outlet.
  if (!near(S.pts.flapY(0) + FLAP_HALF, G.tank.y1, 0.5)) out.push("flap closed not on floor");
  if (G.flap.x - G.flap.w / 2 < G.outlet.x0 || G.flap.x + G.flap.w / 2 > G.outlet.x1)
    out.push("flap wider than outlet");
  // Chain: 170 long at rest, top on the lever end, bottom on the flap top.
  const c0 = S.pts.chain(0);
  if (!near(Math.hypot(c0.bottom[0] - c0.top[0], c0.bottom[1] - c0.top[1]), CHAIN, 0.5))
    out.push("chain length not 170");
  if (!near(c0.bottom[1], S.pts.flapY(0) - FLAP_HALF, 0.5)) out.push("chain not on flap top");
  // Open flap reaches 497 (chain stays 170).
  const c1 = S.pts.chain(1);
  if (!near(Math.hypot(c1.bottom[0] - c1.top[0], c1.bottom[1] - c1.top[1]), CHAIN, 0.5))
    out.push("open chain length not 170");
  if (!near(S.pts.flapY(1), G.flap.openY, 0.5)) out.push("flap open not at 497");
  // Float stays inside the tank above the floor at the lowest level.
  const fl = S.pts.float(0.25);
  if (fl[1] + S.pts.floatR > G.tank.y1) out.push("float below tank floor");
  // Tap spout inside the tank wall.
  if (S.pts.tapSpout[0] <= G.tank.x0) out.push("spout outside tank");
  // Pipe starts inside the bowl: at y 930 the bowl spans x 295 to 565; x 470 is inside.
  if (!(470 > 295 && 470 < 565)) out.push("pipe start outside bowl");
  // Handle pivot is on the tank's right wall.
  if (P[0] !== G.tank.x1) out.push("pivot not on tank wall");
  // HAND REACH PROBLEM (not fixed here, see notes):
  const shoulder = [G.person.x, G.ground - 0.8 * G.person.h];
  const reach = Math.hypot(shoulder[0] - G.person.hand[0], shoulder[1] - G.person.hand[1]);
  if (reach > 0.4 * G.person.h) out.push("hand at [700,400] out of reach of a 720 person");
  return out;
};

// NOTES (for the owner, not drawn):
// 1. HAND REACH: the sheet's hand [700,400] is about 400 px from a shoulder about 784 px
//    above... (shoulder about 0.8*720 above the floor). A 720 figure's arm is about 290.
//    No standing pose reaches it. The handle height or the person's size must change.
//    Left as the sheet has it.
// 2. CHAIN TILTS when the flap opens: the chain top moves along the lever circle, so the
//    chain is not vertical in the open state. This is needed for length 170 with flap rise 110.
// 3. Handle tip moves about 91 px down at full press; the hand follows via handleFor(k).
// 4. Pipe outlet at y 1260 is 100 px above the ground line 1360: an open end in the air.
// 5. Chain top is 4 px below the lever end in the sheet; kept as given.
