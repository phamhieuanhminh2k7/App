S.geo = {
  groundY: 1320,
  // TANK: inner rectangle. Room draws its walls just OUTSIDE it (open top, floor at y1 with a gap at the hole).
  tank: { x0: 180, y0: 560, x1: 620, y1: 900 },
  tankPts: [[180,560],[620,560],[620,900],[180,900]],   // use exactly these in level()
  hole: { x0: 385, x1: 475, y: 900 },                   // outlet in the tank floor, closed by the flap
  // Short duct from the hole down into the bowl. Room outlines it; the water role draws the pour in it (inside group bowlwater).
  duct: [[388,900],[472,900],[472,1000],[388,1000]],
  // BOWL: inner outline, open at the top. Use exactly these in level().
  bowl: [[250,990],[620,990],[590,1100],[500,1190],[340,1190],[270,1175],[255,1100]],
  // PIPE (trap): centre line from the bowl end, over the bend (top near [145,1015]), down into the floor.
  pipe: [[290,1150],[220,1150],[190,1110],[180,1050],[145,1015],[110,1050],[100,1130],[100,1320]],
  pipeW: 56,                                            // inner width; water inside it is a bit narrower (48)
  // HANDLE: one rigid lever through the right tank wall. It turns about pivot by S.handleTurn(t)*deg, clockwise on screen.
  handle: { pivot: [620,620], armEnd: [465,620], outEnd: [710,620], deg: 20 },
  // FLAP: a lid from hinge to tip (at rest flat on the floor); turns by S.flapUp(t)*deg, counter-clockwise (tip goes up).
  flap: { hinge: [382,892], tip: [478,892], deg: 45, thick: 16 },
  // CHAIN: from S.armEnd(S.handleTurn(t)) to S.flapTip(S.flapUp(t))
  float: { x: 320, r: 30 },                             // centre y = S.floatY(t)
  tap: { x: 215, y: 578, wallX: 180 },                  // x,y = the spout mouth; body joins the left wall
  floatArm: [215,565],                                  // the float's arm runs from here to [float.x, S.floatY(t)]
  tapflowX: 215,                                        // stream falls from tap.y to the tank water surface
  person: { x: 850, y: 1320, h: 760, turn: -1 },        // y = feet; faces left, his hand reaches handle.outEnd
  // Labels: [text, point on the thing, where the word stands (absolute middle)]
  labels: [
    ["tank", [400,560], [400,500]],
    ["float", [320,650], [110,480]],
    ["flap", [478,892], [720,930]],
    ["bowl", [590,1100], [690,1190]],
    ["bent pipe", [100,1230], [260,1280]]
  ]
};

// Geometry helpers (no timing). k = 0..1
S.rot = (p, c, deg) => {
  const a = deg * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
S.armEnd = k => S.rot(S.geo.handle.armEnd, S.geo.handle.pivot, k * S.geo.handle.deg);
S.outEnd = k => S.rot(S.geo.handle.outEnd, S.geo.handle.pivot, k * S.geo.handle.deg);   // the person's hand goes here
S.flapTip = k => S.rot(S.geo.flap.tip, S.geo.flap.hinge, -k * S.geo.flap.deg);
S.surfaceY = (pts, k) => {                              // same rule as level()
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};

// Meaning of the fill values (the state role decides when):
// tankK: full = 0.8 (surface y about 620), emptied = 0.12 (about 870)
// bowlK: resting = 0.5, flushing high = 0.8, sucked out = 0.1
// pipeK: fraction of the pipe's centre-line LENGTH filled, counted from the bowl end.
//        resting = 0.28 (held below the bend), over the bend > 0.5, full = 1

S.col = {
  water: "#4aa8ea",                                     // ALL water, no other blue anywhere
  bg: ["#f6ead7", "#fdf6ea"], ground: "#b98a62",
  china: "#ffffff", chinaEdge: "#5b6470", inside: "#eef1f4",
  metal: "#aab3bd", metalDark: "#5b6470", chain: "#6d747c",
  flap: "#d9534a", float: "#f2a03d",
  shirt: "#5fae6e", hair: "#4a3428", skin: "#f0bd94",
  text: "#2f3640", plate: "#ffffff"
};
// Layer order, far to near: room, water, mechanism, person; labels in drawTop.
