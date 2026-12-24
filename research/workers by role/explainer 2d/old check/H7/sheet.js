// Shared sheet: geometry and state. Only assigns to S.
// Coordinates: x right, y DOWN. Everything sits above y 1370.

S.geo = {
  ground: { y: 1340 },
  // Tank: open box, floor at y1. Water surface uses the same top/bottom as level().
  tank: { x0: 330, y0: 170, x1: 700, y1: 470 },
  // Bowl: outline with rim at top 560 and floor at bottom 1060.
  bowl: [[330, 560], [370, 1000], [460, 1060], [600, 1060], [690, 1000], [730, 560]],
  // Bent pipe (trap): starts inside the bowl, width 70.
  pipe: { w: 70, points: [[560, 1030], [560, 1150], [640, 1200], [740, 1200], [800, 1140], [800, 1000]] },
  // Handle: pivot on the tank wall, arm end outside.
  handle: { pivot: [700, 440], end: [800, 440] },
  // Chain: top on the handle arm, bottom on the top edge of the flap.
  chain: { top: [712, 440], bottom: [520, 450] },
  // Flap: closed, it sits on the tank floor (floor y 470, flap bottom 470).
  flap: { x: 520, y: 460, w: 120, h: 20 },
  // Float: ball, its middle is placed on the water surface by floatY.
  float: { x: 640, r: 26 },
  // Tap: at the inner top of the tank's left wall. Tap flow starts here.
  tap: { x: 360, y: 190 },
  // Person: stands beside the toilet on the right, feet on the ground.
  person: { x: 900, feet: 1340 },
};

S.col = {
  water: "#2f9fe0",          // one blue for all water
  tank: "#dfe7ee",
  bowl: "#f4f7f9",
  pipe: "#b9c2c9",
  handle: "#5c6670",
  chain: "#8a949c",
  flap: "#e05a4f",
  float: "#f2c94c",
  tap: "#b8c0c6",
  ground: "#7cc36a",
  shirt: "#e8604c",
};

// State functions. Each takes the video second t. Every value is smooth.
// Tank: full (0.85) at rest, drains to 0.15 during line 3, refills during line 6-7.
S.tankK = t => 0.85 - 0.7 * ease(t, 6.0, 8.4) + 0.7 * ease(t, 14.0, 19.2);

// Bowl: rest 0.8, rises while the tank drains, is emptied through the pipe, refills at the end.
S.bowlK = t => 0.8 + 0.15 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9) + 0.8 * ease(t, 15.5, 19.5);

// Pipe: fills and goes over the top, then empties as the bowl is pulled away.
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.0, 13.9));

// Flap: goes up with the chain during line 2, closes again in line 6.
S.flapUp = t => ease(t, 3.6, 4.4) - ease(t, 14.3, 15.2);

// Handle: pushed during line 2, returns to rest after the flush.
S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 5.8, 6.4);

// Tap: open from 14.0 until it closes at 19.0-19.5.
S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

// Float: the y of the tank water surface, computed exactly as level() does it.
// level() surface y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
