globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET: places, colours, names. No timing here. x right, y DOWN, picture 1080x1920. Scene stays above y 1370.
S.geo = {
  groundY: 1340,
  // TANK: cut-open box, inner walls = these. Its floor (y1) has the outlet hole under the flap.
  tank: { x0: 220, y0: 600, x1: 700, y1: 900 },
  tankPts: [[220, 600], [700, 600], [700, 900], [220, 900]],   // use for level()
  tankLow: 0.16, tankFull: 0.8,                                // resting tankK values (full at start and end)
  neck: { x0: 465, x1: 535, y0: 900, y1: 975 },                // short duct, tank floor to bowl top
  // BOWL: open top at y 975; the pipe leaves from its bottom right
  bowlPts: [[230, 975], [680, 975], [660, 1065], [600, 1145], [580, 1200], [420, 1200], [320, 1145], [250, 1065]],
  bowlLow: 0.12, bowlRest: 0.53, bowlHigh: 0.85,               // rest surface y = 1080 = lower inner edge of the pipe's bend
  // PIPE (trap): centre line from the bowl, up over the bend, down into the floor
  pipe: [[550, 1165], [640, 1170], [690, 1120], [715, 1065], [750, 1045], [785, 1050], [808, 1100], [810, 1200], [810, 1340]],
  pipeW: 70,
  pipeRest: 0.35,                                              // pipeK = fraction of the line's length filled, from the bowl end
  // HANDLE: one rigid lever through the right wall; turn 1 = rotate +16 degrees (outer tip down, inner end up)
  pivot: [700, 665], outerTip: [795, 665], innerEnd: [500, 665], handleDeg: 16,
  // FLAP: hinged on the tank floor; closed it lies flat over the hole; up 1 = rotated -70 degrees about the hinge
  hinge: [455, 900], flapLen: 90, flapDeg: 70,
  // FLOAT: ball centre = (floatX, water surface y). Its rod goes to the tap.
  floatX: 340, floatR: 34,
  // TAP: fixed to the left wall; water leaves at the mouth and falls straight down to the tank surface
  tapWall: [220, 622], tapMouth: [270, 632],
  // PERSON: stands right of the toilet, faces left, hand reaches outerTip
  person: { x: 940, y: 1340, h: 780 }
};
// Same formula as level() for the tank water surface
S.geo.tankSurface = k => 914 - k * 328;                        // k .8 -> 651.6, k .16 -> 861.5
S.geo.bowlSurface = k => 1214 - k * 253;
// Moving joints (turn, up are 0..1). CHAIN runs from armEnd(turn) to flapTip(up); it may sag a little when slack.
S.geo.armEnd = turn => { const a = turn * 16 * Math.PI / 180; return [700 - 200 * Math.cos(a), 665 - 200 * Math.sin(a)]; };
S.geo.handTip = turn => { const a = turn * 16 * Math.PI / 180; return [700 + 95 * Math.cos(a), 665 + 95 * Math.sin(a)]; };
S.geo.flapTip = up => { const a = up * 70 * Math.PI / 180; return [455 + 90 * Math.cos(a), 900 - 90 * Math.sin(a)]; };

