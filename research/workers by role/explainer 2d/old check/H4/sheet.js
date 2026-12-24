// SHARED SHEET. Seconds are the narrator's. Geometry in 1080x1920, y DOWN.
S.geo = {
  ground: 1300,
  tank: { x0: 200, y0: 240, x1: 600, y1: 600 },
  // glass for level(): top = y0, bottom = y1
  tankPts: [[200, 240], [600, 240], [600, 600], [200, 600]],
  bowl: [[240, 700], [560, 700], [560, 800], [540, 920], [460, 990], [340, 990], [260, 920], [240, 800]],
  // bowl glass for level(): top = 700, bottom = 990
  bowlTop: 700,
  bowlBottom: 990,
  // pipe centre line starts inside the bowl; w = width
  pipe: { w: 70, pts: [[400, 940], [400, 1110], [240, 1200], [140, 1110], [140, 1260]] },
  handle: { pivot: [600, 330], end: [680, 330] },
  chain: { top: [680, 330], bottom: [400, 576] }, // top on handle arm end, bottom on flap top
  flap: { x: 400, y: 588, w: 160, h: 24 },        // closed: sits on the tank floor (y 600)
  float: { x: 540, r: 34 },
  tap: { x: 200, y: 290 },                        // on the tank's left wall
  person: { x: 780, h: 720 },
};

S.col = {
  water: "#3a9be0",                               // ALL water, one blue
  ground: "#7cc36a",
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#b9c4cc",
  handle: "#6b7b88",
  chain: "#7d8a95",
  flap: "#c94a4a",
  float: "#f2b134",
  tap: "#9aa6b0",
  person: "#e8604c",
  label: "#2b2f36",
};

// Handle pushed 3.0-3.8, back at rest 4.8-5.6
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

// Flap lifts with the chain 3.6-4.8, closes again 13.2-14.4
S.flapUp = t => ease(t, 3.6, 4.8) - ease(t, 13.2, 14.4);

// Tank: full, drains into bowl 6.0-8.4, slight rise from tap, refills 17.2-19.6
S.tankK = t => 1 - 0.55 * ease(t, 6.0, 8.4) + 0.05 * ease(t, 14.3, 16.8) + 0.45 * ease(t, 17.2, 19.6);

// Bowl: full, rises 6.0-8.4, drained 11.8-13.9
S.bowlK = t => 0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4, emptied 12.0-13.9
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 12.0, 13.9);

// Tap: open 14.0-14.3 until 17.2, closed by 17.9
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 17.9);

// Float centre = tank water surface, same formula as level(): bottom + 14 - k * (bottom - top + 28)
S.floatY = t => {
  const g = S.geo.tank;
  const k = S.tankK(t);
  return g.y1 + 14 - k * (g.y1 - g.y0 + 28);
};
