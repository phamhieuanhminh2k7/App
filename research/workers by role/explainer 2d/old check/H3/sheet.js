// Shared sheet. All numbers are points, x right, y DOWN. Only assigns to S.
S.geo = {
  ground: 1330,
  tank: { x0: 220, y0: 300, x1: 640, y1: 680 },
  bowl: [[300, 880], [660, 880], [640, 1000], [590, 1100], [500, 1130], [400, 1130], [340, 1080], [310, 990]],
  pipe: { w: 70, points: [[600, 1100], [600, 1200], [760, 1200], [760, 1280]] }, // starts inside the bowl's bottom
  handle: { pivot: { x: 640, y: 420 }, end: { x: 760, y: 380 } },                // on the tank's outer right wall
  chain: { from: { x: 620, y: 420 }, to: { x: 430, y: 668 } },                   // hangs from handle lever to flap
  flap: { x: 430, y: 673, w: 150, h: 14 },                                       // closed: rests on tank floor (y 680)
  float: { x: 350, r: 36 },                                                      // rides on the tank water surface
  tap: { x: 580, y: 330 },                                                       // on the tank's inner back wall
  person: { x: 900 },
};

S.col = {
  water: "#2f8fd6",      // the one blue for ALL water
  tank: "#e4ebf0", tankWall: "#9fb3c2",
  bowl: "#f4f7f9", bowlEdge: "#c9d3da",
  pipe: "#aab6bf",
  ground: "#7cc36a",
  handle: "#4f5960", chain: "#6b7177",
  flap: "#3a3a3a",       // rubber, dark
  float: "#f2c14e",
  tap: "#c9d1d6",
  person: "#e8604c",
};

// Tank: full, drains to 0.35 into the bowl (6.0-8.4), refills to 0.95 (14.3-19.6).
S.tankK = t => 1 - 0.65 * ease(t, 6.0, 8.4) + 0.6 * ease(t, 14.3, 19.6);

// Bowl: 0.6 quiet, rises to 0.95 as tank water pours in, falls to 0.2 when pulled away.
S.bowlK = t => 0.6 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9);

// Pipe (trap): fills and climbs over its top (8.8-11.4), empties (11.8-13.9).
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9);

// Flap: lifts at 3.0-4.2, stays up while water passes, closes at 8.4-9.0.
S.flapUp = t => ease(t, 3.0, 4.2) - ease(t, 8.4, 9.0);

// Handle: pushed 3.0-4.0, springs back 5.6-6.4. Only the handle, not the flap, follows this.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 5.6, 6.4);

// Tap: open 14.0-14.3 until 19.0, closed by 19.5.
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.0, 19.5);

// Float centre = tank water surface, same formula as level():
// bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const T = S.geo.tank;
  const k = S.tankK(t);
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};