S.col = {
  water: "#3f9fe0",                                            // ALL water: tank, bowl, pipe, neck, tap stream
  wall: ["#f6ead7", "#efe0c6"], floor: "#b98a62",
  china: "#ffffff", chinaEdge: "#7d8a99", inside: "#e8f1f6",
  pipe: "#c9d2da", metal: "#8d99a6", chain: "#5b6570",
  flap: "#d9534a", float: "#f2a33a", handle: "#8d99a6",
  shirt: "#4caf7d", pants: "#3d4f73", hair: "#5a3a28", skin: "#f1c29b",
  ink: "#2b3440", labelPlate: "#ffffff"
};
// CONTRACT for S.art (each function draws its own named group, id = function name; in picture coordinates):
//   ground(g) (no id), tank(g), tankwater(g, k), bowl(g), bowlwater(g, k, pour 0..1 = stream through the neck),
//   pipe(g), pipewater(g, k, t), handle(g, turn), chain(g, turn, up), flap(g, up), float(g, y),
//   tap(g, open), tapflow(g, t, open, surfaceY), person(g, t, turn)
// Draw order: ground, pipe, pipewater, bowl, bowlwater, tank, tankwater, flap, chain, float, tap, tapflow, handle, person
// Clock functions: S.tankK, S.bowlK, S.pipeK, S.flapUp, S.handleTurn, S.tapOpen, S.floatY (= S.geo.tankSurface(S.tankK(t)))

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["places"] = draw; if (typeof drawTop === 'function') __top["places"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
(() => {
  // CLOCK: when each thing happens (seconds from the narrator's lines)
  const GEO = S.geo;

  const sm = (t, a, b) => {
    const k = Math.max(0, Math.min(1, (t - a) / (b - a)));
    return k * k * (3 - 2 * k);
  };
  const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);

  // resting tank levels from the sheet: full at start and end, low from 8.4 until the refill at 17.2
  const TF = GEO.tankFull;                                             // 0.8
  const TL = GEO.tankLow;                                              // 0.16
  const BL = GEO.bowlLow, BR = GEO.bowlRest, BH = GEO.bowlHigh;
  const PR = GEO.pipeRest;

  // smallest flap lift that keeps the chain from stretching for a given handle turn
  const chainLen = dist(GEO.armEnd(0), GEO.flapTip(0));
  const minUp = turn => {
    for (let u = 0; u <= 1.0001; u += 0.005) {
      if (dist(GEO.armEnd(turn), GEO.flapTip(u)) <= chainLen) return +u.toFixed(3);
    }
    return 1;
  };

  // tank: full at rest, drains 6.0-8.4 (line 3), stays low through lines 5-6,
  // refills 17.2-19.6 (line 7) so the tank rises by about 210 px
  S.tankK = t => TF - (TF - TL) * sm(t, 6.0, 8.4) + (TF - TL) * sm(t, 17.2, 19.6);

  // bowl: rises as the tank pours 6.0-8.4 (line 3), drains 11.8-13.9 (line 5), refills 14.0-16.8
  S.bowlK = t =>
    BR + (BH - BR) * sm(t, 6.0, 8.4)
       - (BH - BL) * sm(t, 11.8, 13.9)
       + (BR - BL) * sm(t, 14.0, 16.8);

  // pipe: fills and climbs over the bend 8.8-11.4 (line 4), empties 11.8-13.9 (line 5), refills 14.2-16.8
  S.pipeK = t =>
    PR + (1 - PR) * sm(t, 8.8, 11.4)
       - sm(t, 11.8, 13.9)
       + PR * sm(t, 14.2, 16.8);

  // handle: pushed 3.0-3.8, held, released by 5.6 (line 2)
  S.handleTurn = t => sm(t, 3.0, 3.8) - sm(t, 4.8, 5.6);

  // flap: lifts 3.2-4.2 (line 2), stays up while the tank drains, closes 13.8-14.6 (line 6);
  // never lower than the chain needs for the current handle turn
  S.flapUp = t =>
    Math.min(1, Math.max(
      sm(t, 3.2, 4.2) - sm(t, 13.8, 14.6),
      minUp(S.handleTurn(t))
    ));

  // tap: opens 14.0-14.3 (line 6), pours until 19.0, closes by 19.6 (line 7)
  S.tapOpen = t => sm(t, 14.0, 14.3) - sm(t, 19.0, 19.6);

  // float: rides exactly on the tank water surface, computed as level() does
  S.floatY = t => GEO.tankSurface(S.tankK(t));
})();

if (typeof draw === 'function') __d["clock"] = draw; if (typeof drawTop === 'function') __top["clock"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["drawings"] = draw; if (typeof drawTop === 'function') __top["drawings"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["drawings"] = e.message; }
try { (() => {
// ===== role "motion": the picture of every second (uses S.art and the S.* clocks only) =====
const A = S.art;

// the person is moved 60 px left as a whole, so his right edge stays inside 1060 during the push (3.0-5.6 s)
const PERSON_DX = -60;

function draw(g, t) {
  const turn = S.handleTurn(t);                 // handle push 3.0-5.6
  const up = S.flapUp(t);                       // flap lift 3.2-4.2, closes 13.8-14.6
  const tk = S.tankK(t);                        // tank drains 6.0-8.4, refills 14.3-19.6
  const bk = S.bowlK(t);                        // bowl level
  const pk = S.pipeK(t);                        // pipe fill and empty
  const pour = Math.max(0, Math.min(1, (t - 6.0) / 0.4, (8.4 - t) / 0.4));  // stream down the neck 6.0-8.4
  const open = S.tapOpen(t);                    // tap 14.0-19.6
  const surf = S.floatY(t);                     // float rides on the tank water

  A.ground(g);
  A.pipe(g);
  A.pipewater(g, pk, t);
  A.bowl(g);
  A.bowlwater(g, bk, pour);
  A.tank(g);
  A.tankwater(g, tk);
  A.flap(g, up);
  A.chain(g, turn, up);
  A.float(g, surf);
  A.tap(g, open);
  A.tapflow(g, t, open, surf);
  A.handle(g, turn);
  // the person is moved left as a whole so his right edge stays inside the frame during the handle push
  g.at({ x: PERSON_DX, y: 0 }, g => A.person(g, t, turn));
}

// labels lie over everybody; each is 1-3 words and shown only in its own window
function drawTop(g, t) {
  if (t >= 0.3 && t < 2.7)
    g.label("Cistern", [460, 600], [0, -70], { at: 0.3 });
  if (t >= 3.0 && t < 5.7)
    g.label("Lever", [700, 665], [-40, -120], { at: 3.0 });
  if (t >= 3.0 && t < 5.7)
    g.label("Seal", [455, 900], [-200, -30], { at: 3.0 });
  if (t >= 8.8 && t < 14.0)
    g.label("Trap", [785, 1050], [-40, -70], { at: 8.8 });
  if (t >= 14.3 && t < 17.0)
    g.label("Spout", [270, 632], [-40, -70], { at: 14.3 });
}

if (typeof draw === 'function') __d["motion"] = draw; if (typeof drawTop === 'function') __top["motion"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["motion"]], [__top, ["motion"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
