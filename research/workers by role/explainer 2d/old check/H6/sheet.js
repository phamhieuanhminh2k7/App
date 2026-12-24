// Shared sheet. Times are the narrator's seconds. Every S.* function takes t and returns 0..1 (floatY returns a y).
S.geo = {
  ground: 1330,
  tank: { x0: 480, y0: 330, x1: 800, y1: 620 },   // open box; its floor is y1
  bowl: [[400, 900], [420, 1080], [480, 1170], [640, 1200], [760, 1170], [810, 1080], [830, 900]],
  pipe: { w: 70, points: [[690, 1180], [690, 1250], [880, 1250], [880, 1040], [960, 1040]] }, // starts inside the bowl; arch top at (880, 1040)
  handle: { pivot: [470, 540], end: [390, 610] }, // on the tank's left wall; arm end reachable by the person
  chain: [[390, 610], [610, 600]],                // from handle arm end to flap
  flap: { x: 640, y: 609, w: 130, h: 22 },        // closed: sits on the tank floor over the drain
  float: { x: 700, r: 40 },
  tap: { x: 770, y: 330 },                        // on the tank's top edge, at the wall
  person: { x: 260 },
};

S.col = {
  water: "#2a9fd8",                               // the one blue for all water
  tank: "#eef4f8", bowl: "#f7fbfd", pipe: "#b9c3cc",
  handle: "#8a94a0", chain: "#6d7782", flap: "#2b2b2b",
  float: "#f2c94c", tap: "#9aa5b1",
  ground: "#7cc36a", label: "#222222",
  shirt: "#e8604c", skin: "#f1c7a5", hair: "#3b2a20",
};

// Line 1 (0.3-2.6): full and quiet. Line 2 (3.0-5.6): push, handle turns, flap lifts.
// Line 3 (6.0-8.4): tank drains down, bowl rises. Line 4 (8.8-11.4): pipe fills over its top.
// Line 5 (11.8-13.9): bowl empties through the pipe. Line 6 (14.3-16.8): tap opens, flap closes.
// Line 7 (17.2-19.6): tank rises, float rides up, tap closes.
S.tankK = t => 1 - 0.7 * ease(t, 6.0, 8.4) + 0.65 * ease(t, 16.8, 19.6);
S.bowlK = t => 0.7 + 0.3 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9);
S.pipeK = t => 0.3 + 0.7 * ease(t, 8.8, 11.4) - 0.7 * ease(t, 11.8, 13.9);
S.handleTurn = t => ease(t, 3.0, 4.2) - ease(t, 12.5, 13.5);
S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.0);
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 19.6);

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const G = S.geo.tank;
  return G.y1 + 14 - S.tankK(t) * (G.y1 - G.y0 + 28);
};
