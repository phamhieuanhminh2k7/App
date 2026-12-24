// SHARED SHEET: places, colours, names. No timing here. x right, y DOWN, picture 1080x1920. Scene stays above y 1370.
S.geo = {
  groundY: 1340,
  // TANK: cut-open box, inner walls = these. Its floor (y1) has the outlet hole under the flap.
  tank: { x0: 220, y0: 600, x1: 700, y1: 900 },
  tankPts: [[220, 600], [700, 600], [700, 900], [220, 900]],   // use for level()
  tankLow: 0.16, tankFull: 0.8,                                // resting tankK values (full at start and end)
  neck: { x0: 465, x1: 535, y0: 900, y1: 975 },                // short duct, tank floor to bowl top
  // BOWL: open top at y 975; the pipe leaves from its bottom right
  bowlPts: [[230, 975], [680, 975], [660, 1065], [600, 1145], [580, 1200], [420, 1200], [320, 1145], [250, 1065]],
  bowlLow: 0.12, bowlRest: 0.53, bowlHigh: 0.85,               // rest surface y = 1080 = lower inner edge of the pipe's bend
  // PIPE (trap): centre line from the bowl, up over the bend, down into the floor
  pipe: [[550, 1165], [640, 1170], [690, 1120], [715, 1065], [750, 1045], [785, 1050], [808, 1100], [810, 1200], [810, 1340]],
  pipeW: 70,
  pipeRest: 0.35,                                              // pipeK = fraction of the line's length filled, from the bowl end
  // HANDLE: one rigid lever through the right wall; turn 1 = rotate +16 degrees (outer tip down, inner end up)
  pivot: [700, 665], outerTip: [795, 665], innerEnd: [500, 665], handleDeg: 16,
  // FLAP: hinged on the tank floor; closed it lies flat over the hole; up 1 = rotated -70 degrees about the hinge
  hinge: [455, 900], flapLen: 90, flapDeg: 70,
  // FLOAT: ball centre = (floatX, water surface y). Its rod goes to the tap.
  floatX: 340, floatR: 34,
  // TAP: fixed to the left wall; water leaves at the mouth and falls straight down to the tank surface
  tapWall: [220, 622], tapMouth: [270, 632],
  // PERSON: stands right of the toilet, faces left, hand reaches outerTip
  person: { x: 940, y: 1340, h: 780 }
};
// Same formula as level() for the tank water surface
S.geo.tankSurface = k => 914 - k * 328;                        // k .8 -> 651.6, k .16 -> 861.5
S.geo.bowlSurface = k => 1214 - k * 253;
// Moving joints (turn, up are 0..1). CHAIN runs from armEnd(turn) to flapTip(up); it may sag a little when slack.
S.geo.armEnd = turn => { const a = turn * 16 * Math.PI / 180; return [700 - 200 * Math.cos(a), 665 - 200 * Math.sin(a)]; };
S.geo.handTip = turn => { const a = turn * 16 * Math.PI / 180; return [700 + 95 * Math.cos(a), 665 + 95 * Math.sin(a)]; };
S.geo.flapTip = up => { const a = up * 70 * Math.PI / 180; return [455 + 90 * Math.cos(a), 900 - 90 * Math.sin(a)]; };

S.col = {
  water: "#3f9fe0",                                            // ALL water: tank, bowl, pipe, neck, tap stream
  wall: ["#f6ead7", "#efe0c6"], floor: "#b98a62",
  china: "#ffffff", chinaEdge: "#7d8a99", inside: "#e8f1f6",
  pipe: "#c9d2da", metal: "#8d99a6", chain: "#5b6570",
  flap: "#d9534a", float: "#f2a33a", handle: "#8d99a6",
  shirt: "#4caf7d", pants: "#3d4f73", hair: "#5a3a28", skin: "#f1c29b",
  ink: "#2b3440", labelPlate: "#ffffff"
};
// CONTRACT for S.art (each function draws its own named group, id = function name; in picture coordinates):
//   ground(g) (no id), tank(g), tankwater(g, k), bowl(g), bowlwater(g, k, pour 0..1 = stream through the neck),
//   pipe(g), pipewater(g, k, t), handle(g, turn), chain(g, turn, up), flap(g, up), float(g, y),
//   tap(g, open), tapflow(g, t, open, surfaceY), person(g, t, turn)
// Draw order: ground, pipe, pipewater, bowl, bowlwater, tank, tankwater, flap, chain, float, tap, tapflow, handle, person
// Clock functions: S.tankK, S.bowlK, S.pipeK, S.flapUp, S.handleTurn, S.tapOpen, S.floatY (= S.geo.tankSurface(S.tankK(t)))
