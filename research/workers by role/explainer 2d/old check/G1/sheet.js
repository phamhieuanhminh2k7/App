// LAYOUT: side view. Person on the left, toilet on the right. All coordinates are the picture's own (use g.at({id}) with no x, y, or subtract).
// Draw order: room, water, mechanism, actor, then labels (drawTop). Room fills are behind the water, so the water stays visible.
S.col = {
  wall: "#f3ead9", floor: "#b9916b", china: "#ffffff", inside: "#eef3f6", line: "#3d4a57",
  water: "#4aa8ea",            // the ONE blue: tank, bowl, pipe, pour, tap stream. No other part uses blue.
  metal: "#9aa6b2", chain: "#5f6872", flap: "#d9534a", float: "#f29a2e",
  shirt: "#5fae6b", pants: "#4a4e69", skin: "#f1c27d", hair: "#4a2f22",
  text: "#24303c", plate: "#ffffff"
};
S.geo = {
  groundY: 1320,
  tank: { x0: 470, y0: 560, x1: 960, y1: 860 },
  tankPts: [[470,560],[960,560],[960,860],[470,860]],   // use for level(); open top; wall stroke 12
  outlet: { x0: 600, x1: 700, y: 860 },                 // gap in the tank floor, under the flap
  neck: { x0: 610, x1: 690, y0: 860, y1: 940 },         // short channel tank->bowl; room draws it inside the "bowl" group
  // level() on bowlPts: surfaceY = 1134 - k*208. Rest k 0.6 (y 1010), highest 0.9, emptied 0.12
  bowlPts: [[480,940],[760,940],[750,1030],[715,1095],[640,1120],[560,1100],[505,1035]],
  // trap: starts inside the bowl, up over the bend (top near x 890, y 980), then down into the floor
  pipePts: [[700,1080],[780,1095],[830,1040],[870,980],[920,990],[940,1080],[940,1320]],
  pipeW: 70, pipeWaterW: 50,   // straight segments (no soft). pipeK = fraction of this line's length filled from its start
  pipeRestK: 0.25,             // standing water at rest; k about 0.6 is over the bend; 1 = full
  // handle: one rigid lever through the left tank wall. turn 1: outer end goes DOWN, inner end goes UP (25 degrees)
  handlePivot: [470,640],
  handleEnd: [390,640],        // outer end at rest; the person's hand goes here (follow it down when pushed)
  armEnd: [610,640],           // inner end at rest; pushed: [597,581]. Chain top = this end, rotated
  // flap: hinge at right, closed lies on the floor over the outlet; up = free end rotates 70 degrees up about hinge
  flap: { hinge: [705,854], len: 110, thick: 16, maxDeg: 70 },
  chainAtFlap: 100,            // chain bottom = point this far from hinge along the flap (closed: [605,854])
  float: { x: 790, r: 38 },    // y = S.floatY(t) = water surface
  // tankK: full 0.75 (surface y 628), low 0.18 (y 815). surfaceY = 874 - tankK*328
  tap: { x: 960, y: 590, spout: [915,612], pivot: [915,590] },  // fixed to right wall; float arm runs pivot -> float middle
  flowW: 22,                   // tapflow: from spout straight down to the tank surface
  // pour: while the flap is up and the tank drains, water role draws a stream through the neck to the bowl surface, inside "bowlwater"
  pourX: 650, pourW: 56,
  person: { x: 230, y: 1320, h: 860, turn: 0.8 },  // stays left of x 450 (except the reaching hand)
  labels: {                    // suggested text centres, clear of the parts
    tank: [715,505], flap: [360,800], float: [780,450], tap: [970,505], bowl: [420,1180], pipe: [820,1220]
  }
};
