globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. x right, y DOWN. Side view: wall left, tank above, bowl below (front to the right), trap behind (left of) the bowl, person on the right.
S.col = { water:"#3fa0e0", bg:["#eaf4f7","#d8e8ee"], floor:"#b9a48c", china:"#ffffff", inside:"#eef3f5", line:"#38505c",
  pipe:"#c9d3d8", handle:"#d9a62e", chain:"#6b7278", flap:"#d9534a", float:"#f28c28", tap:"#8a9aa3",
  skin:"#f0b98f", hair:"#4a3328", shirt:"#4caf78", pants:"#3d4f7a", label:"#1f333d" };
const G = S.geo = {};
G.groundY = 1340;
G.tank = { x0:120, y0:480, x1:560, y1:880, wall:12 };                       // outer box; floor line y=880
G.tankPoly = [[132,486],[548,486],[548,872],[132,872]];                      // inner space and level() shape of tankwater (top 486, bottom 872)
G.hole = { x0:290, x1:400, y:872 };                                          // opening in tank floor, under the flap
G.neck = [[300,872],[390,872],[390,945],[300,945]];                          // channel from hole down into the bowl (china, part of bowl)
G.bowl = [[290,940],[730,940],[712,1040],[645,1120],[530,1160],[420,1152],[375,1115],[290,1010]]; // inner space, level() shape (top 940, bottom 1160)
G.foot = [[420,1150],[620,1130],[590,1340],[430,1340]];                      // pedestal, drawn by bowl
G.pipe = { pts:[[400,1120],[330,1130],[270,1080],[220,1030],[170,1060],[150,1150],[150,1350]], w:60 };
// pipe starts inside the bowl at [400,1120]; crest = [220,1030] (about 0.39 of the length); ends in the floor
// surface y of a level() shape, same formula as level():
S.surfaceY = (pts,k) => { const ys = pts.map(p=>p[1]), top = Math.min(...ys), bot = Math.max(...ys); return bot+14 - k*(bot-top+28); };
// tank surface = 886-414k+... use S.surfaceY only. Bowl likewise.
G.tankLevel = { full:0.70, low:0.10 };            // surface about y 603 / y 845
G.bowlLevel = { rest:0.46, high:0.72, low:0.12 }; // surface about y 1060 / 996 / 1144
G.pipeLevel = { rest:0.30, full:1, after:0.15 };  // share of the centre line filled, counted from the bowl end
G.handle = { pivot:[560,580], outer:90, inner:210, maxDeg:30 };              // one stiff lever through the tank's right wall
S.handleTip = turn => { const a = turn*Math.PI/6; return [560+90*Math.cos(a), 580+90*Math.sin(a)]; };   // outer end goes DOWN
S.armEnd   = turn => { const a = turn*Math.PI/6; return [560-210*Math.cos(a), 580-210*Math.sin(a)]; };  // inner end goes UP
G.flap = { hinge:[290,870], len:110, maxDeg:60 };                            // closed: flat on the floor from x 290 to 400
S.flapEnd = up => { const a = up*Math.PI/3; return [290+110*Math.cos(a), 870-110*Math.sin(a)]; };
G.chainLen = 304;                                 // chain from S.armEnd(turn) to S.flapEnd(up); sags when the ends are closer
G.float = { x:235, r:36, pivot:[150,530] };       // ball centre [235, S.floatY(t)]; thin rod from ball to pivot
G.tap = { wallX:120, y:525, outlet:[170,545] };   // pipe from x 60 through the left wall to the outlet; stream falls straight down at x 170
G.person = { x:850, footY:1340, h:720, head:[855,690], headR:62, shoulder:[830,815], handRest:[790,1055], arm:310 };
// hand = mix(handRest, S.handleTip(turn), reach); at reach 1 it is ON the handle tip (about 300 from the shoulder). Body stays x 780..930.
// CLOCK also defines S.reach(t) 0..1 (the hand going to the handle and back), besides the functions in its task.
// S.handleTurn may be above 0 only while S.reach(t) is 1. S.floatY(t) = S.surfaceY(S.geo.tankPoly, S.tankK(t)).
// S.tankK and S.bowlK are the k of level() (use G.tankLevel, G.bowlLevel). S.pipeK uses G.pipeLevel.
// S.art: DRAWINGS defines these; each wraps itself in g.at({id:"NAME"}, ...) with no x,y, so MOTION never wraps them again.
S.art = S.art || {};
// S.art.bg(g)                 wall, floor at groundY, tank and bowl backs are NOT here (no id)
// S.art.tank(g)   S.art.bowl(g) (bowl, neck, pedestal)   S.art.pipe(g)      china/pipe bodies, inside colour, see-through cut
// S.art.tankwater(g,k)   S.art.bowlwater(g,k,pour)   pour 0..1 = water running through the neck into the bowl
// S.art.pipewater(g,k)        water along the first k of G.pipe.pts, width w-16
// S.art.handle(g,turn)   S.art.chain(g,turn,up)   S.art.flap(g,up)   S.art.float(g,y)
// S.art.tap(g)   S.art.tapflow(g,open,surfaceY)  draws nothing if open<=0
// S.art.person(g,t)           uses S.reach(t), S.handleTurn(t), and may move head/face with t
// MOTION's order: bg, pipe, pipewater, tank, tankwater, bowl, bowlwater, tap, tapflow, float, flap, chain, handle, person, labels.
// Labels: MOTION only; keep them at y 200..440 or x 600..1040 at y 1150..1300, pointing at the part.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
(() => {
  const G = S.geo;
  S.pts = S.pts || {};
  const P = S.pts;

  // ---------- helpers (places only) ----------
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  const pathLen = pts => pts.slice(1).reduce((s, p, i) => s + dist(pts[i], p), 0);
  // point at fraction f (0..1) of the length of a polyline
  const onPath = (pts, f) => {
    let d = f * pathLen(pts);
    for (let i = 1; i < pts.length; i++) {
      const L = dist(pts[i - 1], pts[i]);
      if (d <= L) return lerp(pts[i - 1], pts[i], L ? d / L : 0);
      d -= L;
    }
    return pts[pts.length - 1];
  };

  // ---------- TANK ----------
  P.tank = {
    box: [G.tank.x0, G.tank.y0, G.tank.x1, G.tank.y1],   // outer box 120..560 x 480..880
    wall: G.tank.wall,                                    // 12
    innerFloorY: 872,                                     // inside floor line (tank floor)
    leftWallX: [120, 132],
    rightWallX: [548, 560],
    hole: G.hole,                                         // x 290..400 at y 872, under the flap
  };

  // ---------- TANK WATER (level() shape = G.tankPoly, top 486, bottom 872) ----------
  P.tankWater = {
    poly: G.tankPoly,
    surface: k => S.surfaceY(G.tankPoly, k),
    yFull: S.surfaceY(G.tankPoly, G.tankLevel.full),   // about 596
    yLow: S.surfaceY(G.tankPoly, G.tankLevel.low),     // about 845
  };

  // ---------- BOWL ----------
  P.bowl = {
    shape: G.bowl,                 // inner space, top 940, bottom 1160
    neck: G.neck,                  // x 300..390, y 872..945, joins hole and bowl
    foot: G.foot,                  // pedestal, x 420..620, y 1130..1340
    surface: k => S.surfaceY(G.bowl, k),
    yRest: S.surfaceY(G.bowl, G.bowlLevel.rest),   // about 1060
    yHigh: S.surfaceY(G.bowl, G.bowlLevel.high),   // about 995
    yLow: S.surfaceY(G.bowl, G.bowlLevel.low),     // about 1144
  };

  // ---------- PIPE (trap) ----------
  const pp = G.pipe.pts;
  const cum = [0];
  for (let i = 1; i < pp.length; i++) cum.push(cum[i - 1] + dist(pp[i - 1], pp[i]));
  P.pipe = {
    pts: pp,
    w: G.pipe.w,                   // 60
    start: pp[0],                  // [400,1120] inside the bowl
    crest: pp[3],                  // [220,1030], the top of the bend
    crestShare: cum[3] / cum[cum.length - 1],   // about 0.385
    end: pp[pp.length - 1],        // [150,1350] ends in the floor
    length: cum[cum.length - 1],   // about 570
    at: f => onPath(pp, f),
    level: { rest: G.pipeLevel.rest, full: G.pipeLevel.full, after: G.pipeLevel.after },
  };

  // ---------- HANDLE (lever through the tank's right wall) ----------
  P.handle = {
    pivot: G.handle.pivot,         // [560,580], on the wall
    outer: G.handle.outer,         // 90, outside, the part the hand pushes
    inner: G.handle.inner,         // 210, inside the tank
    maxDeg: G.handle.maxDeg,       // 30
    tip: turn => S.handleTip(turn),        // outer end, goes DOWN as turn rises
    innerEnd: turn => S.armEnd(turn),      // inner end, goes UP as turn rises
  };

  // ---------- FLAP (rubber flap over the hole) ----------
  P.flap = {
    hinge: G.flap.hinge,           // [290,870], left edge of the hole
    len: G.flap.len,               // 110
    closedEnd: S.flapEnd(0),       // [400,870], flat on the floor x 290..400
    end: up => S.flapEnd(up),      // up 0..1 -> 0..60 degrees
  };

  // ---------- CHAIN (handle inner end to flap end) ----------
  // Rule: flap up = handle turn (linked 1:1), so the chain never has to stretch.
  P.linkUp = turn => turn;
  P.chain = {
    len: G.chainLen,               // 304
    ends: turn => [S.armEnd(turn), S.flapEnd(P.linkUp(turn))],
    slack: turn => G.chainLen - dist(S.armEnd(turn), S.flapEnd(P.linkUp(turn))), // must be >= 0
  };

  // ---------- FLOAT (ball on the tank water, rod to pivot) ----------
  // Sheet rule: ball centre = [235, S.floatY(t)] = tank surface.
  P.float = {
    x: G.float.x,                  // 235
    r: G.float.r,                  // 36
    pivot: G.float.pivot,          // [150,530] inside the tank
    cy: k => S.surfaceY(G.tankPoly, k),
    rod: k => [[G.float.x, S.surfaceY(G.tankPoly, k)], G.float.pivot],
    // CONFLICT (flag): at low water the ball bottom is about 880.6, which is 8.6 below the
    // inside floor at 872. Sheet numbers fix both; the ball needs about 9 more clearance.
    bottomLow: S.surfaceY(G.tankPoly, G.tankLevel.low) + G.float.r - 872,
    // CONFLICT (flag): the rod from the pivot to the ball passes about y 545.6 at x 170,
    // which is the tap outlet [170,545] when the tank is full.
    rodAtOutletX: G.float.pivot[1] + ((170 - G.float.pivot[0]) / (G.float.x - G.float.pivot[0])) *
                  (S.surfaceY(G.tankPoly, G.tankLevel.full) - G.float.pivot[1]),
  };

  // ---------- TAP (on the tank's left wall) ----------
  P.tap = {
    wallX: G.tap.wallX,            // 120, the left wall
    y: G.tap.y,                    // 525, above the full water (596)
    outlet: G.tap.outlet,          // [170,545]
    pipe: [[60, 525], [170, 525], [170, 545]],   // from outside, through the wall, down to the outlet
    open: [14.0, 19.9],            // tapflow window (seconds)
    streamTop: G.tap.outlet,
    streamBottom: k => [G.tap.outlet[0], S.surfaceY(G.tankPoly, k)],   // falls straight down at x 170
  };

  // ---------- PERSON ----------
  const pe = G.person;
  P.person = {
    x: pe.x,                       // 850
    footY: pe.footY,               // 1340, the ground
    h: pe.h,                       // 720
    headTop: pe.footY - pe.h,      // 620
    head: pe.head,                 // [855,690]
    headR: pe.headR,               // 62
    shoulder: pe.shoulder,         // [830,815]
    handRest: pe.handRest,         // [790,1055]
    arm: pe.arm,                   // 310
    bodyX: [780, 930],
    hand: (reach, turn) => lerp(pe.handRest, S.handleTip(turn), reach),   // reach 1 = on the tip
  };

  // ---------- CHECKS (arithmetic) ----------
  const slacks = [];
  for (let i = 0; i <= 10; i++) slacks.push(P.chain.slack(i / 10));
  const reachTips = [0, 0.5, 1].map(u => dist(pe.shoulder, S.handleTip(u)));
  P.check = {
    chainMinSlack: Math.min(...slacks),                     // >= 0: chain always reaches
    handMaxReach: Math.max(...reachTips),                   // <= arm 310: hand reaches the tip
    headInBody: pe.head[0] - pe.headR >= 780 && pe.head[0] + pe.headR <= 930,
    pipeStartInBowl: pe.x !== undefined && P.pipe.start[0] > 381,  // bowl inside edge at y 1120 is about x 381
    pipeCrestShare: P.pipe.crestShare,                      // about 0.385
    floatBottomLowOverFloor: P.float.bottomLow,             // should be <= 0; currently about 8.6 (flagged)
    rodAtOutletX: P.float.rodAtOutletX,                     // about 545.6 vs outlet 545 (flagged)
    tankSurfaces: [P.tankWater.yFull, P.tankWater.yLow],    // about 596, 845
    bowlSurfaces: [P.bowl.yHigh, P.bowl.yRest, P.bowl.yLow],
  };

  // ---------- LABEL SAFE ZONES (labels stay out of subtitles y 1385..1515) ----------
  P.labelZone = { top: { x: [40, 1040], y: [200, 440] }, right: { x: [600, 1040], y: [1150, 1300] } };
})();

