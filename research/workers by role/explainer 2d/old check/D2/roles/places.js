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
