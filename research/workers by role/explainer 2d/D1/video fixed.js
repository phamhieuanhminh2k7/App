globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET: places, colours, names. No timing here. y is DOWN. Each S.art.X draws inside g.at({ id: "X" }, ...) in picture numbers.
S.col = {
  water: "#3f9fe0", wall: ["#f6ecd9", "#eadcc2"], floor: "#b98a62", china: "#ffffff", inside: "#dce6ea", line: "#3b4652",
  metal: "#aeb9c2", chain: "#6b747d", flap: "#d9534a", float: "#f2a33a", shirt: "#4f9d69", hair: "#4a2f22", skin: "#f0b893", text: "#2b2b33",
};
S.geo = {
  groundY: 1340,
  tank: { x0: 340, y0: 570, x1: 780, y1: 952 },                        // outer shell, 12 thick; open cut view
  tankWater: [[352, 610], [768, 610], [768, 940], [352, 940]],         // level() polygon; floor y 940
  neck: { x0: 430, x1: 510, y0: 940, y1: 1025 },                       // drain channel tank -> bowl (part of the bowl drawing)
  bowl: [[350, 1020], [640, 1020], [640, 1090], [610, 1180], [590, 1220], [470, 1220], [390, 1170]], // inside, also level() polygon
  bowlOuter: [[332, 1008], [662, 1008], [662, 1095], [625, 1200], [600, 1245], [580, 1340], [420, 1340], [430, 1235], [370, 1180]],
  pipe: [[595, 1190], [660, 1190], [730, 1070], [800, 1070], [860, 1190], [860, 1360]], // centre line, starts inside the bowl
  pipeW: 60,                                                           // inner bottom of the bend is y 1100
  pivot: [340, 640], tipLen: 80, leverLen: 130, turnDeg: 18,
  flap: { hinge: [510, 934], len: 80, h: 14, openDeg: 70 },            // closed: lies on the floor from x 430 to 510, over the neck
  floatX: 680, floatR: 38,
  tap: { body: [750, 622], mouth: [738, 650] },                        // on the tank's right wall (x 768); float rod goes body -> float middle
  person: { x: 180, y: 1340, h: 760 },                                 // faces right; hand goes to handleTip(turn)
  levels: { tankFull: 0.75, tankLow: 0.2, bowlRest: 0.59, bowlHigh: 0.8, bowlLow: 0.15, pipeRest: 0.25, pipeFull: 1 },
};
// water surface y, exactly as level() computes it
S.geo.surf = (pts, k) => {
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};
// tank: full 685.5, low 882.4 (float bottom 920, above floor 940). bowl: rest 1099.5 (= bend), high 1052, low 1200.
// turn 0..1: outer tip goes down, inner lever end goes up (rest [260,640] and [470,640])
S.geo.handleTip = turn => {
  const a = turn * S.geo.turnDeg * Math.PI / 180;
  return [340 - 80 * Math.cos(a), 640 + 80 * Math.sin(a)];
};
S.geo.leverEnd = turn => {
  const a = turn * S.geo.turnDeg * Math.PI / 180;
  return [340 + 130 * Math.cos(a), 640 - 130 * Math.sin(a)];
};
// up 0..1: middle of the flap, where the chain's lower end hangs (closed [470,927])
S.geo.flapRing = up => {
  const a = up * S.geo.flap.openDeg * Math.PI / 180;
  return [510 - 40 * Math.cos(a) - 7 * Math.sin(-a), 934 - 40 * Math.sin(a) - 7 * Math.cos(a)];
};
// CHAIN: from leverEnd(turn) to flapRing(up). Clock keeps flapUp and handleTurn moving together while the handle is pushed;
// after the handle returns the flap may stay up: the chain then sags (slack curve).
// DRAWINGS define, MOTION calls in this order (far to near):
// S.art.room(g)  S.art.pipe(g)  S.art.pipewater(g, k, t)  S.art.bowl(g)  S.art.bowlwater(g, k, pour, t)
// S.art.tank(g)  S.art.tankwater(g, k)  S.art.tap(g, open)  S.art.tapflow(g, open, surfaceY, t)  S.art.float(g, y)
// S.art.flap(g, up)  S.art.chain(g, turn, up)  S.art.handle(g, turn)  S.art.person(g, t, push)
// pipewater: fill the centre line from its start to fraction k (width pipeW - 12); rest 0.25 stands in the first rise.
// bowlwater: pour 0..1 = stream from [470,952] down to the bowl surface, drawn inside bowlwater (MOTION: pour > 0 while tank drains).
// pipe: empty pipe only. float: ball plus rod to tap.body. tapflow: from tap.mouth straight down to surfaceY, nothing if open = 0.
// person: push 0..1 = arm reaching to handleTip(push). Labels: keep y 250..520 or beside parts, never y 1385..1515.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["places"] = draw; if (typeof drawTop === 'function') __top["places"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
// ===== CLOCK: what happens when (seconds from the narrator's lines) =====
// clk: smooth 0..1 step between seconds a and b (smoothstep); 0 before a, 1 after b
const clk = (t, a, b) => {
  if (t <= a) return 0;
  if (t >= b) return 1;
  const u = (t - a) / (b - a);
  return u * u * (3 - 2 * u);
};

