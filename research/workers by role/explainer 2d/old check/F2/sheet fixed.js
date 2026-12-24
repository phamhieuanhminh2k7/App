// SHARED SHEET. Assign only to S. x right, y DOWN. Canvas 1080 x 1920.
S.W = 1080; S.H = 1920;
S.safe = { top: 1385, bottom: 1515 };          // subtitle band: nothing of ours here
S.geo = {
  ground: 1360,                                  // floor line; everything above 1370
  tank: { x0: 120, y0: 260, x1: 560, y1: 620 }, // water is clipped to this box
  tankWater: [[120, 260], [560, 260], [560, 620], [120, 620]], // glass shape for level()
  outlet: { x0: 370, x1: 490, y: 620 },          // hole in the tank floor, under the flap
  bowl: [[240, 690], [620, 690], [600, 860], [540, 980], [320, 980], [260, 860]], // outline and water shape
  bowlTop: 690, bowlBottom: 980,
  pipe: { w: 70, pts: [[470, 930], [470, 1050], [600, 1050], [600, 910], [690, 910], [690, 1260]] }, // centre line; starts inside bowl; drawn BEHIND bowl
  handle: { pivot: [560, 420], tip: [660, 380] }, // outside arm on the tank wall
  lever: { pivot: [560, 420], inEnd: [430, 420] }, // inside arm, same pivot
  chain: { top: [430, 424], bottom: [430, 594] }, // top on lever end, bottom on flap top; length 170 always
  flap: { x: 430, w: 120, h: 26, closedY: 607, openY: 497 }, // closed: bottom on floor y 620; up = openY
  float: { x: 300, r: 44 },                      // centre y = S.tankSurfaceY(k)
  tap: { body: [88, 300], w: 56, h: 40, spout: [132, 318] }, // body outside left wall, spout inside tank
  person: { x: 840, h: 720, hand: [700, 400] },  // stands on ground; hand on handle
};
S.pts = S.geo;                                   // same object; either name works

// Water surface, exactly as level() computes it for the tank box.
// tankK must stay >= .25 so the float never drops below the floor.
S.tankSurfaceY = k => {
  const b = S.geo.tank.y1, t = S.geo.tank.y0;
  return b + 14 - k * (b - t + 28) / 2;
};

S.col = {
  bg: "#f7fbff",
  ground: "#7cc36a",
  water: "#3fa9e0",                              // ALL water, including tapflow and pipewater
  tank: "#dfe6ea",
  bowl: "#f4f7f9",
  pipe: "#c9d1d6",
  handle: "#7a8590",
  chain: "#5b6670",
  flap: "#b5483a",
  float: "#ffb347",
  tap: "#9aa5ae",
  label: "#26323a",
  shirt: "#e8604c",
  skin: "#f1c7a5",
  hair: "#3b2f2f",
  trousers: "#34495e",
};
