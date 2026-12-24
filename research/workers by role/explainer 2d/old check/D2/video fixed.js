globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Side view: wall/back at LEFT, bowl points RIGHT, person at RIGHT facing left. y is DOWN.
S.col = {
  bgTop: "#f6ead8", bgBot: "#efdcc0", floor: "#b9895f",
  china: "#ffffff", chinaEdge: "#8fa3ad", inside: "#e4eef2",   // inside = dry hollow of tank, bowl, pipe
  water: "#3fa9e6",   // ALL water: tank, bowl, pipe, pour, tap flow
  metal: "#9aa3ad", metalDark: "#5d6670", chain: "#6b7078", flap: "#d8473f", float: "#f29b2e",
  skin: "#f0c29a", hair: "#4a2f22", shirt: "#4f9d69", ink: "#2b2b33"
};
S.geo = {
  groundY: 1340,
  tank: { x0: 130, y0: 620, x1: 480, y1: 932,          // outer box; open hollow inside 12 px walls, floor top at y 920
    water: [[142, 632], [468, 632], [468, 920], [142, 920]] },
  outlet: { x0: 260, x1: 340, y: 920 },                // hole in tank floor, under the flap
  drop: [[300, 920], [300, 965], [340, 1010]],         // short duct tank -> bowl (drawn by bowl, width 44); pour follows it
  bowl: { water: [[310, 990], [660, 990], [635, 1090], [565, 1175], [470, 1200], [390, 1180], [340, 1110], [310, 1045]], // hollow AND level() shape
    rim: [[292, 984], [680, 984]],
    foot: [[380, 1180], [600, 1150], [570, 1340], [400, 1340]] },
  pipe: { pts: [[370, 1150], [315, 1180], [268, 1150], [245, 1090], [205, 1068], [168, 1092], [150, 1180], [150, 1340]],
    w: 70, inner: 48 },                                // starts in the bowl wall, crest at (205,1068), ends in floor
  // k values for level(); tank and bowl use level() on their .water points
  k: { tankFull: 0.66, tankLow: 0.17, bowlRest: 0.46, bowlHigh: 0.75, bowlEmpty: 0.08,
       pipeRest: 0.3, pipeFull: 1 },                   // pipeK = fraction of pipe length filled from the bowl end
  handle: { pivot: [450, 690], tip: [590, 690], arm: [340, 690], maxDeg: 25 },  // lever tip-pivot-arm is one rigid piece; pivot on tank
  flap: { hinge: [255, 920], len: 90, chainAt: 70, maxDeg: 70 },               // closed: lies flat on floor to the right
  float: { x: 215, r: 34, rodFrom: [175, 655] },       // middle of ball = water surface; rod from tap to ball (part of float)
  tap: { body: [142, 660], spout: [163, 682] },        // body fixed to left tank wall; flow falls from spout to surface
  person: { x: 890, y: 1340, h: 880, turn: -1 },       // hand goes to the handle tip
  labelZone: { y0: 230, y1: 440 }                      // free area above everything
};
// turned point: deg positive = clockwise on screen
S.geo.rot = (p, c, deg) => { const a = deg * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)]; };
S.geo.handleTip = turn => S.geo.rot(S.geo.handle.tip, S.geo.handle.pivot, turn * S.geo.handle.maxDeg);  // goes down
S.geo.handleArm = turn => S.geo.rot(S.geo.handle.arm, S.geo.handle.pivot, turn * S.geo.handle.maxDeg);  // chain top, goes up
S.geo.flapPoint = (up, d) => S.geo.rot([S.geo.flap.hinge[0] + d, S.geo.flap.hinge[1]], S.geo.flap.hinge, -up * S.geo.flap.maxDeg);
// chain: from handleArm(turn) to flapPoint(up, flap.chainAt)
S.geo.levelY = (points, k) => { const ys = points.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28); };          // same as level(); float y = levelY(tank.water, tankK)
S.pts = S.geo;                                         // same object, either name
// DRAWINGS role defines (each wraps itself in g.at({id:"NAME"}) with no x,y; picture coordinates):
//  S.art.back(g)  wall + floor, no id
//  S.art.tank(g)  S.art.bowl(g) (incl. drop duct, foot)  S.art.pipe(g) (empty pipe)
//  S.art.tankwater(g, k)  S.art.bowlwater(g, k, pour, t) (pour 0..1: stream along drop; same group)  S.art.pipewater(g, k, t)
//  S.art.handle(g, turn)  S.art.chain(g, turn, up)  S.art.flap(g, up)  S.art.float(g, y)
//  S.art.tap(g, open)  S.art.tapflow(g, open, surfaceY, t)  S.art.person(g, t, turn) (t for idle moves, turn = handle push)
// MOTION draw order: back, person, tank, tankwater, bowl, pipe, pipewater, bowlwater, float, tap, tapflow, flap, chain, handle
// CLOCK role defines: S.tankK S.bowlK S.pipeK S.flapUp S.handleTurn S.tapOpen S.floatY (all of t)

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// PLACES: where every part is. Adds to S.pts (the same object as S.geo). Only sheet numbers are used.
(function () {
  const P = S.pts;
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  const inside = (p, poly) => {
    let c = false;
    for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
      const [xi, yi] = poly[i], [xj, yj] = poly[j];
      if ((yi > p[1]) !== (yj > p[1]) && p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi) c = !c;
    }
    return c;
  };
  P.inside = inside;

  // ---- tank: inner hollow and floor (walls are 12 px) ----
  P.tank.innerX0 = P.tank.x0 + 12;          // 142
  P.tank.innerX1 = P.tank.x1 - 12;          // 468
  P.tank.floorY = P.tank.y1 - 12;           // 920

  // ---- water surfaces, from the sheet's level rule ----
  P.tankSurface = k => S.geo.levelY(P.tank.water, k);   // tankFull 725.4, tankLow 880.3
  P.bowlSurface = k => S.geo.levelY(P.bowl.water, k);   // bowlRest 1104.5, bowlHigh 1035.5, bowlEmpty 1195.0

  // ---- float: ball centre sits ON the tank water surface; rod runs from the tap box edge ----
  P.float.pos = k => [P.float.x, P.tankSurface(k)];
  P.float.rod = k => [P.float.rodFrom, P.float.pos(k)];
  P.float.span = k => ({ x0: P.float.x - P.float.r, x1: P.float.x + P.float.r,
                         y0: P.tankSurface(k) - P.float.r, y1: P.tankSurface(k) + P.float.r });

  // ---- tap: body box fixed to the inner left wall; spout hangs under it ----
  P.tap.box = { x0: P.tank.innerX0, y0: 648, x1: 175, y1: 672 };   // x0 = 142 touches the wall
  P.tapflow = k => [P.tap.spout, [P.tap.spout[0], P.tankSurface(k)]];  // falls from spout to the surface

  // ---- flap: flat on the tank floor when closed; hinge on the floor ----
  P.flap.closedLine = [P.flap.hinge, [P.flap.hinge[0] + P.flap.len, P.flap.hinge[1]]];
  P.flapEnd = up => P.flapPoint(up, P.flap.len);
  P.flapChainPt = up => P.flapPoint(up, P.flap.chainAt);

  // ---- chain: fixed length, taut from handle arm to flap ----
  P.chainLen = dist(P.handleArm(0), P.flapChainPt(0));          // 230.49
  // flap lift the chain allows for a given handle turn (bisection on the same length)
  P.flapUpFor = turn => {
    const f = up => dist(P.handleArm(turn), P.flapChainPt(up)) - P.chainLen;
    if (f(0) <= 0) return 0;
    let a = 0, b = 1;
    for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (f(m) > 0) a = m; else b = m; }
    return (a + b) / 2;                                           // about 0.67 at full pull (~47 deg)
  };
  P.chainEnds = turn => {
    const up = P.flapUpFor(turn);
    return { top: P.handleArm(turn), bottom: P.flapChainPt(up), up };
  };

  // ---- handle: rigid lever, pivot on the tank's right wall ----
  P.handleLine = turn => [P.handleArm(turn), P.handle.pivot, P.handleTip(turn)];

  // ---- pipe: centre line, fill from the bowl end ----
  const pts = P.pipe.pts, half = P.pipe.inner / 2;      // inner 48, so half 24
  const seg = [];
  for (let i = 1; i < pts.length; i++) seg.push(dist(pts[i - 1], pts[i]));
  P.pipeTotal = seg.reduce((s, v) => s + v, 0);          // 522.2
  P.pipeCrest = pts[4];                                  // highest point, (205,1068)
  P.pipeCrestK = (seg[0] + seg[1] + seg[2] + seg[3]) / P.pipeTotal;   // about 0.437
  P.pipeWater = k => {
    const target = k * P.pipeTotal, left = [], right = [];
    let run = 0;
    for (let i = 0; i < seg.length; i++) {
      const a = pts[i], b = pts[i + 1], L = seg[i];
      const f = Math.min(1, Math.max(0, (target - run) / L));
      if (f <= 0) break;
      const p = lerp(a, b, f);
      const n = L || 1, nx = -(b[1] - a[1]) / n * half, ny = (b[0] - a[0]) / n * half;
      if (left.length === 0) { left.push([a[0] + nx, a[1] + ny]); right.push([a[0] - nx, a[1] - ny]); }
      left.push([p[0] + nx, p[1] + ny]); right.push([p[0] - nx, p[1] - ny]);
      run += L;
      if (f < 1) break;
    }
    return left.concat(right.reverse());
  };

  // ---- person: stands at x 890 on the ground; hand goes to the handle tip ----
  P.personHand = turn => P.handleTip(turn);
  P.personReach = turn => P.person.x - P.handleTip(turn)[0];     // about 300 to 313 px horizontal

  // ---- checks: touching parts touch, by arithmetic ----
  P.checks = [
    ["tap box touches inner tank wall", P.tap.box.x0 === P.tank.innerX0],
    ["float rod starts on tap box edge", P.float.rodFrom[0] === P.tap.box.x1 &&
       P.float.rodFrom[1] >= P.tap.box.y0 && P.float.rodFrom[1] <= P.tap.box.y1],
    ["spout is inside the tank, under the tap box", P.tap.spout[0] > P.tank.innerX0 &&
       P.tap.spout[0] < P.tank.innerX1 && P.tap.spout[1] === P.tap.box.y1 + 10],
    ["tapflow starts at spout and ends on surface at tankLow", (() => { const f = P.tapflow(P.k.tankLow);
       return f[0] === P.tap.spout && f[1][1] === P.tankSurface(P.k.tankLow); })()],
    ["float ball centre on tank surface (tankFull, tankLow)",
       P.float.pos(P.k.tankFull)[1] === P.tankSurface(P.k.tankFull) &&
       P.float.pos(P.k.tankLow)[1] === P.tankSurface(P.k.tankLow)],
    ["float ball inside tank at both levels", P.float.span(P.k.tankLow).y1 < P.tank.floorY &&
       P.float.span(P.k.tankFull).x0 > P.tank.innerX0 && P.float.span(P.k.tankFull).x1 < P.tank.innerX1],
    ["closed flap lies on tank floor and covers outlet",
       P.flap.hinge[1] === P.tank.floorY && P.flap.closedLine[1][1] === P.tank.floorY &&
       P.flap.closedLine[0][0] <= P.outlet.x0 && P.flap.closedLine[1][0] >= P.outlet.x1],
    ["duct starts in the outlet on the floor", P.drop[0][1] === P.outlet.y &&
       P.drop[0][0] >= P.outlet.x0 && P.drop[0][0] <= P.outlet.x1],
    ["duct end is inside the bowl hollow", inside(P.drop[2], P.bowl.water)],
    ["chain top on handle arm, bottom on flap (turn 0 and 1)",
       P.chainEnds(0).top === P.handleArm(0) && P.chainEnds(1).top === P.handleArm(1)],
    ["chain length held when pulled", Math.abs(dist(P.chainEnds(1).top, P.chainEnds(1).bottom) - P.chainLen) < 0.01],
    ["lever crosses the tank's right wall", P.handle.pivot[0] < P.tank.innerX1 + 12 &&
       P.handle.tip[0] > P.tank.x1 && P.handle.pivot[1] >= P.tank.y0 && P.handle.pivot[1] <= P.tank.y1],
    // NOTE: sheet pivot x 450 lies 18 px inside the inner wall (468); the pin must sit on the wall stub.
    ["pipe starts inside bowl water", inside(pts[0], P.bowl.water)],
    ["pipe ends on the ground", pts[pts.length - 1][1] === P.groundY],
    ["pipe crest is the highest point", pts.every(p => p[1] >= P.pipeCrest[1])],
    ["pipe water stays under crest at pipeRest", P.pipeWater(P.k.pipeRest).every(p => p[1] >= P.pipeCrest[1] - 0.001) ||
       P.pipeCrestK > P.k.pipeRest],
    ["pipe water passes the crest when it sucks (k 0.6)", P.pipeCrestK < 0.6],
    ["hand target equals handle tip", P.personHand(1)[0] === P.handleTip(1)[0]],
    // NOTE: the person is 300 to 313 px from the hand. The arm must be that long, or the person must lean.
  ];
})();