if (typeof draw === 'function') __d["places"] = draw; if (typeof drawTop === 'function') __top["places"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
(() => {
  const G = S.geo;

  // Piecewise smooth track: keys are [second, value]. Holds the first value before
  // the first key and the last value after the last key.
  const track = (t, keys) => {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) {
      const [b, vb] = keys[i];
      if (t <= b) {
        const [a, va] = keys[i - 1];
        const k = b > a ? (t - a) / (b - a) : 1;
        const s = k * k * (3 - 2 * k);
        return va + (vb - va) * s;
      }
    }
    return keys[keys.length - 1][1];
  };
  const clamp01 = v => Math.max(0, Math.min(1, v));

  // hand on the handle: 0 away, 1 on the tip
  S.reach = t => clamp01(track(t, [
    [0, 0], [2.6, 0], [3.0, 1], [14.6, 1], [15.0, 0]
  ]));

  // handle pushed: 0 rest, 1 pushed; only moves while S.reach is 1
  S.handleTurn = t => clamp01(track(t, [
    [0, 0], [3.0, 0], [4.4, 1], [13.6, 1], [14.1, 0]
  ]));

  // flap linked 1:1 to the handle turn (P.linkUp = turn)
  S.flapUp = t => S.handleTurn(t);

  // tank: full and quiet, drains 6.0-8.4, low at the tap opening, refills 17.2-19.6
  // full = 0.50: the water top sits halfway between the rim (486) and the floor (872), y 679
  S.tankK = t => clamp01(track(t, [
    [0, 0.50], [6.0, 0.50], [8.4, 0.40], [14.3, 0.40],
    [16.8, 0.10], [17.2, 0.10], [19.6, 0.50]
  ]));

  // bowl: rest, rises 6.0-8.4, falls 11.8-13.9, refills after the flap closes
  S.bowlK = t => clamp01(track(t, [
    [0, 0.46], [6.0, 0.46], [8.4, 0.72], [11.8, 0.72],
    [13.9, 0.12], [14.4, 0.12], [17.0, 0.46]
  ]));

  // pipe: rest, fills 8.8-11.4 to full, drains 11.8-13.9, refills to rest
  S.pipeK = t => clamp01(track(t, [
    [0, 0.30], [8.8, 0.30], [11.4, 1], [11.8, 1],
    [13.9, 0.15], [14.4, 0.15], [17.0, 0.30]
  ]));

  // tap open only from 14.0, closed again by 19.6 (tapflow gone before 19.9)
  S.tapOpen = t => clamp01(track(t, [
    [0, 0], [14.0, 0], [14.4, 1], [19.2, 1], [19.6, 0]
  ]));

  // float rides on the tank water surface, same formula as level()
  S.floatY = t => S.surfaceY(G.tankPoly, S.tankK(t));
})();

