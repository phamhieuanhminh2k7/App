// Picture px, y down. Cut-open side view: wall side LEFT, person RIGHT.
// Draw order, far to near: room, water, mechanism, actor.
S.geo = {
  groundY: 1330,
  // Tank INTERIOR, open box; floor = y1. Water is level(g, tankPts, {k: S.tankK(t)})
  tank: { x0: 100, y0: 560, x1: 520, y1: 880 },
  tankPts: [[100,560],[520,560],[520,880],[100,880]],
  wall: 16, // thickness of the tank, drawn OUTSIDE the interior
  // Short channel from the tank outlet (under the flap) down into the bowl
  chute: { points: [[265,880],[265,980]], w: 50 },
  // Bowl interior, open top. Water is level(g, bowl, {k: S.bowlK(t)}); k .45 = quiet rest (surface y 1098)
  bowl: [[230,970],[650,970],[620,1100],[530,1200],[290,1200],[250,1150]],
  // Trap centre line FROM the bowl over the bend to the drain; w = inner width.
  // pipeK = share of this line's length filled, counted from the first point (rest about .2, crest about .35, 1 = all)
  pipe: { points: [[295,1165],[240,1160],[215,1085],[180,1045],[140,1055],[125,1115],[125,1350]], w: 66 },
  // Handle: one straight lever through the pivot. a = S.handleTurn(t)*maxDeg
  // inner arm end = pivot + armLen*[-cos a, -sin a] (goes UP); outer knob = pivot + knobLen*[cos a, sin a] (goes DOWN)
  handle: { pivot: [500,620], armLen: 190, knobLen: 90, maxDeg: 20 },
  // Flap: a = S.flapUp(t)*maxDeg; free tip = hinge + len*[cos a, -sin a]. Closed it lies on the tank floor over the outlet
  flap: { hinge: [220,872], len: 90, maxDeg: 70, thick: 16 },
  // Chain: from the handle's inner arm end to the flap's free tip (both by the formulas above); sags when slack
  chain: { closedTop: [310,620], closedBottom: [310,872] },
  // Float centre = [x, S.floatY(t)] = the water surface. Surface y = y1 + 14 - k*(y1 - y0 + 28)
  // tankK: full .75 (y 633), lowest .16 (y 838)
  float: { x: 178, r: 36 },
  // Tap on the left tank wall; water leaves at mouth and falls straight to S.floatY(t). Float arm runs from pivot to float
  tap: { at: [100,585], mouth: [128,604], pivot: [112,580] },
  // Person faces left and pushes the knob (about [590,620]) down with a hand
  person: { x: 750, y: 1330, h: 800 },
  // Suggested label area: above the tank (y 150..500) and right of the bowl
};
S.col = {
  bgTop: "#f6ecd9", bgBottom: "#fbf5ea", floor: "#c9a27a",
  line: "#2b2d42",
  china: "#ffffff",        // tank, bowl, pipe walls
  inside: "#e7eef2",       // empty inside of tank, bowl, pipe, chute
  water: "#4aa8ea",        // ALL water, no other blue
  handle: "#b8c0c8", chain: "#6b7280", flap: "#e8604c", float: "#f2a93b",
  tap: "#8d99a6",          // tap and float arm
  shirt: "#5aa469", pants: "#4a4e69", hair: "#4a2f23", skin: "#f1c27d",
  labelText: "#2b2d42", labelPlate: "#ffffff"
};
// The water role also draws the fall from the outlet through the chute into the bowl, inside "bowlwater" (not "tapflow")
