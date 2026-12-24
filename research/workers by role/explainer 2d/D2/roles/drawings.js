// ===== role "drawings": how each part LOOKS (uses S.pts and S.col only) =====
const G = S.geo, C = S.col, P = S.pts;
S.art = S.art || {};
const A = S.art;

// ground: the earth from the ground line to the bottom and both edges
A.ground = g => {
  g.shape([[0, P.groundY], [1080, P.groundY], [1080, 1920], [0, 1920]], { fill: "#7cc36a", line: 0 });
};

// tank: cut-open box. Shell around, light inside. Water is drawn on top by tankwater.
A.tank = g => g.at({ id: "tank" }, g => {
  const T = G.tank, e = 18;
  g.shape([[T.x0 - e, T.y0 - e], [T.x1 + e, T.y0 - e], [T.x1 + e, T.y1 + e], [T.x0 - e, T.y1 + e]],
    { fill: C.metal, line: 0 });
  g.shape(P.tank.pts, { fill: C.inside, line: 0 });
});

// tankwater: the water rectangle from its surface down to the tank floor
A.tankwater = (g, k) => g.at({ id: "tankwater" }, g => {
  g.shape(P.tankWater(k), { fill: C.water, line: 0 });
});

// bowl: the china bowl, with the short neck from the tank floor into its top
A.bowl = g => g.at({ id: "bowl" }, g => {
  g.shape(P.neck, { fill: C.china });
  g.shape(P.bowl, { fill: C.china });
});

// bowlwater: the bowl water up to its surface; pour 0..1 = a thin stream down the neck
A.bowlwater = (g, k, pour) => g.at({ id: "bowlwater" }, g => {
  const pts = P.bowlWater(k);
  if (pts.length > 2) g.shape(pts, { fill: C.water, line: 0 });
  if (pour > 0.001) {
    const w = 30 * pour, cx = (G.neck.x0 + G.neck.x1) / 2;
    g.shape([[cx - w / 2, G.neck.y0], [cx + w / 2, G.neck.y0], [cx + w / 2, G.neck.y1], [cx - w / 2, G.neck.y1]],
      { fill: C.water, line: 0 });
  }
});

// pipe: the bent trap as a thick pale tube, behind the bowl
A.pipe = g => g.at({ id: "pipe" }, g => {
  g.line(P.pipe, { w: P.pipeW, color: C.pipe });
});

// pipewater: water filling the tube from the bowl end (k = fraction of the tube's length)
A.pipewater = (g, k, t) => g.at({ id: "pipewater" }, g => {
  if (k <= 0.001) return;
  g.shape(P.pipeWater(k), { fill: C.water, line: 0 });
});

// handle: one rigid lever through the right wall, with its pivot
A.handle = (g, turn) => g.at({ id: "handle" }, g => {
  g.line(P.handleLine(turn), { w: 22, color: C.handle });
  g.circle(G.pivot[0], G.pivot[1], 16, { fill: C.metal });
});

// chain: from the handle's inner end down to the flap tip (sags when slack)
A.chain = (g, turn, up) => g.at({ id: "chain" }, g => {
  g.line(P.chainPts(turn, up), { w: 8, color: C.chain });
});

// flap: a rubber flap hinged on the tank floor; closed it lies over the outlet
A.flap = (g, up) => g.at({ id: "flap" }, g => {
  const [h, tip] = P.flap(up);
  g.line([h, tip], { w: 16, color: C.flap });
  g.circle(h[0], h[1], 7, { fill: C.metal });
});

// float: a ball riding on the water surface, with its rod up to the tap lever
A.float = (g, y) => g.at({ id: "float" }, g => {
  const x = G.floatX, r = G.floatR;
  g.line([[x, y - r], [x, G.tapWall[1]], P.tapLever], { w: 8, color: C.metal });
  g.circle(x, y, r, { fill: C.float });
});

// tap: fixed to the left wall, with its spout and a short lever
A.tap = (g, open) => g.at({ id: "tap" }, g => {
  g.line(P.tap.spout, { w: 18, color: C.metal });
  g.circle(G.tapWall[0], G.tapWall[1], 12, { fill: C.metal });
  g.line([P.tapLever, [P.tapLever[0], P.tapLever[1] - 26]], { w: 10, color: C.metal });
});

// tapflow: the stream from the tap mouth down to the water surface, only while open
A.tapflow = (g, t, open, surfaceY) => g.at({ id: "tapflow" }, g => {
  if (open <= 0.001) return;
  const x = G.tapMouth[0], top = G.tapMouth[1];
  if (surfaceY <= top) return;
  g.line([[x, top], [x, surfaceY]], { w: 14, color: C.water });
});

// person: the drawn man who pushes the handle; his hand follows the handle turn
A.person = (g, t, turn) => man(g, {
  id: "person",
  x: P.person.x, y: P.person.y, h: P.person.h,
  turn: -1,
  shirt: C.shirt, hair: C.hair, skin: C.skin,
  style: "long",
  face: { mood: "calm" },
  do: [push(turn, t)]
});
