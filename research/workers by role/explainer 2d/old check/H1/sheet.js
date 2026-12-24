```js
// Shared sheet: geometry, colours, and when each state happens. Units: px, y DOWN.
const c01 = v => Math.min(1, Math.max(0, v));

S.geo = {
  tank: { x0: 260, y0: 360, x1: 720, y1: 700 },   // open box; y1 is the tank floor
  bowl: [[330, 880], [670, 880], [640, 1000], [600, 1150], [520, 1200], [470, 1200], [400, 1150], [360, 1000]],
  pipe: { points: [[560, 1190], [560, 1290], [700, 1290], [700, 1000], [850, 1000], [850, 1300]], w: 60 },  // starts at the bowl outlet; crest at y 1000
  handle: { pivot: [740, 430], end: [830, 400] },  // end = the arm end on the outside of the tank
  chain: { from: [830, 400], to: [490, 691] },     // from the handle arm end to the top of the flap
  flap: { x: 490, y: 700, w: 120, h: 18 },        // closed, it sits on the tank floor (y 700)
  float: { x: 360, r: 26 },                        // the float ball's x and radius
  tap: { x: 260, y: 380 },                         // on the tank's left wall
  person: { x: 930 },                              // beside the toilet, facing the handle
  ground: 1340                                     // nothing above 1370 is hidden by subtitles
};

S.col = {
  water: "#2f9be0",   // the ONE blue for all water: tank, bowl, pipe, tap stream
  sky: "#8cc6ea", ground: "#7cc36a",
  tank: "#e9eef2", bowl: "#f7fbff", pipe: "#b9c4cc",
  handle: "#7d8790", chain: "#5c6670", flap: "#3d3d3d",
  float: "#f2c14e", tap: "#a8b2ba",
  shirt: "#e8604c", skin: "#f1c7a0", hair: "#3b2a20",
  text: "#222222"
};

// Tank: full, drains 6.0-8.4 to 0.4, refills 14.3-19.6 to 0.95
S.tankK = t => c01(1 - 0.6 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.6));

// Bowl: 0.5, rises to 0.85 with the tank water (6.0-8.4), empties 11.8-13.9 to 0.1
S.bowlK = t => c01(0.5 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9));

// Pipe: fills 8.8-11.4, drains 11.8-13.9
S.pipeK = t => c01(ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9));

// Flap: goes up 3.0-4.2, stays up during the flush, closes 13.6-14.9
S.flapUp = t => c01(ease(t, 3.0, 4.2) * (1 - ease(t, 13.6, 14.9)));

// Handle: pushed 3.0-3.8, held, released 13.4-14.2 (with the flap closing)
S.handleTurn = t => c01(ease(t, 3.0, 3.8) * (1 - ease(t, 13.4, 14.2)));

// Tap: opens 14.0-14.4, closes 19.2-19.6
S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 19.2, 19.6));

// Float ball centre = the tank water surface, computed exactly as level() does
// (top = tank y0, bottom = tank y1, surface = bottom + 14 - k * (bottom - top + 28)).
S.floatY = t => {
  const k = S.tankK(t), T = S.geo.tank;
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};
