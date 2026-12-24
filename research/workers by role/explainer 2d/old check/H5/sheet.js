// SHARED SHEET: geometry and colours only. Picture 1080x1920, x right, y DOWN.
// Nothing above is timed here; the state role owns what happens when.
S.geo = {
  ground: 1330,                                   // ground line; nothing of the scene below y 1370 except ground
  tank: { x0: 260, y0: 380, x1: 820, y1: 740 },   // open box, floor at y1
  tankPts: [[260, 380], [820, 380], [820, 740], [260, 740]], // glass shape for level()
  // bowl: open cup under the tank; its drain sits under the flap
  bowl: [[380, 820], [400, 1040], [480, 1120], [720, 1120], [800, 1040], [820, 820]],
  // pipe: centre line starts inside the bowl, rises over a bend, drains to the ground; drawn behind the bowl
  pipe: { w: 70, pts: [[600, 1080], [600, 1200], [240, 1200], [240, 1010], [330, 1010], [330, 1250]] },
  // handle: pivot on the tank's outer wall; armEnd is its rest position (pushing turns it around pivot)
  handle: { pivot: [870, 560], armEnd: [940, 540] },
  // chain: from the handle's arm end to the top of the flap
  chain: { from: [940, 540], to: [540, 718] },
  // flap: closed, sits on the tank floor (y 740) over the drain
  flap: { x: 540, y: 729, w: 150, h: 22 },
  // float: ball rides on the tank water surface; its centre y is that surface
  float: { x: 720, r: 36 },
  // tap: spout on the tank wall, above the full water line
  tap: { x: 640, y: 340 },
  // person: stands beside the toilet on the ground, x is the middle of his body
  person: { x: 950 },
};

S.col = {
  water: "#3a9ee6",          // ALL water (tank, bowl, pipe, tapflow) is this one blue
  bg: ["#8cc6ea", "#dff0f7"],
  ground: "#7cc36a",
  tank: "#c9d6e0",
  bowl: "#eef3f6",
  pipe: "#aab6c0",
  handle: "#5d6875",
  chain: "#7d8793",
  flap: "#3b3f4a",
  float: "#f2a33a",
  tap: "#b5c0c9",            // metal
  person: {
    shirt: "#e8604c",
    skin: "#f0c09a",
    hair: "#3b2a20",
    pants: "#2d3e50",
  },
  text: "#1f2d3a",
};
