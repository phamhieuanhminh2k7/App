// SHARED SHEET. Only assigns to S. Coordinates: x right, y down.
S.geo = {
  tank: { x0: 300, y0: 360, x1: 620, y1: 690 },    // glass shape = these 4 corners
  bowl: [[300,690],[660,690],[700,820],[660,960],[560,1040],[400,1040],[300,960],[260,820]],
  pipe: { points: [[480,1000],[480,1120],[600,1120],[600,1040],[720,1040],[720,1200]], w: 70 }, // starts inside bowl, crest at y 1040
  handle: { pivot: [620,420], end: [690,395] },
  chain: { from: [690,395], to: [470,666] },       // handle end down to the top of the flap
  flap: { x: 460, y: 678, w: 190, h: 24 },         // closed: bottom sits on tank floor y1 = 690
  float: { x: 560, r: 30 },
  tap: { x: 300, y: 392 },                         // on the tank's left wall
  person: { x: 870 },
  groundY: 1230,
};

S.col = {
  water: "#3fa9e0",       // the one blue for all water
  ground: "#7cc36a",
  tank: "#f5f8fa",
  bowl: "#ffffff",
  pipe: "#dfe6ec",
  outline: "#3b4650",
  handle: "#c9ced4",
  chain: "#8a9199",
  flap: "#2f2f33",        // rubber
  float: "#f2b33d",
  tap: "#aab3bc",
  shirt: "#e8604c",
  skin: "#f1c9a5",
  hair: "#4a3323",
};

// Time functions: 0 before the given second, 1 after the end of each move.
// Tank: full, drains 6.0-8.4, low until 14.3, refills 14.3-19.6.
S.tankK = t => 0.5 - 0.46 * ease(t, 6.0, 8.4) + 0.085 * ease(t, 14.3, 16.8) + 0.375 * ease(t, 17.2, 19.6);

// Bowl: normal level, rises as tank pours 6.0-8.4, pulled down 11.8-13.9.
S.bowlK = t => 0.6 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4 (full to the crest), empties with the siphon 11.8-13.9.
S.pipeK = t => ease(t, 8.8, 11.4) - 0.8 * ease(t, 11.8, 13.9);

// Flap: up 3.2-5.4, closed again 14.0-15.8.
S.flapUp = t => ease(t, 3.2, 5.4) - ease(t, 14.0, 15.8);

// Handle: pushed 3.0-4.0, back to rest 4.8-6.0.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 4.8, 6.0);

// Tap: opens 14.0-14.6, closes 18.6-19.6.
S.tapOpen = t => ease(t, 14.0, 14.6) - ease(t, 18.6, 19.6);

// Float centre = tank water surface, same formula as level():
// surface y = bottom + 14 - k * (bottom - top + 28), top = y0, bottom = y1.
S.floatY = t => {
  const k = S.tankK(t);
  const top = S.geo.tank.y0, bottom = S.geo.tank.y1;
  return bottom + 14 - k * (bottom - top + 28);
};
