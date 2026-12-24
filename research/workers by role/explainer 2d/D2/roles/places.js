// PLACES (S.pts): where every part is. Every number comes from S.geo or S.col.
const G = S.geo;
const P = S.pts = {};

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const lerp = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
const clamp01 = v => Math.max(0, Math.min(1, v));

// keep the part of a polygon at or below the level yl (y grows downward)
function clipBelow(poly, yl) {
  const out = [];
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const ain = a[1] >= yl, bin = b[1] >= yl;
    if (ain) out.push(a);
    if (ain !== bin) {
      const f = (yl - a[1]) / (b[1] - a[1]);
      out.push([a[0] + (b[0] - a[0]) * f, yl]);
    }
  }
  return out;
}

function pointIn(poly, p) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, yi] = poly[i], [xj, yj] = poly[j];
    if ((yi > p[1]) !== (yj > p[1]) &&
        p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

// ---------- TANK ----------
const T = G.tank;                                   // x0 220, y0 600, x1 700, y1 900
P.tank = { x0: T.x0, y0: T.y0, x1: T.x1, y1: T.y1, pts: G.tankPts, floorY: T.y1 };
// water: rectangle from the surface down to the floor; x stays 220..700
P.tankWater = k => {
  const y = G.tankSurface(k);                       // k .8 -> 651.6, k .16 -> 861.5
  return [[T.x0, y], [T.x1, y], [T.x1, T.y1], [T.x0, T.y1]];
};
// neck: short duct from tank floor (y 900) to bowl top (y 975), x 465..535
P.neck = [[G.neck.x0, G.neck.y0], [G.neck.x1, G.neck.y0], [G.neck.x1, G.neck.y1], [G.neck.x0, G.neck.y1]];

// ---------- BOWL ----------
P.bowl = G.bowlPts;                                 // open top at y 975
// water: the bowl shape cut at its surface (surface y = 1214 - k*253)
P.bowlWater = k => clipBelow(G.bowlPts, G.bowlSurface(k));

// ---------- PIPE (trap) ----------
const pipeSegs = [];
let pipeLen = 0;
for (let i = 0; i + 1 < G.pipe.length; i++) {
  const a = G.pipe[i], b = G.pipe[i + 1], len = dist(a, b);
  pipeSegs.push({ a, b, len, start: pipeLen });
  pipeLen += len;                                   // total ~592
}
P.pipe = G.pipe;                                    // centre line, starts inside the bowl
P.pipeW = G.pipeW;                                  // 70
P.pipeLen = pipeLen;
// water: the first f (0..1) of the centre line, offset by half the pipe width each side
P.pipeWater = f => {
  const target = clamp01(f) * pipeLen, W = G.pipeW / 2;
  const cen = [], nrm = [];
  let done = false;
  for (const s of pipeSegs) {
    if (s.start > target) { done = true; break; }
    const d = [(s.b[0] - s.a[0]) / s.len, (s.b[1] - s.a[1]) / s.len];
    const n = [-d[1], d[0]];
    cen.push(s.a); nrm.push(n);
    if (target < s.start + s.len) {
      cen.push(lerp(s.a, s.b, (target - s.start) / s.len)); nrm.push(n);
      done = true; break;
    }
  }
  if (!done) { cen.push(G.pipe[G.pipe.length - 1]); nrm.push(nrm[nrm.length - 1]); }
  const left = cen.map((p, i) => [p[0] + nrm[i][0] * W, p[1] + nrm[i][1] * W]);
  const right = cen.map((p, i) => [p[0] - nrm[i][0] * W, p[1] - nrm[i][1] * W]).reverse();
  return left.concat(right);
};
// arithmetic: rest fill 0.35 * 592 = 207, which ends on the segment (690,1120)-(715,1065)
// lower inner edge at the bend apex: y 1045 + 35 = 1080 = bowl rest surface (1214 - .53*253 = 1079.9)

// ---------- HANDLE ----------
P.pivot = G.pivot;                                  // (700,665) on the tank's right wall
P.handleDeg = G.handleDeg;                          // 16
// the whole lever as one line: inner end, pivot, outer tip (collinear by construction)
P.handleLine = turn => [G.armEnd(turn), G.pivot, G.handTip(turn)];

// ---------- FLAP ----------
// hinge (455,900); closed tip (545,900) lies on the tank floor and covers the hole x 465..535
P.flap = up => [G.hinge, G.flapTip(up)];

// ---------- CHAIN ----------
// from the handle's inner end to the flap tip; length = the closed-rest distance
P.chainLen = dist(G.armEnd(0), G.flapTip(0));      // about 239.3
P.chainTaut = (turn, up) => dist(G.armEnd(turn), G.flapTip(up)) > P.chainLen + 0.5;
// slack chains sag downward; a taut chain would stretch, so the flap must have risen enough:
// CLOCK RULE: S.flapUp(t) >= P.minUp(S.handleTurn(t)) at every second
P.chainPts = (turn, up) => {
  const a = G.armEnd(turn), b = G.flapTip(up);
  const slack = Math.max(0, P.chainLen - dist(a, b));
  const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + slack * 0.5];
  return slack > 0 ? [a, m, b] : [a, b];
};
// smallest flap lift that keeps the chain from stretching for a given handle turn (0 -> 0, 1 -> about .51)
P.minUp = turn => {
  for (let u = 0; u <= 1.0001; u += 0.005) {
    if (dist(G.armEnd(turn), G.flapTip(u)) <= P.chainLen) return +u.toFixed(3);
  }
  return 1;
};

