// SHARED SHEET. Coordinates are picture pixels, y DOWN. Toilet on the left, person on the right.
S.geo = {
  groundY: 1300,
  // Tank: open-topped box, floor at y1. The floor has a hole x 390..460 (the flap closes it).
  tank: { x0: 120, y0: 520, x1: 540, y1: 850 },
  tankPts: [[120, 520], [540, 520], [540, 850], [120, 850]], // use for level(); surface y = 864 - k*358
  hole: { x0: 390, x1: 460, y: 850 },
  // Short channel from the hole to the bowl: room draws its walls. Water falling in it belongs to bowlwater, only while the flap is up.
  channel: { x0: 390, x1: 460, y0: 850, y1: 950 },
  // Bowl: top edge open. Its left wall is open from y 1110 to 1180, where the pipe starts.
  bowl: [[360, 950], [720, 950], [695, 1070], [610, 1170], [500, 1200], [380, 1190], [360, 1180], [360, 950]], // surface y = 1214 - k*278
  // Pipe centre line, from the bowl end (first) over the bend (crest at [225,1040]) down into the ground (last).
  pipe: [[390, 1145], [320, 1145], [275, 1080], [225, 1040], [175, 1080], [170, 1180], [170, 1300]],
  pipeW: 70,
  // Levels for level()/along the pipe
  tankFullK: 0.75,  // surface y 595
  tankLowK: 0.12,   // surface y 821
  bowlRestK: 0.5,   // surface y 1075, the lower inner edge of the bend
  bowlHighK: 0.75,  // surface y 1005
  bowlLowK: 0.12,
  pipeRest: 0.3,    // pipeK = fraction of the pipe's length filled, counted from the bowl end; 0.3 = still water before the bend

  // Handle: lever through the tank's right wall. Grip outside (right), arm end inside (left).
  pivot: [520, 590],
  grip: [600, 590],     // at rest
  armEnd: [420, 590],   // at rest
  handleDeg: 22,        // at turn 1: rotate both ends about pivot, clockwise on screen (grip down, arm end up)
  handleAt: (p, turn) => {
    const a = turn * 22 * Math.PI / 180, dx = p[0] - 520, dy = p[1] - 590;
    return [520 + dx * Math.cos(a) - dy * Math.sin(a), 590 + dx * Math.sin(a) + dy * Math.cos(a)];
  },
  // Flap: hinged at its left end, lies on the tank floor over the hole when closed.
  flapHinge: [385, 842],
  flapLen: 80,
  flapThick: 16,
  flapTip: up => {      // up 0..1; the chain's lower end is exactly here
    const a = up * 75 * Math.PI / 180;
    return [385 + 80 * Math.cos(a), 842 - 80 * Math.sin(a)];
  },
  // Chain: from S.geo.handleAt(S.geo.armEnd, S.handleTurn(t)) to S.geo.flapTip(S.flapUp(t)).

  // Float: ball centre = [floatX, S.floatY(t)], half under water. Its arm runs from tapPivot to the ball.
  floatX: 270,
  floatR: 40,
  // Tap: metal pipe from the left wall (tap) to the outlet (tapOut). Water falls straight down from tapOut to the tank surface.
  tap: [120, 545],
  tapOut: [180, 560],
  tapPivot: [155, 540],

  // Person: feet on the ground, faces left; the pushing hand ends on handleAt(grip, turn).
  person: { x: 840, y: 1300, h: 760 },
};
S.col = {
  sky: ["#f4ead8", "#fbf6ec"],
  ground: "#b98d62",
  ink: "#2e3440",
  porcelain: "#ffffff",   // tank, bowl, pipe walls
  inside: "#e6edf2",      // empty inside of tank, bowl, pipe
  water: "#4aa8ea",       // ALL water
  handle: "#c9ced6",
  chain: "#6b7280",
  flap: "#d9534a",
  float: "#f2a33a",
  tap: "#8d99a8",
  shirt: "#5aa66a",
  label: "#2e3440",
};
// Draw order: room, water, mechanism, actor. Room fills must be drawn first so water shows on top; labels go in drawTop.
