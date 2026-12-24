// SHARED SHEET. Side view: wall/back at LEFT, bowl points RIGHT, person at RIGHT facing left. y is DOWN.
S.col = {
  bgTop: "#f6ead8", bgBot: "#efdcc0", floor: "#b9895f",
  china: "#ffffff", chinaEdge: "#8fa3ad", inside: "#e4eef2",   // inside = dry hollow of tank, bowl, pipe
  water: "#3fa9e6",   // ALL water: tank, bowl, pipe, pour, tap flow
  metal: "#9aa3ad", metalDark: "#5d6670", chain: "#6b7078", flap: "#d8473f", float: "#f29b2e",
  skin: "#f0c29a", hair: "#4a2f22", shirt: "#4f9d69", ink: "#2b2b33"
};
S.geo = {
  groundY: 1340,
  tank: { x0: 130, y0: 620, x1: 480, y1: 932,          // outer box; open hollow inside 12 px walls, floor top at y 920
    water: [[142, 632], [468, 632], [468, 920], [142, 920]] },
  outlet: { x0: 260, x1: 340, y: 920 },                // hole in tank floor, under the flap
  drop: [[300, 920], [300, 965], [340, 1010]],         // short duct tank -> bowl (drawn by bowl, width 44); pour follows it
  bowl: { water: [[310, 990], [660, 990], [635, 1090], [565, 1175], [470, 1200], [390, 1180], [340, 1110], [310, 1045]], // hollow AND level() shape
    rim: [[292, 984], [680, 984]],
    foot: [[380, 1180], [600, 1150], [570, 1340], [400, 1340]] },
  pipe: { pts: [[370, 1150], [315, 1180], [268, 1150], [245, 1090], [205, 1068], [168, 1092], [150, 1180], [150, 1340]],
    w: 70, inner: 48 },                                // starts in the bowl wall, crest at (205,1068), ends in floor
  // k values for level(); tank and bowl use level() on their .water points
  k: { tankFull: 0.66, tankLow: 0.17, bowlRest: 0.46, bowlHigh: 0.75, bowlEmpty: 0.08,
       pipeRest: 0.3, pipeFull: 1 },                   // pipeK = fraction of pipe length filled from the bowl end
  handle: { pivot: [450, 690], tip: [590, 690], arm: [340, 690], maxDeg: 25 },  // lever tip-pivot-arm is one rigid piece; pivot on tank
  flap: { hinge: [255, 920], len: 90, chainAt: 70, maxDeg: 70 },               // closed: lies flat on floor to the right
  float: { x: 215, r: 34, rodFrom: [175, 655] },       // middle of ball = water surface; rod from tap to ball (part of float)
  tap: { body: [142, 660], spout: [163, 682] },        // body fixed to left tank wall; flow falls from spout to surface
  person: { x: 890, y: 1340, h: 880, turn: -1 },       // hand goes to the handle tip
  labelZone: { y0: 230, y1: 440 }                      // free area above everything
};
// turned point: deg positive = clockwise on screen
S.geo.rot = (p, c, deg) => { const a = deg * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)]; };
S.geo.handleTip = turn => S.geo.rot(S.geo.handle.tip, S.geo.handle.pivot, turn * S.geo.handle.maxDeg);  // goes down
S.geo.handleArm = turn => S.geo.rot(S.geo.handle.arm, S.geo.handle.pivot, turn * S.geo.handle.maxDeg);  // chain top, goes up
S.geo.flapPoint = (up, d) => S.geo.rot([S.geo.flap.hinge[0] + d, S.geo.flap.hinge[1]], S.geo.flap.hinge, -up * S.geo.flap.maxDeg);
// chain: from handleArm(turn) to flapPoint(up, flap.chainAt)
S.geo.levelY = (points, k) => { const ys = points.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28); };          // same as level(); float y = levelY(tank.water, tankK)
S.pts = S.geo;                                         // same object, either name
// DRAWINGS role defines (each wraps itself in g.at({id:"NAME"}) with no x,y; picture coordinates):
//  S.art.back(g)  wall + floor, no id
//  S.art.tank(g)  S.art.bowl(g) (incl. drop duct, foot)  S.art.pipe(g) (empty pipe)
//  S.art.tankwater(g, k)  S.art.bowlwater(g, k, pour, t) (pour 0..1: stream along drop; same group)  S.art.pipewater(g, k, t)
//  S.art.handle(g, turn)  S.art.chain(g, turn, up)  S.art.flap(g, up)  S.art.float(g, y)
//  S.art.tap(g, open)  S.art.tapflow(g, open, surfaceY, t)  S.art.person(g, t, turn) (t for idle moves, turn = handle push)
// MOTION draw order: back, person, tank, tankwater, bowl, pipe, pipewater, bowlwater, float, tap, tapflow, flap, chain, handle
// CLOCK role defines: S.tankK S.bowlK S.pipeK S.flapUp S.handleTurn S.tapOpen S.floatY (all of t)