// tank: full = halfway from the rim (inner top y 582) to the floor (y 940) = 761.
// The water surface is y = 954 - k * 358 (level() with polygon top 610, bottom 940), so k = (954 - 761) / 358.
const TANK_FULL = 193 / 358;   // about 0.5391; surface at y 761
// line 3 (6.0-8.3): the tank drains to 0.45, so the float visibly drops in line 3 too
// line 6 (14.3-15.3): drains to low 0.2 as the float drops; refills to full (15.5-19.4)
S.tankK = t =>
  TANK_FULL
  - (TANK_FULL - 0.45) * clk(t, 6.0, 8.3)
  - 0.25 * clk(t, 14.3, 15.3)
  + (TANK_FULL - 0.2) * clk(t, 15.5, 19.4);

// bowl: rest 0.59; rises to high 0.8 within line 3 (6.0-8.3); drains to low 0.15 (line 5, 11.8-13.9); refills to rest (line 7)
S.bowlK = t => 0.59 + 0.21 * clk(t, 6.0, 8.3) - 0.65 * clk(t, 11.8, 13.9) + 0.44 * clk(t, 16.8, 19.6);

// pipe: rest 0.25; fills to 1 over line 4 (8.8-11.4); held full; empties back to rest as it is pulled away (12.4-13.9)
S.pipeK = t => 0.25 + 0.75 * clk(t, 8.8, 11.4) - 0.75 * clk(t, 12.4, 13.9);

// flap: closed 0; lifted by the handle across line 2 (3.2-5.0); stays up while water flows; closed again in line 6 (14.2-15.0)
S.flapUp = t => clk(t, 3.2, 5.0) - clk(t, 14.2, 15.0);

// handle: rest 0; pushed at the start of line 2 (3.0-3.5), held, returns to rest at the end of line 2 (5.1-5.6)
S.handleTurn = t => clk(t, 3.0, 3.5) - clk(t, 5.1, 5.6);

// tap: closed until the float drops; opens at 14.0-14.6 (pours from 14.0), closes when the tank is full again (18.9-19.4)
S.tapOpen = t => clk(t, 14.0, 14.6) - clk(t, 18.9, 19.4);

// float: the y of the ball's middle = the tank water's surface for the current tank level, as level() computes it
S.floatY = t => S.geo.surf(S.geo.tankWater, S.tankK(t));

