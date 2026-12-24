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
