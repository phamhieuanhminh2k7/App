// Coordinates are picture pixels, y DOWN. Side view: tank on top, bowl under it, trap behind (left of) the bowl, person on the right.
// Draw order, far to near: room (tank, pipe, bowl) -> water -> mechanism -> actor -> labels (room's drawTop).
// Tank, bowl and pipe insides are pale (S.col.inside); water goes on top of them, so room draws nothing opaque after the water except outlines in drawTop if wanted.
S.geo = {
  groundY: 1330,
  tank: { x0: 170, y0: 500, x1: 650, y1: 840 },            // inside of the open box (no lid); floor is y1
  tankPts: [[170, 500], [650, 500], [650, 840], [170, 840]], // use for level(g, tankPts, { k: S.tankK(t) })
  // water surface y (level() formula): y1 + 14 - k * (y1 - y0 + 28) = 854 - k * 368
  tankFull: 0.8, tankLow: 0.18,                            // k values: surface 560 and 788
  bowl: [[390, 1000], [720, 1000], [700, 1110], [640, 1200], [540, 1230], [440, 1220], [400, 1150]], // open top edge y 1000
  bowlRest: 0.45, bowlHigh: 0.75, bowlLow: 0.08,           // k for level(g, bowl, ...); rest surface about y 1128
  // flush channel from the tank outlet (under the flap) into the bowl: room draws it inside group "bowl",
  // water draws its falling water inside group "bowlwater" while the flap is open and the tank is draining
  down: { pts: [[520, 840], [520, 940], [555, 1020]], w: 46 },
  // bent pipe (trap), centre line from the BOWL end to the drain at the floor; top of the bend is [270,1075]
  pipe: { pts: [[430, 1180], [370, 1180], [320, 1100], [270, 1075], [225, 1110], [215, 1220], [215, 1330]], w: 62 },
  // S.pipeK = fraction of this line's LENGTH filled, from the bowl end: draw with g.line(pts, { w: w - 14, draw: k })
  pipeRest: 0.25, pipeTop: 0.43,                           // rest water; k at the top of the bend
  handle: { pivot: [650, 535], inLen: 95, outLen: 70, maxDeg: 28 }, // pivot on the tank's right wall; positive turn = outer end goes DOWN
  flap: { hinge: [485, 838], len: 70, maxDeg: 75 },        // closed: lies flat on the floor to the RIGHT of the hinge, over the outlet
  float: { x: 330, r: 45 },                                // centre y = S.floatY(t)
  tap: { at: [170, 520], outlet: [225, 520], armPivot: [215, 505] }, // tap on the left wall; arm: armPivot -> float centre; stream: outlet straight down to the water surface
  person: { x: 870, y: 1330, h: 850, turn: -1 },           // feet on the ground, looks left at the toilet
  // label text anchor [x, y] and the point it names [x, y]; only these six at most
  labels: {
    tank:  { at: [300, 440],  to: [300, 500] },
    float: { at: [130, 930],  to: [320, 600] },
    flap:  { at: [330, 930],  to: [495, 830] },
    bowl:  { at: [650, 1285], to: [610, 1190] },
    pipe:  { at: [130, 1000], to: [255, 1077], text: "bent pipe" }
  }
};
// inner end of the handle's arm: the chain's TOP end (turn = S.handleTurn(t))
S.armEnd = turn => {
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] - h.inLen * Math.cos(a), h.pivot[1] - h.inLen * Math.sin(a)];
};
// outer end of the handle, outside the tank: the person's hand goes exactly here
S.pushPoint = turn => {
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] + h.outLen * Math.cos(a), h.pivot[1] + h.outLen * Math.sin(a)];
};
// free end of the flap: the chain's BOTTOM end (up = S.flapUp(t))
S.flapTip = up => {
  const f = S.geo.flap, a = up * f.maxDeg * Math.PI / 180;
  return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)];
};
S.col = {
  water: "#4aa8ea",                                        // ALL water, nothing else
  wall: ["#f6ecd9", "#efe0c4"], ground: "#b98a62",
  china: "#ffffff", inside: "#eef3f5", line: "#34404a",
  metal: "#9aa6b0", chain: "#5d6770", flap: "#d9534a", float: "#f2a33a",
  shirt: "#5aa36f", label: "#22303a", plate: "#ffffff"
};
