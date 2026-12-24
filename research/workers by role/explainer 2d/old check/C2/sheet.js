// SHARED SHEET. Screen coords, y down. Side view: person at left, toilet to the right, tank on top, bowl below, trap behind (right of) bowl.
S.geo = {
  groundY: 1320,
  tank: { x0: 460, y0: 500, x1: 940, y1: 820, wall: 14 },   // open-topped box with a floor
  // outlet: the gap in the tank floor under the flap. The floor line is broken from x0 to x1.
  outlet: { x0: 545, x1: 625, y: 820 },
  // flush channel from the outlet down into the bowl (outline drawn in "bowl"; its falling water drawn in "bowlwater", only while the tank drains)
  channel: { x: 585, w: 56, y0: 828, y1: 900 },
  // closed outline of the bowl's INSIDE, for level(); the top edge (first to last point) is open: do not stroke it
  bowl: [[420,890],[405,960],[450,1070],[530,1150],[620,1160],[690,1135],[700,1090],[700,890]],
  bowlFoot: [[500,1150],[650,1160],[680,1320],[480,1320]],   // porcelain stand, part of "bowl", drawn under it
  // trap centre line, starts inside the bowl's lower right, rises over the bend, drops into the ground
  pipe: { pts: [[680,1115],[760,1125],[820,1060],[850,970],[900,950],[940,990],[950,1100],[950,1320]], w: 70 },
  // pipe water = the centre line from its start up to fraction S.pipeK(t) of its length (same pts, width w - 14)
  pipeRest: 0.30, pipeCrest: 0.47,
  // levels for level(): surface y = y1 + 14 - k*(y1 - y0 + 28)
  tankFull: 0.72, tankLow: 0.18, bowlRest: 0.48, bowlHigh: 0.80, bowlLow: 0.12,
  // handle: lever turns about pivot by angle(turn) degrees (canvas rotate: negative = right end goes up)
  handle: { pivot: [460,580], grip: [405,580], arm: [590,590], deg: -20 },
  // flap: hinged at its left end, lies on the tank floor over the outlet when closed; chain hooks on at distance "hook" from hinge
  flap: { hinge: [537,813], len: 100, hook: 75, deg: -70, thick: 16 },
  float: { x: 740, r: 45 },                               // its y is S.floatY(t)
  // tap: fixed on the inside of the right wall, above the full water. Float arm runs from armPivot to the float's middle
  tap: { wall: [940,535], mouth: [880,545], armPivot: [905,560] },
  flowX: 880,                                             // tap water falls from mouth to the tank water surface
  person: { x: 235, y: 1320, h: 850 }                     // faces right; stays left of x 395 except the reaching hand
};
// Point at distance d along a part that turns about c: rest point p, turned by deg*k
S.geo.turn = (c, p, deg, k) => {
  const a = deg * k * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
// Use these so that hand, lever, chain and flap meet (turn = S.handleTurn(t), up = S.flapUp(t))
S.geo.gripAt = turn => S.geo.turn(S.geo.handle.pivot, S.geo.handle.grip, S.geo.handle.deg, turn);   // the person's hand goes here
S.geo.armAt = turn => S.geo.turn(S.geo.handle.pivot, S.geo.handle.arm, S.geo.handle.deg, turn);     // chain top
S.geo.hookAt = up => { const f = S.geo.flap; return S.geo.turn(f.hinge, [f.hinge[0] + f.hook, f.hinge[1] - f.thick / 2], f.deg, up); };  // chain bottom
S.col = {
  sky: ["#f6ecd9", "#efe0c4"], ground: "#b98e62",
  porcelain: "#ffffff", inside: "#eef3f5", line: "#3d4a57",
  water: "#4aa8ea",                                       // the ONLY water blue
  handle: "#c3ccd4", chain: "#6b737c", flap: "#d9534a", float: "#f2a93b", arm: "#8a939c", tap: "#9aa6b2",
  shirt: "#5aa66a", pants: "#3f5a80", skin: "#eab48c", hair: "#4a3226",
  label: "#2b3440", plate: "#ffffff"
};
