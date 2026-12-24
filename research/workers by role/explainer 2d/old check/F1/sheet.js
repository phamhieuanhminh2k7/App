// SHARED SHEET. Assign only to S. Heights: y DOWN; everything above y 1370; x 40..1040.
S.col = {
  water: "#2f9fd8",            // the one blue for ALL water
  tankWall: "#dfe6ec",
  bowl: "#f4f7f9",
  pipe: "#c9d1d8",
  handle: "#8a939b",
  chain: "#6b737b",
  flap: "#3c4a57",
  float: "#f2a33a",
  tap: "#9aa4ad",
  ground: "#7cc36a",
  skin: "#f1c6a0",
  hair: "#3a2a20",
  shirt: "#e8604c",
  label: "#1d2b36",
  skyTop: "#8cc6ea",
  skyBottom: "#dff0f7"
};

S.geo = {
  ground: 1340,
  // tank: open box, glass points run clockwise from top-left
  tank: { x0: 140, y0: 400, x1: 500, y1: 660 },
  tankPts: [[140, 400], [500, 400], [500, 660], [140, 660]],
  // bowl: outline shape, top at y 780
  bowl: [[110, 780], [530, 780], [500, 930], [470, 1000], [170, 1000], [140, 930]],
  // trap: centre line starts inside the bowl's bottom and goes over a bend
  pipe: { w: 70, pts: [[400, 990], [400, 1120], [560, 1120], [560, 1010], [720, 1010], [720, 1250]] },
  // handle pivot on the tank's right side and arm end
  handle: { px: 520, py: 470, ex: 585, ey: 440 },
  // chain runs from the handle arm end to the flap
  chain: { from: [585, 440], to: [330, 640] },
  // flap lies on the tank floor (bottom edge = tank y1 = 660)
  flap: { x: 320, y: 650, w: 130, h: 20 },
  float: { x: 430, r: 26 },
  tap: { x: 180, y: 372 },          // on the tank's wall, above the top edge
  person: { x: 880 }
};

// STATE: fullness and positions by second t (narrator's seconds)
S.tankK = t => 1 - 0.65 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.2);
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.2, 13.9));
S.flapUp = t => ease(t, 3.6, 4.4) * (1 - ease(t, 14.2, 15.6));
S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.4, 6.4));
S.tapOpen = t => ease(t, 14.0, 14.6) * (1 - ease(t, 19.0, 19.6));

// float centre sits ON the tank water surface, same formula as level()
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};
