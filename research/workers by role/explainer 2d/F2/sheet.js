// Shared sheet: geometry, colours, and the state functions (timing in seconds).
// Keyframes are [second, value]; values move smoothly between keys and hold outside them.
const K = (t, keys) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i], [b, vb] = keys[i + 1];
    if (t <= b) {
      const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
      return va + (vb - va) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
};

S.geo = {
  ground: { y: 1260 },
  // Tank: open box, floor at y1. Water surface is computed the same way as level().
  tank: { x0: 240, y0: 260, x1: 600, y1: 620 },
  outlet: { x: 420, y: 620, w: 90 },            // hole in the tank floor
  // Bowl: glass shape, top 760, bottom 1010.
  bowl: [[330, 760], [510, 760], [580, 900], [540, 1010], [300, 1010], [260, 900]],
  // Bent pipe (trap): starts inside the bowl's bottom, bends behind it, rises at the right.
  pipe: { points: [[420, 1000], [420, 1140], [760, 1140], [760, 1000]], w: 70 },
  handle: { pivot: { x: 640, y: 330 }, end: { x: 700, y: 300 } },
  // Chain runs from the handle arm end (on the handle) down to the top of the flap.
  chain: { from: { x: 700, y: 300 }, to: { x: 420, y: 604 } },
  // Flap: sits on the tank floor over the outlet when closed; hinge at its left edge.
  flap: { x: 420, y: 612, w: 90, h: 16, hinge: { x: 376, y: 612 } },
  float: { x: 520, r: 34 },                      // rides on the tank water surface
  tap: { x: 600, y: 430, dir: -1 },              // mounted on the tank's right wall, spout points inward
  person: { x: 880, h: 720 },                    // stands beside the toilet, right side
};

S.col = {
  water: "#2f8fd8",                              // the one blue for all water
  ground: "#7cc36a",
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#b8c2c9",
  handle: "#5a6470",
  chain: "#3d4650",
  flap: "#d9534a",
  float: "#f2b33d",
  tap: "#a7b1ba",
  person: "#e8604c",
};

// How full, 0..1 (smooth between the keys).
S.tankK = t => K(t, [[0, 1], [6.0, 1], [8.4, 0.2], [14.3, 0.2], [17.2, 0.25], [19.6, 0.7]]);
S.bowlK = t => K(t, [[0, 0.8], [6.0, 0.8], [8.4, 1], [11.8, 1], [13.9, 0.3], [19.6, 0.8]]);
S.pipeK = t => K(t, [[0, 0.35], [8.8, 0.35], [11.4, 1], [13.9, 1], [14.8, 0.35], [19.6, 0.35]]);

// Open/closed and pushed/rest.
S.flapUp = t => K(t, [[0, 0], [3.0, 0], [5.0, 1], [8.4, 1], [10.0, 0]]);
S.handleTurn = t => K(t, [[0, 0], [3.0, 0], [4.4, 1], [5.6, 1], [6.6, 0]]);
S.tapOpen = t => K(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

// Float centre = tank water surface, exactly as level() computes it for the tank rectangle.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
