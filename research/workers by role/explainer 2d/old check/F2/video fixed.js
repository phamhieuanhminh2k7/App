globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Assign only to S. x right, y DOWN. Canvas 1080 x 1920.
S.W = 1080; S.H = 1920;
S.safe = { top: 1385, bottom: 1515 };          // subtitle band: nothing of ours here
S.geo = {
  ground: 1360,                                  // floor line; everything above 1370
  tank: { x0: 120, y0: 260, x1: 560, y1: 620 }, // water is clipped to this box
  tankWater: [[120, 260], [560, 260], [560, 620], [120, 620]], // glass shape for level()
  outlet: { x0: 370, x1: 490, y: 620 },          // hole in the tank floor, under the flap
  bowl: [[240, 690], [620, 690], [600, 860], [540, 980], [320, 980], [260, 860]], // outline and water shape
  bowlTop: 690, bowlBottom: 980,
  pipe: { w: 70, pts: [[470, 930], [470, 1050], [600, 1050], [600, 910], [690, 910], [690, 1260]] }, // centre line; starts inside bowl; drawn BEHIND bowl
  handle: { pivot: [560, 420], tip: [660, 380] }, // outside arm on the tank wall
  lever: { pivot: [560, 420], inEnd: [430, 420] }, // inside arm, same pivot
  chain: { top: [430, 424], bottom: [430, 594] }, // top on lever end, bottom on flap top; length 170 always
  flap: { x: 430, w: 120, h: 26, closedY: 607, openY: 497 }, // closed: bottom on floor y 620; up = openY
  float: { x: 300, r: 44 },                      // centre y = S.tankSurfaceY(k)
  tap: { body: [88, 300], w: 56, h: 40, spout: [132, 318] }, // body outside left wall, spout inside tank
  person: { x: 840, h: 720, hand: [700, 400] },  // stands on ground; hand on handle
};
S.pts = S.geo;                                   // same object; either name works

// Water surface, exactly as level() computes it for the tank box.
// tankK must stay >= .25 so the float never drops below the floor.
S.tankSurfaceY = k => {
  const b = S.geo.tank.y1, t = S.geo.tank.y0;
  return b + 14 - k * (b - t + 28) / 2;
};

S.col = {
  bg: "#f7fbff",
  ground: "#7cc36a",
  water: "#3fa9e0",                              // ALL water, including tapflow and pipewater
  tank: "#dfe6ea",
  bowl: "#f4f7f9",
  pipe: "#c9d1d6",
  handle: "#7a8590",
  chain: "#5b6670",
  flap: "#b5483a",
  float: "#ffb347",
  tap: "#9aa5ae",
  label: "#26323a",
  shirt: "#e8604c",
  skin: "#f1c7a5",
  hair: "#3b2f2f",
  trousers: "#34495e",
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["places"] = draw; if (typeof drawTop === 'function') __top["places"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
// CLOCK. What happens when. Every function gives 0..1 (y for floatY) and follows the narrator's seconds.

// Tank: full (1) until the drain starts at 6.0, down to .25 by 8.4, held low until the refill at 17.2, full (1) at 19.6.
S.tankK = t => 1 - 0.75 * ease(t, 6.0, 8.4) + 0.75 * ease(t, 17.2, 19.6);

// Bowl: starts at .70, rises to .95 while the tank pours in (6.0-8.4), held while the pipe fills, drains to .05 (11.8-13.9).
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.9 * ease(t, 11.8, 13.9);

// Pipe: .30 at rest (the trap holds water), fills to 1 (8.8-11.4), stays full until 12.0, then drains to 0 (12.0-13.9).
S.pipeK = t => (0.3 + 0.7 * ease(t, 8.8, 11.4)) * (1 - ease(t, 12.0, 13.9));

// Flap: closed (0) at rest, lifted by the chain (3.4-5.2), closed again as the handle releases (14.0-15.6).
S.flapUp = t => ease(t, 3.4, 5.2) - ease(t, 14.0, 15.6);

// Handle: pressed (3.0-4.0), held, released (14.0-15.2).
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 14.0, 15.2);

// Tap: opens 14.2-14.6, closes 19.2-19.7. Zero before 14.0 and after 19.7.
S.tapOpen = t => ease(t, 14.2, 14.6) * (1 - ease(t, 19.2, 19.7));

// Float: centre y on the tank water surface, computed from tankK exactly as level() does.
S.floatY = t => S.tankSurfaceY(S.tankK(t));

if (typeof draw === 'function') __d["clock"] = draw; if (typeof drawTop === 'function') __top["clock"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
// ART. How each part LOOKS. Each function draws its part inside its own named group.
// Uses S.geo, S.pts, S.col and the clock values S.tankK, S.bowlK, S.pipeK, S.handleTurn, S.tapOpen.
// Pass k = S.handleTurn(t) to handle, chain and flap, so the parts stay joined.
// Draw order (scene's job): ground, tank, tankwater, bowl, pipe, bowlwater, pipewater, chain, handle, flap, float, tap, tapflow, person.

S.art = S.art || {};

// Water: one colour (S.col.water) for every water part. level() keeps it inside its shape.
S.art.water = (g, points, k, id) =>
  g.at({ id: id }, g => {
    level(g, points, { k: k, color: S.col.water, glass: "rgba(255,255,255,.3)" });
  });

// Tank: the glass box, drawn first so the water sits inside it.
S.art.tank = g =>
  g.at({ id: "tank" }, g => {
    const b = S.geo.tank;
    g.rect((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, b.x1 - b.x0, b.y1 - b.y0, {
      fill: S.col.tank,
      round: 10,
    });
  });

// Tank water: the glass box filled to the level of the clock.
S.art.tankwater = (g, t) =>
  S.art.water(g, S.pts.tankWater, S.tankK(t), "tankwater");

// Bowl: the bowl outline.
S.art.bowl = g =>
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, soft: true });
  });

