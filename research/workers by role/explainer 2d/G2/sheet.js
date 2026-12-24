// All coordinates are picture coordinates (1080x1920, y down). State functions are S.name(t), written by the state role.
S.geo = {
  groundY: 1320,
  // Side view: person on the LEFT, toilet faces left, tank upper right, trap runs off to the right.
  // tank: OUTER box = the level() points (no inset in y): surface y = y1+14 - k*(y1-y0+28)
  tank: { x0: 500, y0: 640, x1: 900, y1: 930, wall: 12, fullK: 0.75, lowK: 0.1 },  // full surface y≈706, low ≈912
  // bowl: polygon, open at the top (edge first→last is the open rim: no outline there). Use as level() points.
  bowl: { pts: [[390,1010],[640,1010],[615,1140],[570,1200],[450,1200],[405,1115]], restK: 0.55 },  // rest surface y≈1094
  // flush: channel from the tank's outlet to the bowl (room draws it inside group "bowl";
  // water draws the rushing water in it inside group "bowlwater", only while flap is up and tank is draining)
  flush: { pts: [[610,930],[610,975],[585,1030]], w: 40 },
  // pipe: centre line, starts at the bowl, up over the bend, down into the ground.
  // S.pipeK = fraction of this line's LENGTH filled with water, from the bowl end; restK stops before the bend, ~0.65 is over the top
  pipe: { pts: [[585,1170],[650,1185],[710,1130],[760,1060],[820,1070],[850,1150],[850,1340]], w: 60, restK: 0.36 },
  // handle: pivot on tank's left wall. Outer knob goes DOWN when pushed, inner arm end goes UP.
  // a = S.handleTurn(t)*25 degrees; knob = [px - out*cos a, py + out*sin a]; armEnd = [px + in*cos a, py - in*sin a]
  handle: { pivot: [500,690], out: 65, in: 90, deg: 25 },
  // flap: hinge on the tank floor, plate reaches LEFT from hinge and covers the outlet when closed.
  // b = S.flapUp(t)*65 degrees; tip = [hx - len*cos b, hy - len*sin b]
  flap: { hinge: [660,922], len: 70, deg: 65, thick: 14 },
  // chain: from handle armEnd to flap tip (both formulas above); may sag when slack
  float: { x: 760, r: 36 },                 // centre y = S.floatY(t)
  // tap: metal body through the right wall; float arm runs from armPivot to [float.x, S.floatY(t)]
  tap: { wallX: 900, y: 655, spout: [860,672], armPivot: [872,650] },
  // tapflow: vertical stream at x = spout x, from spout down to the tank water surface (= S.floatY(t))
  person: { x: 270, y: 1320, h: 720 }       // y = feet; his hand meets the knob (formula above)
};
S.col = {
  bgTop: "#f6ead8", bgBottom: "#fbf5ea", ground: "#b98d62",
  line: "#2f3a4a",
  porcelain: "#ffffff",   // tank, bowl walls
  inside: "#eef2f5",      // empty inside of tank, bowl, pipe
  pipe: "#c9d1d8",
  water: "#3f9fe0",       // ALL water, nothing else
  metal: "#8d99a6",       // handle, tap, float arm
  chain: "#5b636e",
  flap: "#d9534a",
  float: "#f29a2e",
  shirt: "#5aa36f", hair: "#4a3326", skin: "#f1c29b",
  text: "#2f3a4a", plate: "#ffffff"
};
// Layer order, far to near: ground, tank/bowl/pipe, water, flap/chain/float/tap/handle, person, labels (drawTop).
// Labels stay above y 600 or clear of parts and person, and never below y 1370.
