// MOTION: the state of the toilet at second t, drawn part by part.
// The clock role reads S.k; the sheet names these numbers S.geo.k (same object as S.pts.k).
S.k = S.k || S.geo.k;

// Colour: every water part uses S.col.water, the one blue the sheet fixes (#3fa9e6).
// Sheet levels are kept as given (tankFull 0.66 gives a surface near y 725, not 627).

// Tank level for this file. Same rule as the clock (full at rest, drains 6.0-8.4 s),
// but the refill runs 15.5-19.0 s so that the rise falls inside line 7 (17.2-19.6 s).
function myTankK(t) {
  const bottom = S.geo.tank.water[2][1];
  const top = S.geo.tank.water[0][1];
  const mid = (S.geo.tank.y0 + S.pts.tank.floorY) / 2;
  const full = (bottom + 14 - mid) / (bottom - top + 28);   // about 0.519
  const low = S.k.tankLow;
  return full
    - (full - low) * ease(t, 6.0, 8.4)
    + (full - low) * ease(t, 15.5, 19.0);
}

function draw(g, t) {
  const k = S.handleTurn(t);
  const tankK = myTankK(t);
  const bowlK = S.bowlK(t);
  const pipeK = S.pipeK(t);
  // tap opens 14.3-14.6, stops as the tank becomes full (about 19.0)
  const tapOpen = ease(t, 14.3, 14.6) * (1 - ease(t, 18.9, 19.0));
  const surfaceY = S.geo.levelY(S.geo.tank.water, tankK);   // moves with tankK
  const floatY = surfaceY;                                   // float rides on the tank surface
  const up = S.flapUp(t);
  const pour = ease(t, 6.0, 8.4);

  S.art.back(g);
  // the whole person is moved 60 px left so that the pushing pose stays inside the frame
  g.at({ x: -60 }, g => S.art.person(g, t, k));
  S.art.tank(g);

  // tank water: its own top edge at surfaceY, so the top really moves
  g.at({ id: "tankwater" }, g => {
    g.shape([[142, surfaceY], [468, surfaceY], [468, 920], [142, 920]], { fill: S.col.water, line: 0 });
  });

  S.art.bowl(g);
  S.art.pipe(g);
  S.art.pipewater(g, pipeK, t);
  S.art.bowlwater(g, bowlK, pour * (1 - ease(t, 11.8, 12.4)), t);
  S.art.float(g, floatY);
  S.art.tap(g, tapOpen);
  S.art.tapflow(g, tapOpen, surfaceY, t);
  S.art.flap(g, up);
  S.art.chain(g, k, up);
  S.art.handle(g, k);
}

function drawTop(g, t) {
  const labels = [
    { at: [1, 3.2], text: "Push", pos: [700, 420] },
    { at: [3.4, 5.6], text: "Flap lifts", pos: [330, 420] },
    { at: [8.8, 11.4], text: "Pipe sucks", pos: [330, 420] },
    { at: [14.3, 16.8], text: "Float drops", pos: [330, 560] },
    { at: [17.2, 19.6], text: "Float rises", pos: [330, 560] }
  ];
  labels.forEach(L => {
    if (t >= L.at[0] && t <= L.at[1]) {
      g.at({ id: "label" }, g => g.text(L.text, L.pos[0], L.pos[1], { size: 64, color: S.col.ink, plate: "#ffffff" }));
    }
  });
}