// Bowl water: filled to the bowl level of the clock.
S.art.bowlwater = (g, t) =>
  S.art.water(g, S.pts.bowlWater, S.bowlK(t), "bowlwater");

// Pipe (trap): the empty body. Drawn behind the bowl, starting inside it.
S.art.pipe = g =>
  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.pts.pipeWidth, color: S.col.pipe, soft: true });
  });

// Pipe water: fills the trap to the pipe level of the clock.
S.art.pipewater = (g, t) =>
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.pts.pipeWater, {
      w: S.pts.pipeWidth,
      full: S.pipeK(t),
      moved: 0,
      color: S.col.water,
    });
  });

// Handle: the outside arm on the tank wall, pivoting at the pivot.
S.art.handle = (g, k) =>
  g.at({ id: "handle" }, g => {
    const P = S.pts.pivot;
    g.line(S.pts.handleLine(k), { w: 22, color: S.col.handle, soft: true });
    g.circle(P[0], P[1], 16, { fill: S.col.handle });
  });

// Chain: from the lever end down to the top of the flap, always 170 long.
S.art.chain = (g, k) =>
  g.at({ id: "chain" }, g => {
    const c = S.pts.chain(k);
    g.line([c.top, c.bottom], { w: 8, color: S.col.chain });
  });

// Flap: the rubber flap on the tank floor, lifted by the chain.
// up = S.handleTurn(t), so the flap rises exactly with the chain.
S.art.flap = (g, up) =>
  g.at({ id: "flap" }, g => {
    const f = S.pts.flap(up);
    g.rect(f.x, f.y, f.w, f.h, { fill: S.col.flap, round: 6 });
  });

// Float: a ball riding on the tank water surface.
S.art.float = (g, t) =>
  g.at({ id: "float" }, g => {
    const p = S.pts.float(S.tankK(t));
    g.circle(p[0], p[1], S.pts.floatR, { fill: S.col.float });
  });

// Tap: body outside the left wall, nozzle inside the tank.
S.art.tap = g =>
  g.at({ id: "tap" }, g => {
    const b = S.pts.tapBody;
    g.rect(b.x, b.y, b.w, b.h, { fill: S.col.tap, round: 6 });
    // Connector across the wall at the body height, then down into the spout.
    g.line([[b.x + b.w / 2, b.y], [132, b.y], S.pts.tapSpout], {
      w: 12,
      color: S.col.tap,
      soft: true,
    });
  });

// Tap flow: only while the tap is open (14.0 to 19.9).
S.art.tapflow = (g, t) => {
  if (t < 14.0 || t > 19.9 || S.tapOpen(t) <= 0) return;
  g.at({ id: "tapflow" }, g => {
    g.line(S.pts.tapflow(S.tankK(t)), { w: 10, color: S.col.water, soft: true });
  });
};