if (typeof draw === 'function') __d["clock"] = draw; if (typeof drawTop === 'function') __top["clock"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
// ===== DRAWINGS: how each part LOOKS. Each S.art.X draws inside its own named group. =====
// Colours from S.col; places from S.pts / S.geo. No timing here.

S.art = S.art || {};

// ---------- ROOM (backdrop, not a named part) ----------
S.art.room = g => {
  g.fill([S.col.wall[0], S.col.wall[1]]);
  g.ground(S.geo.groundY, S.col.floor, { hill: 0 });
};

// ---------- TANK (open cut-view shell, 12 thick) ----------
S.art.tank = g => {
  g.at({ id: "tank" }, g => {
    const t = S.pts.tank;
    // inner air space (behind the water)
    g.rect((t.innerX0 + t.innerX1) / 2, (t.innerY0 + t.floorY) / 2,
      t.innerX1 - t.innerX0, t.floorY - t.innerY0, { fill: S.col.inside, line: 0 });
    // left, right and floor walls (open at the top, cut view)
    g.shape([[t.x0, t.y0], [t.x0 + t.shell, t.y0], [t.x0 + t.shell, t.y1], [t.x0, t.y1]], { fill: S.col.wall[1], line: 0 });
    g.shape([[t.x1 - t.shell, t.y0], [t.x1, t.y0], [t.x1, t.y1], [t.x1 - t.shell, t.y1]], { fill: S.col.wall[1], line: 0 });
    g.shape([[t.x0, t.y1 - t.shell], [t.x1, t.y1 - t.shell], [t.x1, t.y1], [t.x0, t.y1]], { fill: S.col.wall[1], line: 0 });
    // outline of the shell
    g.line([[t.x0, t.y0], [t.x0, t.y1], [t.x1, t.y1], [t.x1, t.y0]], { w: 6, color: S.col.line });
  });
};

// ---------- TANK WATER (level polygon, k 0..1) ----------
// Note: S.art.tankwater is called with k; it is the water level inside the tank.
S.art.tankwater = (g, k) => {
  g.at({ id: "tankwater" }, g => {
    g.level(S.pts.tankWater, { k: k, color: S.col.water });
  });
};

// ---------- BOWL (china bowl, outer shape with inside drawn over it) ----------
S.art.bowl = g => {
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlOuter, { fill: S.col.china, line: 6, color: S.col.line });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    // drain channel from tank floor to bowl top
    const n = S.pts.neck;
    g.rect((n.x0 + n.x1) / 2, (n.y0 + n.y1) / 2, n.x1 - n.x0, n.y1 - n.y0, { fill: S.col.china, line: 0 });
  });
};

// ---------- BOWL WATER (level polygon; optional pour stream from the tank) ----------
S.art.bowlwater = (g, k, pour, t) => {
  g.at({ id: "bowlwater" }, g => {
    g.level(S.geo.bowl, { k: k, color: S.col.water });
    if (pour > 0) {
      // stream from the neck exit down onto the bowl surface
      const top = [470, 952], bot = [470, S.pts.bowl.surfAt(k)];
      const yEnd = Math.max(top[1], bot[1]) * 1 + 0;
      g.line([top, [470, Math.max(top[1] + 4, Math.min(bot[1], yEnd))]], {
        w: 22 * pour, color: S.col.water, soft: true, draw: pour
      });
    }
  });
};

// ---------- PIPE (empty trap, the bent pipe behind the bowl) ----------
S.art.pipe = g => {
  g.at({ id: "pipe" }, g => {
    g.line(S.pts.pipe.line, { w: S.pts.pipe.w, color: S.col.china, soft: false });
    g.line(S.pts.pipe.line, { w: S.pts.pipe.w + 8, color: S.col.line, line: 0 });
  });
};

// ---------- PIPE WATER (fill the centre line from its start to fraction k) ----------
S.art.pipewater = (g, k, t) => {
  g.at({ id: "pipewater" }, g => {
    const kk = Math.max(0, Math.min(1, k));
    if (kk <= 0) return;
    const end = S.pts.pipe.at(kk);
    const run = S.pts.pipe.line.filter((p, i) => {
      // keep the points of the centre line that lie before the fill front
      return pathLenUpTo(S.pts.pipe.line, p) <= kk * S.pts.pipe.len;
    });
    run.push(end);
    g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });
};

// helper: arc length from the start of the centre line to point p (nearest vertex)
function pathLenUpTo(line, p) {
  let acc = 0;
  for (let i = 0; i < line.length; i++) {
    if (line[i] === p) return acc;
    if (i > 0) acc += dist(line[i - 1], line[i]);
  }
  return acc;
}

// ---------- FLOAT (ball plus rod to the tap body) ----------
// up: no argument; y = the ball's middle (sits on the water surface)
S.art.float = (g, y) => {
  g.at({ id: "float" }, g => {
    const cx = S.pts.float.x;
    g.line([S.pts.floatRod(S.geo.levels.tankFull)[0], [cx, y]], { w: 8, color: S.col.metal, soft: true });
    g.circle(cx, y, S.pts.float.r, { fill: S.col.float, line: 4, color: S.col.line });
  });
};

// ---------- TAP (body on the tank's right wall, with a mouth) ----------
S.art.tap = (g, open) => {
  g.at({ id: "tap" }, g => {
    const b = S.pts.tap.body, m = S.pts.tap.mouth;
    g.circle(b[0], b[1], 22, { fill: S.col.metal, line: 4, color: S.col.line });
    g.rect(m[0] - 6, (b[1] + m[1]) / 2, 14, m[1] - b[1] + 10, { fill: S.col.metal, line: 0 });
    g.circle(m[0], m[1], 9, { fill: S.col.chain, line: 0 });
  });
};