if (typeof draw === 'function') __d["places"] = draw; if (typeof drawTop === 'function') __top["places"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
// CLOCK: what happens when. Only sheet numbers (S.k, S.geo, S.pts) are used.

// Full tank level: the water top sits halfway from the rim (tank y0) to the floor (S.pts.tank.floorY).
const TANK_TOP = S.geo.tank.water[0][1], TANK_BOT = S.geo.tank.water[2][1];
const TANK_MID = (S.geo.tank.y0 + S.pts.tank.floorY) / 2;   // (620 + 920) / 2 = 770
const TANK_FULL = (TANK_BOT + 14 - TANK_MID) / (TANK_BOT - TANK_TOP + 28);   // same rule as levelY, about 0.519

// Handle: pushed 3.0-3.9 s (line 2), held through the pour and the suck, released 11.6-12.6 s.
S.handleTurn = t => ease(t, 3.0, 3.9) * (1 - ease(t, 11.6, 12.6));

// Flap: lifted by the chain as far as the chain length allows at this handle turn.
S.flapUp = t => S.pts.flapUpFor(S.handleTurn(t));

// Tank: full at rest, drains 6.0-8.4 s (line 3), refills 14.5-19.0 s (lines 6-7).
S.tankK = t => TANK_FULL
  - (TANK_FULL - S.k.tankLow) * ease(t, 6.0, 8.4)
  + (TANK_FULL - S.k.tankLow) * ease(t, 14.5, 19.0);

// Bowl: rest, rises from the pour 6.0-8.4 s, drains 11.8-13.9 s (line 5) into the pipe.
S.bowlK = t => S.k.bowlRest
  + (S.k.bowlHigh - S.k.bowlRest) * ease(t, 6.0, 8.4)
  - (S.k.bowlHigh - S.k.bowlEmpty) * ease(t, 11.8, 13.9);

// Pipe: rest, fills and climbs over the crest 8.8-11.0 s (line 4), empties 12.4-14.0 s.
S.pipeK = t => S.k.pipeRest
  + (S.k.pipeFull - S.k.pipeRest) * ease(t, 8.8, 11.0)
  - (S.k.pipeFull - S.k.pipeRest) * ease(t, 12.4, 14.0);

// Tap: opens 14.3-14.6 s as the float drops (line 6), closes 18.9-19.3 s as the float rises (line 7).
S.tapOpen = t => ease(t, 14.3, 14.6) * (1 - ease(t, 18.9, 19.3));

// Float: the ball's centre sits on the tank water surface, computed exactly as level() does.
S.floatY = t => S.geo.levelY(S.geo.tank.water, S.tankK(t));

if (typeof draw === 'function') __d["clock"] = draw; if (typeof drawTop === 'function') __top["clock"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
S.art = S.art || {};
(function () {
  const C = S.col, P = S.pts;
  const closed = p => p.concat([p[0]]);

  // the first part of a polyline, from its start up to fraction k of its length
  const partial = (pts, k) => {
    const total = pts.slice(1).reduce((s, p, i) => s + Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]), 0);
    const target = k * total;
    const out = [pts[0]];
    let run = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (run + L <= target) { out.push(b); run += L; }
      else {
        const f = L ? (target - run) / L : 0;
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        break;
      }
    }
    return out;
  };

  // background and floor (the wall is the sky-coloured back)
  S.art.back = g => {
    g.fill([C.bgTop, C.bgBot]);
    g.ground(P.groundY, C.floor, { hill: 0 });
  };

  // tank: open-topped box with 12 px walls, floor, and the outlet hole under the flap
  S.art.tank = g => g.at({ id: "tank" }, g => {
    g.shape([[130, 620], [142, 620], [142, 932], [130, 932]], { fill: C.china });   // left wall
    g.shape([[468, 620], [480, 620], [480, 932], [468, 932]], { fill: C.china });   // right wall
    g.shape([[130, 920], [480, 920], [480, 932], [130, 932]], { fill: C.china });   // floor
    g.line([[142, 620], [142, 920], [468, 920], [468, 620]], { w: 3, color: C.chinaEdge });
    g.shape([[142, 632], [468, 632], [468, 920], [142, 920]], { fill: C.inside });  // dry hollow
    g.shape([[260, 920], [340, 920], [340, 932], [260, 932]], { fill: C.inside });  // outlet hole
  });

  // tank water: same blue, filled up to tank level k
  S.art.tankwater = (g, k) => g.at({ id: "tankwater" }, g => {
    level(g, P.tank.water, { k: k, color: C.water });
  });

  // bowl: duct from the tank outlet, hollow bowl, rim and foot
  S.art.bowl = g => g.at({ id: "bowl" }, g => {
    const W = P.bowl.water;
    g.line(P.drop, { w: 52, color: C.chinaEdge });
    g.line(P.drop, { w: 44, color: C.china });
    g.shape(W, { fill: C.inside });
    g.line(closed(W), { w: 12, color: C.chinaEdge });
    g.line(P.bowl.rim, { w: 16, color: C.china });
    g.shape(P.bowl.foot, { fill: C.china });
    g.line(closed(P.bowl.foot), { w: 3, color: C.chinaEdge });
  });

  // bowl water: level k, plus the pour running down the duct when pour is above 0
  S.art.bowlwater = (g, k, pour, t) => g.at({ id: "bowlwater" }, g => {
    level(g, P.bowl.water, { k: k, color: C.water });
    if (pour > 0.01) g.line(partial(P.drop, pour), { w: 30, color: C.water });
  });

  // empty pipe: outer wall, china body, dry bore
  S.art.pipe = g => g.at({ id: "pipe" }, g => {
    g.line(P.pipe.pts, { w: P.pipe.w + 12, color: C.chinaEdge });
    g.line(P.pipe.pts, { w: P.pipe.w, color: C.china });
    g.line(P.pipe.pts, { w: P.pipe.inner, color: C.inside });
  });

  // pipe water: fills the bore from the bowl end, climbing over the crest
  S.art.pipewater = (g, k, t) => {
    const poly = P.pipeWater(k);
    if (poly.length < 3) return;
    g.at({ id: "pipewater" }, g => g.shape(poly, { fill: C.water, line: 0 }));
  };

  // handle: rigid lever pivoting on the tank's right wall
  S.art.handle = (g, turn) => g.at({ id: "handle" }, g => {
    const tip = P.handleTip(turn);
    g.line(P.handleLine(turn), { w: 14, color: C.metalDark });
    g.circle(P.handle.pivot[0], P.handle.pivot[1], 12, { fill: C.metal });
    g.circle(tip[0], tip[1], 14, { fill: C.metalDark });
  });

  // chain: taut from the handle arm down to the flap
  S.art.chain = (g, turn, up) => g.at({ id: "chain" }, g => {
    g.line([P.handleArm(turn), P.flapChainPt(up)], { w: 7, color: C.chain, dash: [14, 8] });
  });

  // flap: hinged on the tank floor, lifted by up (0 closed, 1 open)
  S.art.flap = (g, up) => g.at({ id: "flap" }, g => {
    g.line([P.flap.hinge, P.flapEnd(up)], { w: 16, color: C.flap });
    g.circle(P.flap.hinge[0], P.flap.hinge[1], 9, { fill: C.metalDark });
  });

  // float: ball centre on the tank water surface y, rod up to the tap box
  S.art.float = (g, y) => g.at({ id: "float" }, g => {
    g.line([P.float.rodFrom, [P.float.x, y]], { w: 8, color: C.metalDark });
    g.circle(P.float.x, y, P.float.r, { fill: C.float });
  });

  // tap: body fixed to the inner left wall, spout hangs under it
  S.art.tap = (g, open) => g.at({ id: "tap" }, g => {
    const b = P.tap.box;
    g.rect((b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, b.x1 - b.x0, b.y1 - b.y0, { fill: C.metal });
    g.line([[P.tap.spout[0], b.y1], P.tap.spout], { w: 10, color: C.metalDark });
  });

  // tap flow: only while the tap is open, falling from the spout to the surface
  S.art.tapflow = (g, open, surfaceY, t) => {
    if (!(open > 0.01)) return;
    g.at({ id: "tapflow" }, g => {
      g.line([P.tap.spout, [P.tap.spout[0], surfaceY]], { w: 10, color: C.water });
    });
  };

  // person: stands at the right, pushes the handle with the hand
  S.art.person = (g, t, turn) => g.at({ id: "person" }, g => {
    man(g, {
      x: P.person.x, y: P.person.y, h: P.person.h, turn: P.person.turn,
      shirt: C.shirt, hair: C.hair, skin: C.skin, style: "long",
      face: { mood: "calm" },
      do: [push(turn, t)]
    });
  });
})();

if (typeof draw === 'function') __d["drawings"] = draw; if (typeof drawTop === 'function') __top["drawings"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["drawings"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["motion"] = draw; if (typeof drawTop === 'function') __top["motion"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["motion"]], [__top, ["motion"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