if (typeof draw === 'function') __d["clock"] = draw; if (typeof drawTop === 'function') __top["clock"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
(() => {
  const G = S.geo, P = S.pts, C = S.col;
  S.art = S.art || {};
  const A = S.art;

  // ---------- helpers (drawings only) ----------
  const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

  // ---------- BACKGROUND (no id) ----------
  A.bg = g => {
    g.fill(C.bg);
    g.rect(60, 670, 120, 1340, { fill: C.inside, line: 0 });       // wall on the left
    g.rect(540, 1630, 1080, 580, { fill: C.floor, line: 0 });      // floor from groundY 1340 down
  };

  // ---------- TANK (china walls, inside colour, floor with the hole gap) ----------
  A.tank = g => g.at({ id: "tank" }, g => {
    g.rect(340, 679, 416, 386, { fill: C.inside, line: 0 });       // inside 132..548 x 486..872
    g.rect(126, 680, 12, 400, { fill: C.china, line: 0 });         // left wall 120..132
    g.rect(554, 680, 12, 400, { fill: C.china, line: 0 });         // right wall 548..560
    g.rect(340, 486, 440, 12, { fill: C.china, line: 0 });         // top rim
    g.rect(205, 876, 170, 8, { fill: C.china, line: 0 });          // floor left of hole 120..290
    g.rect(480, 876, 160, 8, { fill: C.china, line: 0 });          // floor right of hole 400..560
  });

  // ---------- BOWL (bowl, neck and pedestal) ----------
  A.bowl = g => g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: C.inside, line: 0 });
    g.line([...G.bowl, G.bowl[0]], { w: 24, color: C.china, soft: true });
    g.shape(G.neck, { fill: C.china, line: 0 });
    g.shape(G.foot, { fill: C.china, line: 0 });
  });

  // ---------- PIPE (trap body) ----------
  A.pipe = g => g.at({ id: "pipe" }, g => {
    g.line(P.pipe.pts, { w: P.pipe.w, color: C.pipe, soft: true });
  });

  // ---------- TANK WATER (inside the tank shape only) ----------
  A.tankwater = (g, k) => g.at({ id: "tankwater" }, g => {
    g.level(G.tankPoly, { k, color: C.water });
  });

  // ---------- BOWL WATER (inside the bowl; optional pour through the neck) ----------
  A.bowlwater = (g, k, pour = 0) => g.at({ id: "bowlwater" }, g => {
    g.level(G.bowl, { k, color: C.water });
    if (pour > 0) {
      const y = P.bowl.surface(k);
      g.line([[345, 878], [345, y]], { w: 22, color: C.water, soft: true, draw: pour });
    }
  });

  // ---------- PIPE WATER (first k share of the trap centre line, width w-16) ----------
  A.pipewater = (g, k) => {
    if (k <= 0) return;
    const pts = P.pipe.pts, target = k * P.pipe.length;
    const sub = [pts[0]];
    let acc = 0;
    for (let i = 1; i < pts.length; i++) {
      const d = dist(pts[i - 1], pts[i]);
      if (acc + d <= target) {
        sub.push(pts[i]);
        acc += d;
      } else {
        sub.push(lerp(pts[i - 1], pts[i], d ? (target - acc) / d : 0));
        break;
      }
    }
    g.at({ id: "pipewater" }, g => {
      g.line(sub, { w: P.pipe.w - 16, color: C.water, soft: true });
    });
  };

  // ---------- HANDLE (one stiff lever through the right wall) ----------
  A.handle = (g, turn) => g.at({ id: "handle" }, g => {
    g.line([P.handle.innerEnd(turn), P.handle.pivot, P.handle.tip(turn)],
      { w: 22, color: C.handle, soft: true });
    g.circle(P.handle.pivot[0], P.handle.pivot[1], 16, { fill: C.handle, line: 0 });
  });

  // ---------- CHAIN (handle inner end to flap end, sags when slack) ----------
  A.chain = (g, turn, up) => g.at({ id: "chain" }, g => {
    const a = S.armEnd(turn), b = S.flapEnd(up);
    const sag = Math.max(0, G.chainLen - dist(a, b)) * 0.4;
    const m1 = lerp(a, b, 1 / 3), m2 = lerp(a, b, 2 / 3);
    g.line([a, [m1[0], m1[1] + sag], [m2[0], m2[1] + sag], b],
      { w: 6, color: C.chain, soft: true });
  });

  // ---------- FLAP (rubber flap hinged at the hole's left edge) ----------
  A.flap = (g, up) => g.at({ id: "flap" }, g => {
    g.line([P.flap.hinge, P.flap.end(up)], { w: 14, color: C.flap, soft: true });
  });

  // ---------- FLOAT (ball on the tank water, rod to pivot) ----------
  // Note: at low water the ball bottom sits about 9 below the inside floor (sheet conflict).
  A.float = (g, y) => g.at({ id: "float" }, g => {
    g.line([[P.float.x, y], P.float.pivot], { w: 8, color: C.line, soft: true });
    g.circle(P.float.x, y, P.float.r, { fill: C.float, line: 0 });
  });

  // ---------- TAP (pipe through the left wall, outlet above the water) ----------
  A.tap = g => g.at({ id: "tap" }, g => {
    g.line(P.tap.pipe, { w: 14, color: C.tap, soft: true });
  });

  // ---------- TAP FLOW (falls straight down from the outlet; nothing when closed) ----------
  A.tapflow = (g, open, surfaceY) => {
    if (open <= 0) return;
    g.at({ id: "tapflow" }, g => {
      g.line([P.tap.outlet, [P.tap.outlet[0], surfaceY]],
        { w: 12, color: C.water, soft: true, draw: open });
    });
  };

  // ---------- PERSON (drawn person; hand follows the reach and the handle turn) ----------
  A.person = (g, t) => g.at({ id: "person" }, g => {
    const pe = P.person;
    const reach = S.reach(t), turn = S.handleTurn(t);
    const hand = pe.hand(reach, turn);
    g.rect(820, 1210, 55, 260, { fill: C.pants, line: 0 });        // left leg
    g.rect(890, 1210, 55, 260, { fill: C.pants, line: 0 });        // right leg
    g.rect(855, 955, 150, 250, { fill: C.shirt, round: 40, line: 0 }); // body x 780..930
    g.line([pe.shoulder, hand], { w: 40, color: C.shirt, soft: true }); // arm
    g.circle(855, 680, 64, { fill: C.hair, line: 0 });             // hair
    g.circle(855, 692, 60, { fill: C.skin, line: 0 });             // head
    g.face(855, 700, 84, { mood: "calm" });
    g.circle(hand[0], hand[1], 22, { fill: C.skin, line: 0 });     // hand
  });
})();