// ---------- TAP FLOW (water from the mouth down to the surface; only while open) ----------
S.art.tapflow = (g, open, surfaceY, t) => {
  g.at({ id: "tapflow" }, g => {
    if (open <= 0) return;
    const m = S.pts.tap.mouth;
    const len = Math.max(0, surfaceY - m[1]);
    g.line([m, [m[0], m[1] + len]], { w: 12 * open, color: S.col.water, soft: true });
  });
};

// ---------- FLAP (rubber flap on the neck, hinged at the right) ----------
S.art.flap = (g, up) => {
  g.at({ id: "flap" }, g => {
    const hinge = S.pts.flap.hinge;
    const end = S.pts.flap.endAt(up);
    const h = S.pts.flap.h;
    const mid = [(hinge[0] + end[0]) / 2, (hinge[1] + end[1]) / 2];
    const ang = Math.atan2(end[1] - hinge[1], end[0] - hinge[0]);
    g.line([hinge, end], { w: h, color: S.col.flap, soft: true });
    g.circle(hinge[0], hinge[1], h / 2, { fill: S.col.flap, line: 0 });
  });
};

// ---------- CHAIN (from the lever end to the flap ring) ----------
S.art.chain = (g, turn, up) => {
  g.at({ id: "chain" }, g => {
    const a = S.pts.chain.from(turn), b = S.pts.chain.to(up);
    const L = dist(a, b);
    const sag = L < S.pts.chain.tautLen ? (S.pts.chain.tautLen - L) * 0.5 : 0;
    const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + sag];
    g.line([a, mid, b], { w: 6, color: S.col.chain, soft: true });
    const n = 9;
    for (let i = 1; i < n; i++) {
      const f = i / n;
      const x = (1 - f) * (1 - f) * a[0] + 2 * (1 - f) * f * mid[0] + f * f * b[0];
      const y = (1 - f) * (1 - f) * a[1] + 2 * (1 - f) * f * mid[1] + f * f * b[1];
      g.circle(x, y, 5, { fill: S.col.chain, line: 0 });
    }
  });
};

// ---------- HANDLE (pivot lever with tip outside and lever end inside) ----------
S.art.handle = (g, turn) => {
  g.at({ id: "handle" }, g => {
    const p = S.pts.handle.pivot;
    const tip = S.pts.handle.tipAt(turn);
    const lev = S.pts.handle.leverAt(turn);
    g.line([tip, p, lev], { w: 16, color: S.col.metal, soft: true });
    g.circle(p[0], p[1], 14, { fill: S.col.chain, line: 0 });
    g.circle(tip[0], tip[1], 12, { fill: S.col.metal, line: 0 });
  });
};

// ---------- PERSON (drawn figure, faces right; hand reaches the handle tip at push) ----------
S.art.person = (g, t, push) => {
  g.at({ id: "person" }, g => {
    const P_ = S.pts.person;
    g.man({
      x: P_.x, y: P_.y, h: P_.h, shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      style: "long", turn: .3,
      do: [push > 0 ? push(push, t) : push(0, t)],
    });
  });
};

