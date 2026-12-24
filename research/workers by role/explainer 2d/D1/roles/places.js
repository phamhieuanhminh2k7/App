// PLACES: every point, size and path. Extends S (shared sheet). Numbers come from S.geo, nothing is re-invented.
S.pts = {};
const P = S.pts, G = S.geo;

const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);

// polyline helpers (used for the pipe centre line)
const segLens = pts => pts.slice(1).map((p, i) => dist(pts[i], p));
const pathLen = pts => segLens(pts).reduce((a, b) => a + b, 0);
const pathAt = (pts, k) => {                       // point at fraction k (0..1) along the path
  const L = segLens(pts), total = pathLen(pts);
  let d = Math.max(0, Math.min(1, k)) * total;
  for (let i = 0; i < L.length; i++) {
    if (d <= L[i]) { const f = L[i] ? d / L[i] : 0; const a = pts[i], b = pts[i + 1];
      return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
    d -= L[i];
  }
  return pts[pts.length - 1];
};

// ---------- TANK ----------
P.tank = {
  x0: G.tank.x0, y0: G.tank.y0, x1: G.tank.x1, y1: G.tank.y1,
  shell: 12,
  innerX0: G.tank.x0 + 12,          // 352
  innerX1: G.tank.x1 - 12,          // 768 (right wall inside)
  innerY0: G.tank.y0 + 12,          // 582
  floorY: G.tank.y1 - 12,           // 940
};
P.tankWater = G.tankWater;                                  // level() polygon, floor y 940
P.tankSurf = k => G.surf(G.tankWater, k);                   // full 685.5, low 882.4

// ---------- FLOAT ----------
// the ball's centre sits ON the water surface; rod runs from the tap body to the ball's middle
P.float = {
  x: G.floatX, y: null, r: G.floatR,
  yAt: k => P.tankSurf(k),
  bottomAt: k => P.tankSurf(k) + G.floatR,            // low: 882.4 + 38 = 920.4 (sheet: 920)
};
P.floatRod = k => [G.tap.body, [G.floatX, P.float.yAt(k)]];

// ---------- TAP ----------
P.tap = {
  body: G.tap.body,                                    // [750, 622]
  mouth: G.tap.mouth,                                  // [738, 650]
  wallX: P.tank.innerX1,                               // 768
};
P.tapflowAt = k => [G.tap.mouth[0], P.tankSurf(k)];    // water falls from the mouth down to the surface

// ---------- HANDLE ----------
P.handle = {
  pivot: G.pivot,                                      // [340, 640]
  tipLen: G.tipLen, leverLen: G.leverLen, turnDeg: G.turnDeg,
  tipAt: turn => G.handleTip(turn),                    // rest [260,640], turn 1 ~[263.9,664.7]
  leverAt: turn => G.leverEnd(turn),                   // rest [470,640], turn 1 ~[463.6,599.8]
};

// ---------- FLAP ----------
P.flap = {
  hinge: G.flap.hinge,                                 // [510, 934]
  len: G.flap.len, h: G.flap.h, openDeg: G.flap.openDeg,
  closedFree: [G.flap.hinge[0] - G.flap.len, G.flap.hinge[1]],   // [430, 934] lies over the neck x 430..510
  endAt: up => {                                       // free end of the flap, up 0..1
    const a = up * G.flap.openDeg * Math.PI / 180;
    return [G.flap.hinge[0] - G.flap.len * Math.cos(a), G.flap.hinge[1] - G.flap.len * Math.sin(a)];
  },
  ringAt: up => G.flapRing(up),                        // chain hangs here; closed [470,927], open ~[502.9,894.0]
  bottomY: G.flap.hinge[1] + G.flap.h / 2,             // 941, 1 into the floor 940: sits on it
};

// ---------- CHAIN ----------
// from the lever end to the flap ring; its taut length is the distance at full pull
P.chain = {
  from: turn => G.leverEnd(turn),
  to: up => G.flapRing(up),
  tautLen: dist(G.leverEnd(1), G.flapRing(1)),        // ~296.8; shorter spans sag as slack
};

// ---------- BOWL ----------
P.bowl = {
  poly: G.bowl,                                        // inside, also the level() polygon
  outer: G.bowlOuter,
  topY: 1020, floorY: 1220,
  surfAt: k => G.surf(G.bowl, k),                      // rest 1099.5, high 1051.6, low 1199.8
  restY: G.surf(G.bowl, G.levels.bowlRest),
};
P.neck = { x0: G.neck.x0, x1: G.neck.x1, y0: G.neck.y0, y1: G.neck.y1 };   // 430..510, 940..1025

// ---------- PIPE (the trap) ----------
P.pipe = {
  line: G.pipe,                                        // centre line, starts inside the bowl
  w: G.pipeW,                                          // 60
  waterW: G.pipeW - 12,                                // 48
  start: G.pipe[0],                                    // [595, 1190]
  end: G.pipe[G.pipe.length - 1],                      // [860, 1360]
  len: pathLen(G.pipe),                                // ~578
  at: k => pathAt(G.pipe, k),                          // point at fraction k along the centre line
  innerBottomY: 1070 + G.pipeW / 2,                    // 1100, the bend's inner bottom
  rest: G.levels.pipeRest,                             // 0.25 stands in the first rise
  full: G.levels.pipeFull,                             // 1
};

// ---------- PERSON ----------
P.person = {
  x: G.person.x, y: G.person.y, h: G.person.h,         // x 180, feet 1340, height 760
  topY: G.person.y - G.person.h,                       // 580
  faces: 1,                                            // faces right
  handAt: push => G.handleTip(push),                   // hand goes to the handle tip
};

// ---------- ARITHMETIC CHECKS (booleans; all must be true) ----------
P.check = {
  // handle: pivot to tip 80, pivot to lever end 130, at rest and at full turn
  tipLenRest: Math.abs(dist(P.handle.pivot, P.handle.tipAt(0)) - 80) < .01,
  tipLenFull: Math.abs(dist(P.handle.pivot, P.handle.tipAt(1)) - 80) < .01,
  leverLenRest: Math.abs(dist(P.handle.pivot, P.handle.leverAt(0)) - 130) < .01,
  leverLenFull: Math.abs(dist(P.handle.pivot, P.handle.leverAt(1)) - 130) < .01,
  // closed flap ring is [470,927] and the flap lies from x 430 to 510 over the neck
  ringClosed: Math.abs(P.flap.ringAt(0)[0] - 470) < .01 && Math.abs(P.flap.ringAt(0)[1] - 927) < .01,
  flapOverNeck: P.flap.closedFree[0] === P.neck.x0 && P.flap.hinge[0] === P.neck.x1,
  flapOnFloor: Math.abs(P.flap.bottomY - P.tank.floorY) <= 1,
  // float: rides on the water surface; low bottom 920 sits above the floor 940
  floatLowBottom: Math.abs(P.float.bottomAt(G.levels.tankLow) - 920) < .5,
  floatAboveFloor: P.float.bottomAt(G.levels.tankLow) < P.tank.floorY,
  floatInTank: P.float.x - G.floatR >= P.tank.innerX0 && P.float.x + G.floatR <= P.tank.innerX1,
  // tap sits on the right wall: body and mouth inside the tank, rod ends in the float
  tapInside: P.tap.body[0] < P.tap.wallX && P.tap.mouth[0] < P.tap.wallX,
  floatRodMeetsBall: Math.abs(dist(P.floatRod(G.levels.tankFull)[1], G.tap.body) - dist(G.tap.body, [G.floatX, P.tankSurf(G.levels.tankFull)])) < .01,
  // water stays inside its shape
  tankWaterInside: P.tankWater.every(([x, y]) => x >= P.tank.innerX0 && x <= P.tank.innerX1 && y >= P.tank.innerY0 && y <= P.tank.floorY),
  bowlWaterInside: P.bowl.poly.every(([x, y]) => x >= 350 && x <= 640 && y >= 1020 && y <= 1220),
  // bowl rest level equals the bend's inner bottom (1100 within .5)
  restAtBend: Math.abs(P.bowl.restY - P.pipe.innerBottomY) <= .5,
  // neck joins tank floor to bowl top
  neckJoinsTank: P.neck.y0 === P.tank.floorY,
  neckJoinsBowl: P.neck.y1 > P.bowl.topY,
  // the pipe starts inside the bowl: bowl right edge at y 1190 is x 605, start x 595
  pipeStartsInBowl: P.pipe.start[0] < 605 && P.pipe.start[1] > P.bowl.topY,
  // chain at full pull is the taut length; rest span is shorter, so it sags
  chainRestShorter: dist(P.chain.from(0), P.chain.to(0)) < P.chain.tautLen,
  // person stands on the ground line, the handle tip is in reach
  personOnGround: P.person.y === G.groundY,
  handInReach: dist([P.person.x, P.person.y - P.person.h * .6], P.handle.tipAt(0)) < P.person.h,
  // no part reaches the subtitle band 1385..1515
  clearOfSubtitles: P.pipe.end[1] < 1385 && G.groundY < 1385,
};
