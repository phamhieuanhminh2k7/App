S.geo = {
  groundY: 1300, // floor line; subtitles start at 1385
  // Open box, open at the top. x0/x1 are the wall centre lines, y1 the floor. Water shape = these four corners.
  tank: { x0: 180, y0: 520, x1: 640, y1: 860 },
  tankPts: [[180, 520], [640, 520], [640, 860], [180, 860]],
  tankFull: 0.50, tankLow: 0.15, // level() k values of a full and a flushed tank
  // Outlet duct from the tank floor (under the flap) down into the bowl; the floor has a gap here.
  // room draws its walls as part of "bowl". Water falling in it belongs to "bowlwater" (only while the flap is up).
  neck: { x0: 470, x1: 570, y0: 860, y1: 932 },
  // Bowl: open at the top (first to last point is the open rim). Its left lower side opens into the pipe.
  bowl: [[340, 930], [720, 930], [705, 1030], [650, 1105], [560, 1140], [420, 1140], [345, 1125]],
  bowlFull: 0.70, bowlLow: 0.15, // level() k values; 0.70 is level with the bend's crest
  // Trap, centre line FROM the bowl TO the drain; it lies behind (left of) the bowl.
  pipe: { pts: [[370, 1100], [300, 1100], [255, 1065], [235, 990], [200, 955], [160, 975], [145, 1040], [145, 1300]], w: 60 },
  // pipeK = fraction of the centre line's LENGTH filled, counted from the bowl end.
  pipeRest: 0.32, pipeCrest: 0.45, // standing water at rest; above pipeCrest it spills over the bend
  // Handle turns about pivot (on the tank's right wall). grip is outside (the person's hand), arm end inside (the chain).
  handle: { pivot: [640, 590], gripLen: 90, armLen: 100, maxDeg: 22 },
  // Flap hinged on the tank floor; closed it lies flat over the neck. The chain ties to its tip.
  flap: { hinge: [450, 854], len: 100, maxDeg: 70, thick: 14 },
  float: { x: 340, r: 42 }, // middle y = S.floatY(t)
  // Tap: fixed on the left wall; water leaves at mouth and falls straight down to the tank surface.
  tap: { wall: [180, 540], mouth: [235, 562], armFrom: [210, 540] }, // float arm: armFrom to the float's middle
  person: { x: 890, y: 1300, h: 880 } // feet on the ground, faces left; hand goes to S.gripAt(S.handleTurn(t))
};

// Shared geometry, so that touching parts meet exactly.
S.gripAt = turn => {            // outer end of the handle, goes DOWN when pushed
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] + h.gripLen * Math.cos(a), h.pivot[1] + h.gripLen * Math.sin(a)];
};
S.armEndAt = turn => {          // inner end, goes UP; top end of the chain
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] - h.armLen * Math.cos(a), h.pivot[1] - h.armLen * Math.sin(a)];
};
S.flapTipAt = up => {           // bottom end of the chain
  const f = S.geo.flap, a = up * f.maxDeg * Math.PI / 180;
  return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)];
};
// Water surface y of a shape filled to k, the same rule as level().
S.surfaceY = (pts, k) => {
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};

S.col = {
  water: "#4aa8ea",                       // ALL water, no other blue anywhere
  wallBg: "#f6ead7", ground: "#b98a5e",
  line: "#3b3a45",
  porcelain: "#ffffff",                   // thick walls of tank, bowl, pipe
  inside: "#eef0f2",                      // empty inside of tank, bowl, pipe (room paints it; water goes on top)
  handle: "#c9ced6", chain: "#6b6f7a", flap: "#e8604c", float: "#f2a93b",
  tap: "#9aa3ad", arm: "#8a8f99",
  shirt: "#5bb56b", hair: "#4a2f23", skin: "#f1c19b",
  label: "#3b3a45", plate: "#ffffff"
};