if (typeof draw === 'function') __d["drawings"] = draw; if (typeof drawTop === 'function') __top["drawings"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["drawings"] = e.message; }
try { (() => {
// ===== MOTION: put the parts together for second t =====

// Helper used by the drawing file's arc-length code. Defined only if no other file has it.
if (typeof dist === "undefined") {
  globalThis.dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
}

// pour: the stream from the tank into the bowl runs during line 3 (6.0-8.6)
const pourK = t => ease(t, 6.0, 6.4) * (1 - ease(t, 8.0, 8.6));

// Person walks a little during line 1 (0.3-2.6): 0 at the start and end, peak in the middle
const personMove = t => {
  const u = Math.max(0, Math.min(1, (t - 0.3) / 2.3));
  return Math.sin(Math.PI * u);
};

// Trap centre line cut at the ground line (y 1340), so the pipe stroke stays above y 1385.
const PIPE_CUT = G.pipe.slice(0, 5).concat([[860, 1340]]);

const cutLen = pts => {
  let a = 0;
  for (let i = 1; i < pts.length; i++) a += dist(pts[i - 1], pts[i]);
  return a;
};

// the part of the cut centre line from its start to fraction k (k 0..1)
const cutFill = k => {
  const total = cutLen(PIPE_CUT);
  let d = Math.max(0, Math.min(1, k)) * total;
  const out = [PIPE_CUT[0]];
  for (let i = 1; i < PIPE_CUT.length; i++) {
    const L = dist(PIPE_CUT[i - 1], PIPE_CUT[i]);
    if (d >= L) {
      out.push(PIPE_CUT[i]);
      d -= L;
    } else {
      const f = L ? d / L : 0;
      const a = PIPE_CUT[i - 1], b = PIPE_CUT[i];
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
};

// Tank water: level() is a top-level kit function, called with the group g
S.art.tankwater = (g, k) => {
  g.at({ id: "tankwater" }, g => {
    level(g, S.pts.tankWater, { k: k, color: S.col.water });
  });
};

// Bowl water: level() plus the pour stream
S.art.bowlwater = (g, k, pour, t) => {
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: k, color: S.col.water });
    if (pour > 0) {
      const top = [470, 952];
      const surfY = S.pts.bowl.surfAt(k);
      const bot = [470, Math.max(top[1] + 4, surfY)];
      g.line([top, bot], { w: 22 * pour, color: S.col.water, soft: true, draw: pour });
    }
  });
};

// Pipe: empty trap, cut at the ground line so it stays above y 1385
S.art.pipe = g => {
  g.at({ id: "pipe" }, g => {
    g.line(PIPE_CUT, { w: S.pts.pipe.w + 8, color: S.col.line, soft: false });
    g.line(PIPE_CUT, { w: S.pts.pipe.w, color: S.col.china, soft: false });
  });
};

// Pipe water: fills the cut centre line from its start to fraction k
S.art.pipewater = (g, k, t) => {
  g.at({ id: "pipewater" }, g => {
    const kk = Math.max(0.01, Math.min(1, k));
    const run = cutFill(kk);
    if (run.length < 2) return;
    g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });
};

// Person: walks a little in line 1, then pushes the handle in line 2 (k = handle turn)
S.art.person = (g, t, k) => {
  g.at({ id: "person" }, g => {
    const Q = S.pts.person;
    man(g, {
      x: Q.x + 40 * personMove(t), y: Q.y, h: Q.h,
      shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      style: "long", turn: .3,
      do: [push(k, t)],
    });
  });
};

function draw(g, t) {
  const tk = S.tankK(t);
  const bk = S.bowlK(t);
  const pk = S.pipeK(t);
  const up = S.flapUp(t);
  const turn = S.handleTurn(t);
  const open = S.tapOpen(t);
  const surf = S.pts.tankSurf(tk);

  // backdrop
  S.art.room(g);

  // pipe (empty trap), drawn every second
  g.at({ id: "pipe" }, g => {
    g.line(PIPE_CUT, { w: S.pts.pipe.w + 8, color: S.col.line, soft: false });
    g.line(PIPE_CUT, { w: S.pts.pipe.w, color: S.col.china, soft: false });
  });

  // pipewater, drawn every second (rest level 0.25 or more)
  g.at({ id: "pipewater" }, g => {
    const run = cutFill(Math.max(0.01, Math.min(1, pk)));
    if (run.length >= 2) g.line(run, { w: S.pts.pipe.waterW, color: S.col.water, soft: true });
  });

  // bowl (china bowl with inside and drain channel), drawn every second
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlOuter, { fill: S.col.china, line: 6, color: S.col.line });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    const n = S.pts.neck;
    g.rect((n.x0 + n.x1) / 2, (n.y0 + n.y1) / 2, n.x1 - n.x0, n.y1 - n.y0, { fill: S.col.china, line: 0 });
  });

  S.art.bowlwater(g, bk, pourK(t), t);
  S.art.tank(g);
  S.art.tankwater(g, tk);
  S.art.tap(g, open);
  S.art.tapflow(g, open, surf, t);
  S.art.float(g, S.floatY(t));
  S.art.flap(g, up);
  S.art.chain(g, turn, up);
  S.art.handle(g, turn);
  S.art.person(g, t, turn);
}

function drawTop(g, t) {
  g.label("Cistern", [560, 760], [-120, -330], { at: 0.5 });
  g.label("Lever", [290, 650], [-150, -170], { at: 3.0 });
  g.label("Trap", t2 => S.pts.pipe.at(0.62), [110, -120], { at: 8.8 });
  g.label("Ball", t2 => [S.geo.floatX, S.floatY(t2)], [130, -200], { at: 14.3 });
}

if (typeof draw === 'function') __d["motion"] = draw; if (typeof drawTop === 'function') __top["motion"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["motion"]], [__top, ["motion"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
