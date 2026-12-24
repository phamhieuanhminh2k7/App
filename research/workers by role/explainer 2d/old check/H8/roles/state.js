// State: what happens when. Each function takes the narrator's second t.
// Uses ease(t, a, b) from the kit, as in the shared sheet: 0 before a, 1 after b.

// ---- state (what happens when) ----
// Tank drains 6.0-8.4 to 0.3, refills 14.3-19.6.
S.tankK = t => 1 - 0.7 * ease(t, 6.0, 8.4) + 0.6 * ease(t, 14.3, 19.6);

// Bowl rises 6.0-8.4, empties 11.8-13.9.
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9);

// Pipe holds water at rest, fills 8.8-11.4, drains 11.8-13.9.
S.pipeK = t => 0.4 + 0.6 * ease(t, 8.8, 11.4) - 1.0 * ease(t, 11.8, 13.9);

// Handle pushed down 3.0-3.8, released 5.4-6.2.
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 5.4, 6.2);

// Flap opens 3.6-4.6, closes 13.6-14.2.
S.flapUp = t => ease(t, 3.6, 4.6) - ease(t, 13.6, 14.2);

// Tap open 14.0-14.3 through 19.4-19.6.
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.4, 19.6);

// Float centre sits on the tank water surface, same formula as level():
// y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

// ---- geo (needed by floatY) ----
S.geo = {
  ground: 1290,
  tank: { x0: 340, y0: 400, x1: 740, y1: 680 },
  bowl: [[300, 800], [330, 1010], [390, 1090], [510, 1120],
         [630, 1090], [690, 1010], [720, 800]],
  pipe: {
    w: 70,
    points: [[500, 1100], [500, 1220], [820, 1220], [820, 980]]
  },
  handle: { pivot: [770, 420], end: [880, 420] },
  chain: { from: [800, 420], to: [560, 660] },
  flap: { x: 560, y: 670, w: 150, h: 20 },
  float: { x: 600, r: 34 },
  tap: { x: 350, y: 360 },
  person: { x: 930 },
};
