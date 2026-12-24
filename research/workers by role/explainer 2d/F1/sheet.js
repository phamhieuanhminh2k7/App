// Shared geometry and colours. Only S.geo and S.col are defined here; the state role defines the S.* functions.
// Everything sits above y 1370 and inside x 40..1040. Ground y is 1340.
S.geo = {
  ground: 1340,
  // Tank: open box, water inside it, floor at y1.
  tank: { x0: 330, y0: 260, x1: 750, y1: 600 },
  // Bowl: outline points, top rim at y 780, bottom at y 1060.
  bowl: [[380, 780], [420, 1000], [500, 1060], [620, 1060], [700, 1000], [740, 780]],
  // Pipe (trap): centre line starts inside the bowl's bottom-back and ends on the floor. Width 70.
  pipe: { points: [[600, 1040], [600, 1140], [500, 1180], [420, 1180], [420, 1340]], w: 70 },
  // Handle: pivot on the tank's outer right wall; arm end is where the chain attaches and where the hand pushes.
  handle: { pivot: { x: 760, y: 420 }, armEnd: { x: 860, y: 380 } },
  // Chain: runs from the handle's arm end to the top of the flap.
  chain: { from: { x: 860, y: 380 }, to: { x: 560, y: 588 } },
  // Flap: sits on the tank floor over the drain when closed. Centre x, y, width, height.
  flap: { x: 540, y: 600, w: 110, h: 26 },
  // Float: centre x and radius. Its y is set by the state role from the tank water surface.
  float: { x: 690, r: 34 },
  // Tap: sits on the tank's top rim. Its stream falls into the tank.
  tap: { x: 600, y: 250 },
  // Person: stands beside the toilet, right of the handle. Height 720 on the ground.
  person: { x: 960, h: 720 }
};

S.col = {
  water: "#2f8fe0",          // the only water colour, for tank, bowl, pipe and tap stream
  ground: "#7cc36a",
  sky: "#8cc6ea",
  tankFill: "#e8f1f6",
  ceramic: "#f4f7f8",
  outline: "#4a5a66",
  pipe: "#cfd8de",
  metal: "#9aa5ad",          // tap
  handle: "#7d8a94",
  chain: "#5b6670",
  flap: "#c0392b",           // rubber flap
  float: "#f2b134",
  shirt: "#e8604c",
  skin: "#f1c7a5",
  hair: "#3b2a20"
};