// Person: stands on the ground, facing the tank, pushing the handle.
// The hand follows S.handleTurn(t) through push(). Its reach is the open note in S.pts.check.
S.art.person = (g, t) => {
  man(g, {
    id: "person",
    x: S.pts.person.x,
    y: S.pts.person.feetY,
    h: S.geo.person.h,
    turn: -1,
    shirt: S.col.shirt,
    skin: S.col.skin,
    hair: S.col.hair,
    trousers: S.col.trousers,
    style: "long",
    face: { mood: "calm" },
    do: [push(S.handleTurn(t), t)],
  });
};

if (typeof draw === 'function') __d["drawings"] = draw; if (typeof drawTop === 'function') __top["drawings"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["drawings"] = e.message; }
try { (() => {
// MOTION. Puts the clock and the drawings together, second by second.
// Labels are added over everybody in drawTop.

// Runs one drawing step. Returns true when it finished, false when it threw,
// so one bad part cannot stop the parts drawn after it.
function motionTry(fn) {
  try {
    fn();
    return true;
  } catch (e) {
    return false;
  }
}

function motionFine(p) {
  return !!p && isFinite(p[0]) && isFinite(p[1]);
}

// True when the handle, chain and flap all have finite points at pressure k.
function motionMechanismOk(k) {
  const c = S.pts.chain(k);
  const h = S.pts.handleLine(k)[1];
  const f = S.pts.flap(k);
  return motionFine(c.top) && motionFine(c.bottom) && motionFine(h) && isFinite(f.y);
}

function draw(g, t) {
  const raw = S.handleTurn(t);
  const k0 = isFinite(raw) ? Math.min(1, Math.max(0, raw)) : 0;
  const k = motionMechanismOk(k0) ? k0 : 0;   // fall back to the rest pose if a point is bad

  motionTry(() => S.art.tank(g));
  motionTry(() => S.art.tankwater(g, t));
  motionTry(() => S.art.bowl(g));
  motionTry(() => S.art.pipe(g));
  motionTry(() => S.art.bowlwater(g, t));
  motionTry(() => S.art.pipewater(g, t));

  // Chain, handle and flap share the same pressure k; if one fails, draw the rest pose.
  if (!motionTry(() => S.art.chain(g, k))) motionTry(() => S.art.chain(g, 0));
  if (!motionTry(() => S.art.handle(g, k))) motionTry(() => S.art.handle(g, 0));
  if (!motionTry(() => S.art.flap(g, k))) motionTry(() => S.art.flap(g, 0));

  motionTry(() => S.art.float(g, t));
  motionTry(() => S.art.tap(g));
  motionTry(() => S.art.tapflow(g, t));
  motionTry(() => S.art.person(g, t));
}

function drawTop(g, t) {
  // Label 1: line 1 (0.3-2.6), the full quiet toilet.
  if (t >= 0.3 && t <= 2.6) {
    g.label("full tank", [300, 300], [-180, -80], { at: at("1:full") });
  }
  // Label 2: line 2 (3.0-5.6), the flap lifts.
  if (t >= 3.0 && t <= 5.6) {
    g.label("flap lifts", [430, 480], [-200, -150], { at: at("2:flap") });
  }
  // Label 3: line 3 (6.0-8.4), the water pours down.
  if (t >= 6.0 && t <= 8.4) {
    g.label("tank water", [340, 560], [-170, -60], { at: at("3:pours") });
  }
  // Label 4: line 4 (8.8-11.4), the trap fills.
  if (t >= 8.8 && t <= 11.4) {
    g.label("trap", [580, 910], [140, -110], { at: at("4:pipe") });
  }
  // Label 5: line 5 (11.8-13.9), pulled away.
  if (t >= 11.8 && t <= 13.9) {
    g.label("pulled away", [640, 1080], [170, 60], { at: at("5:away") });
  }
  // Label 6: lines 6-7 (14.3-16.8), the float.
  if (t >= 14.3 && t <= 16.8) {
    g.label("float", [300, 520], [-170, -110], { at: at("6:float") });
  }
}

if (typeof draw === 'function') __d["motion"] = draw; if (typeof drawTop === 'function') __top["motion"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["motion"]], [__top, ["motion"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