if (typeof draw === 'function') __d["drawings"] = draw; if (typeof drawTop === 'function') __top["drawings"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["drawings"] = e.message; }
try { (() => {
const CLIP_BELOW = (poly, s) => {
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const P = poly[i], Q = poly[(i + 1) % n];
    const pin = P[1] >= s, qin = Q[1] >= s;
    if (pin) out.push(P);
    if (pin !== qin) {
      const k = (s - P[1]) / (Q[1] - P[1]);
      out.push([P[0] + (Q[0] - P[0]) * k, s]);
    }
  }
  return out;
};

// tank level for this file: full 0.70 until 6.0, drains to 0.10 by 8.4 and holds,
// then only rises from 14.3 to 0.70 at 19.6 (never drops again)
const motionSmooth01 = u => {
  u = Math.max(0, Math.min(1, u));
  return u * u * (3 - 2 * u);
};
const motionTankK = t => {
  if (t <= 6.0) return 0.70;
  if (t <= 8.4) return 0.70 + (0.10 - 0.70) * motionSmooth01((t - 6.0) / 2.4);
  if (t <= 14.3) return 0.10;
  if (t <= 19.6) return 0.10 + (0.70 - 0.10) * motionSmooth01((t - 14.3) / 5.3);
  return 0.70;
};

function draw(g, t) {
  // 1. background, always first
  S.art.bg(g);

  // 2. pipe body, then the water in it
  S.art.pipe(g);
  S.art.pipewater(g, S.pipeK(t));

  // 3. tank and its water (water = the part of the tank shape below its surface)
  S.art.tank(g);
  const tk = motionTankK(t);
  const tankY = S.surfaceY(S.geo.tankPoly, tk);
  g.at({ id: "tankwater" }, g => {
    const wp = CLIP_BELOW(S.geo.tankPoly, tankY);
    if (wp.length >= 3) g.shape(wp, { fill: S.col.water, line: 0 });
  });

  // 4. bowl and its water; pour runs through the neck during the drain of the tank
  const pour = (t >= 6.0 && t <= 8.4) ? Math.min(1, (t - 6.0) / 2.4) : 0;
  const bowlY = S.surfaceY(S.geo.bowl, S.bowlK(t));
  S.art.bowl(g);
  g.at({ id: "bowlwater" }, g => {
    const bp = CLIP_BELOW(S.geo.bowl, bowlY);
    if (bp.length >= 3) g.shape(bp, { fill: S.col.water, line: 0 });
    if (pour > 0) {
      g.line([[345, 878], [345, bowlY]], { w: 22, color: S.col.water, soft: true, draw: pour });
    }
  });

  // 5. tap and its flow (only while open)
  S.art.tap(g);
  S.art.tapflow(g, S.tapOpen(t), tankY);

  // 6. float rides on the tank water surface, but its bottom never goes below the
  //    tank floor (872): ball centre at most 836. Rod first, then the ball alone.
  const fy = Math.min(tankY, 836);
  g.line([[S.geo.float.x, fy], S.geo.float.pivot], { w: 8, color: S.col.line, soft: true });
  g.at({ id: "float" }, g => {
    g.circle(S.geo.float.x, fy, S.geo.float.r, { fill: S.col.float, line: 0 });
  });

  // 7. flap, chain, handle
  const turn = S.handleTurn(t);
  S.art.flap(g, S.flapUp(t));
  S.art.chain(g, turn, S.flapUp(t));
  S.art.handle(g, turn);

  // 8. person pushes the handle
  S.art.person(g, t);
}

// labels drawn over everybody (6 labels, 1 to 3 words, none of them a word the subtitle shows then)
function drawTop(g, t) {
  // label 1: the push (0.3-2.6)
  if (t >= 0.3 && t < 2.6) {
    g.label("person", [855, 620], [120, -240], { at: 0.3 });
  }
  // label 2: the handle lifts the flap (3.0-5.6)
  if (t >= 3.0 && t < 5.6) {
    g.label("lever", [620, 580], [180, -250], { at: 3.0 });
  }
  // label 3: water pours into the bowl (6.0-8.4)
  if (t >= 6.0 && t < 8.4) {
    g.label("flush water", [330, 700], [-150, -330], { at: 6.0 });
  }
  // label 4: the pipe fills (8.8-11.4)
  if (t >= 8.8 && t < 11.4) {
    g.label("trap", [220, 1030], [-60, -600], { at: 8.8 });
  }
  // label 5: the float drops, the tap opens (14.3-16.8)
  if (t >= 14.3 && t < 16.8) {
    g.label("ball", [235, 600], [-150, -200], { at: 14.3 });
  }
  // label 6: water rises, the tap closes (17.2-19.6)
  if (t >= 17.2 && t < 19.6) {
    g.label("refill", [235, 640], [-150, -230], { at: 17.2 });
  }
}

if (typeof draw === 'function') __d["motion"] = draw; if (typeof drawTop === 'function') __top["motion"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["motion"]], [__top, ["motion"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
