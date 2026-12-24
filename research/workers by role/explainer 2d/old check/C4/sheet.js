// Cut-open side view. Wall side LEFT, person RIGHT. y is DOWN. All numbers are the picture's own coordinates.
S.geo = {
  groundY: 1330,  // floor; the person's feet and the drain stand on it
  // Tank: open-topped box, inner water space. Wall 12 px, drawn OUTSIDE these numbers.
  tank: { x0: 100, y0: 620, x1: 560, y1: 930 },
  tankPts: [[100, 620], [560, 620], [560, 930], [100, 930]],  // use these for level()
  outlet: { x0: 335, x1: 440, y: 930 },  // hole in the tank floor, covered by the closed flap
  // Short flush duct from outlet to bowl. room draws it empty; water draws its falling water inside group bowlwater while the flap is up.
  duct: { pts: [[388, 930], [388, 990], [430, 1045]], w: 64 },
  bowl: [[300, 1040], [640, 1040], [620, 1120], [560, 1190], [420, 1200], [340, 1180], [305, 1140]],  // open top: no line from point 0 to 1
  // Trap, centre line from the bowl (first point) over the crest (150,1050) to the drain.
  pipe: { pts: [[325, 1160], [260, 1180], [210, 1140], [185, 1070], [150, 1050], [115, 1075], [105, 1150], [105, 1330]], w: 60, crestK: 0.45 },  // draw with soft: true; water inside w - 12
  // Levels. tank and bowl k are level()'s k. pipe k is the fraction of the centre line filled from the bowl end.
  tankFull: 0.70, tankLow: 0.20,
  bowlRest: 0.65, bowlHigh: 0.92, bowlEmpty: 0.10,
  pipeRest: 0.20,
  // Handle: turns about pivot by +25*handleTurn degrees (canvas clockwise): outer end goes down, inner end goes up.
  handle: {
    pivot: [560, 660],
    outer: [632, 660],  // the person's hand presses here
    inner: [390, 660],  // at rest; the chain's top end, rotated with the handle
    deg: 25
  },
  // Flap: a plate from hinge, turned by -deg*flapUp degrees (free end goes up).
  flap: { hinge: [330, 926], len: 114, thick: 16, deg: 70, chainAt: 95 },  // chain's bottom end: chainAt px from hinge along the flap
  // chain: straight line from the rotated handle inner end to the rotated flap chainAt point
  float: { x: 232, r: 40 },  // ball centre = (x, S.floatY(t))
  floatArm: [146, 642],  // the arm goes from here to the ball centre
  tap: { x: 100, y: 642, mouth: [128, 668] },  // on the left tank wall, inside; water falls straight down from mouth to the tank surface
  person: { x: 850, y: 1330, h: 820, turn: -1 },  // faces left; hand reaches handle.outer (moving down with it)
  // Free space for labels: above y 580, and x 660..1040 only above y 500 (person below).
};
S.col = {
  sky: "#f3ead8", ground: "#b9926b", wall: "#e4d6bd",
  china: "#ffffff", chinaLine: "#3c4a5c", inside: "#e9f1f5",  // tank, bowl, pipe, duct
  water: "#3f9fe0",  // ALL water, tapflow too
  metal: "#9aa6b2", metalDark: "#56616d", chain: "#4d4d55",
  flap: "#d9534a", float: "#f2a33a",
  shirt: "#5aa66a", hair: "#4a2f22", skin: "#f1c29b",
  ink: "#26303d", plate: "#ffffff"
};
// Draw order, far to near: room background and empty tank/bowl/pipe, water, mechanism, person, labels (drawTop).