// ---------- FLOAT and ROD ----------
// ball centre sits on the tank water surface at x 340, radius 34
P.float = k => ({ x: G.floatX, y: G.tankSurface(k), r: G.floatR });
// rod: up from the ball to the tap's lever height (y 622), then left to the lever at x 245
P.tapLever = [245, G.tapWall[1]];
P.floatRod = k => {
  const f = P.float(k);
  return [[f.x, f.y - f.r], [f.x, G.tapWall[1]], P.tapLever];
};

// ---------- TAP ----------
P.tap = { wall: G.tapWall, mouth: G.tapMouth, lever: P.tapLever, spout: [G.tapWall, G.tapMouth] };
// stream: straight down from the mouth (x 270) to the tank surface; empty if the water is above the mouth
P.tapStream = k => {
  const y = G.tankSurface(k);
  return y > G.tapMouth[1] ? [G.tapMouth, [G.tapMouth[0], y]] : [];
};

// ---------- PERSON and GROUND ----------
P.person = { x: G.person.x, y: G.person.y, h: G.person.h, facing: -1 };  // feet at (940,1340)
P.personShoulder = [930, G.person.y - 0.72 * G.person.h];
P.personHand = turn => G.handTip(turn);                                 // hand reaches the outer tip
P.personReach = turn => dist(P.personShoulder, G.handTip(turn));
P.groundY = G.groundY;                                                  // 1340

// ---------- CHECKS (touching parts touch; nothing enters the subtitle band) ----------
P.check = () => {
  const bad = [];
  const ck = (ok, msg) => { if (!ok) bad.push(msg); };
  // flap closed: lies on the floor and covers the hole
  ck(G.flapTip(0)[1] === T.y1, "closed flap not on tank floor");
  ck(G.hinge[0] <= G.neck.x0 && G.flapTip(0)[0] >= G.neck.x1, "closed flap misses the hole");
  // chain closed at rest: no slack, no stretch
  ck(!P.chainTaut(0, 0), "chain taut at rest");
  ck(!P.chainTaut(1, 1), "chain taut with handle and flap fully up");
  // handle through the right wall, inner end inside the tank
  ck(G.pivot[0] === T.x1, "pivot not on right wall");
  ck(G.innerEnd[0] > T.x0 && G.innerEnd[0] < T.x1, "handle inner end outside tank");
  // float: rides on the water; ball stays inside the tank at the lowest and highest rest levels
  const fLow = P.float(G.tankLow), fFull = P.float(G.tankFull);
  ck(fLow.y + fLow.r <= T.y1, "float hits the tank floor at low water");
  ck(fFull.y - fFull.r >= T.y0, "float leaves the tank top at full water");
  ck(fLow.x - fLow.r >= T.x0 && fLow.x + fLow.r <= T.x1, "float outside tank walls");
  // tap sits on the left wall; the mouth is above the full water, so the stream falls onto the surface
  ck(G.tapWall[0] === T.x0 && G.tapWall[1] > T.y0 && G.tapWall[1] < T.y1, "tap not on tank wall");
  ck(G.tapMouth[1] < G.tankSurface(G.tankFull), "tap mouth under full water");
  // stream and float do not overlap (stream x 270, float left edge x 306)
  ck(G.tapMouth[0] < fFull.x - fFull.r, "stream touches float");
  // neck joins tank floor to bowl top
  ck(G.neck.x0 > T.x0 && G.neck.x1 < T.x1, "neck outside tank floor");
  ck(G.neck.x0 > G.bowlPts[0][0] && G.neck.x1 < G.bowlPts[1][0], "neck outside bowl top");
  // pipe starts inside the bowl and reaches the ground
  ck(pointIn(G.bowlPts, G.pipe[0]), "pipe does not start in the bowl");
  ck(G.pipe[G.pipe.length - 1][1] === G.groundY, "pipe does not reach the ground");
  // bowl rest surface equals the pipe's inner lip at the apex
  ck(Math.abs(G.bowlSurface(G.bowlRest) - 1080) < 0.5, "bowl rest surface is not 1080");
  ck(G.pipe[4][1] + G.pipeW / 2 === 1080, "pipe lip is not 1080");
  // water stays in its own part: bowl water is below its surface and inside the bowl
  ck(P.bowlWater(G.bowlRest).every(p => p[1] >= G.bowlSurface(G.bowlRest) - 0.01), "bowl water above its surface");
  // everything of the picture stays above the subtitle band (1385)
  ck(G.person.y < 1370 && G.groundY < 1370, "scene enters subtitle band");
  return bad;                                       // [] means every check passed
};
