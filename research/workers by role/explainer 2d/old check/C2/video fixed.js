globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Screen coords, y down. Side view: person at left, toilet to the right, tank on top, bowl below, trap behind (right of) bowl.
S.geo = {
  groundY: 1320,
  tank: { x0: 460, y0: 500, x1: 940, y1: 820, wall: 14 },   // open-topped box with a floor
  // outlet: the gap in the tank floor under the flap. The floor line is broken from x0 to x1.
  outlet: { x0: 545, x1: 625, y: 820 },
  // flush channel from the outlet down into the bowl (outline drawn in "bowl"; its falling water drawn in "bowlwater", only while the tank drains)
  channel: { x: 585, w: 56, y0: 828, y1: 900 },
  // closed outline of the bowl's INSIDE, for level(); the top edge (first to last point) is open: do not stroke it
  bowl: [[420,890],[405,960],[450,1070],[530,1150],[620,1160],[690,1135],[700,1090],[700,890]],
  bowlFoot: [[500,1150],[650,1160],[680,1320],[480,1320]],   // porcelain stand, part of "bowl", drawn under it
  // trap centre line, starts inside the bowl's lower right, rises over the bend, drops into the ground
  pipe: { pts: [[680,1115],[760,1125],[820,1060],[850,970],[900,950],[940,990],[950,1100],[950,1320]], w: 70 },
  // pipe water = the centre line from its start up to fraction S.pipeK(t) of its length (same pts, width w - 14)
  pipeRest: 0.30, pipeCrest: 0.47,
  // levels for level(): surface y = y1 + 14 - k*(y1 - y0 + 28)
  tankFull: 0.72, tankLow: 0.18, bowlRest: 0.48, bowlHigh: 0.80, bowlLow: 0.12,
  // handle: lever turns about pivot by angle(turn) degrees (canvas rotate: negative = right end goes up)
  handle: { pivot: [460,580], grip: [405,580], arm: [590,590], deg: -20 },
  // flap: hinged at its left end, lies on the tank floor over the outlet when closed; chain hooks on at distance "hook" from hinge
  flap: { hinge: [537,813], len: 100, hook: 75, deg: -70, thick: 16 },
  float: { x: 740, r: 45 },                               // its y is S.floatY(t)
  // tap: fixed on the inside of the right wall, above the full water. Float arm runs from armPivot to the float's middle
  tap: { wall: [940,535], mouth: [880,545], armPivot: [905,560] },
  flowX: 880,                                             // tap water falls from mouth to the tank water surface
  person: { x: 235, y: 1320, h: 850 }                     // faces right; stays left of x 395 except the reaching hand
};
// Point at distance d along a part that turns about c: rest point p, turned by deg*k
S.geo.turn = (c, p, deg, k) => {
  const a = deg * k * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
// Use these so that hand, lever, chain and flap meet (turn = S.handleTurn(t), up = S.flapUp(t))
S.geo.gripAt = turn => S.geo.turn(S.geo.handle.pivot, S.geo.handle.grip, S.geo.handle.deg, turn);   // the person's hand goes here
S.geo.armAt = turn => S.geo.turn(S.geo.handle.pivot, S.geo.handle.arm, S.geo.handle.deg, turn);     // chain top
S.geo.hookAt = up => { const f = S.geo.flap; return S.geo.turn(f.hinge, [f.hinge[0] + f.hook, f.hinge[1] - f.thick / 2], f.deg, up); };  // chain bottom
S.col = {
  sky: ["#f6ecd9", "#efe0c4"], ground: "#b98e62",
  porcelain: "#ffffff", inside: "#eef3f5", line: "#3d4a57",
  water: "#4aa8ea",                                       // the ONLY water blue
  handle: "#c3ccd4", chain: "#6b737c", flap: "#d9534a", float: "#f2a93b", arm: "#8a939c", tap: "#9aa6b2",
  shirt: "#5aa66a", pants: "#3f5a80", skin: "#eab48c", hair: "#4a3226",
  label: "#2b3440", plate: "#ffffff"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// STATE: what happens when. Each function returns a value for second t.

// Owner's note: a full tank's water top stands halfway down from the rim (y0) to the floor (y1).
// Surface y = y1 + 14 - k*(y1 - y0 + 28) = 660  ->  k = (834 - 660) / 348 = 0.5
S.geo.tankFull = 0.5;

// Tank: full until 6.0, drains to low by 8.4, stays low, refills 14.0 to 19.6.
S.tankK = t =>
  S.geo.tankFull
  - (S.geo.tankFull - S.geo.tankLow) * ease(t, 6.0, 8.4)
  + (S.geo.tankFull - S.geo.tankLow) * ease(t, 14.0, 19.6);

// Bowl: rests, rises 6.0 to 8.4 as the tank pours, drains 11.8 to 13.9 through the trap.
S.bowlK = t =>
  S.geo.bowlRest
  + (S.geo.bowlHigh - S.geo.bowlRest) * ease(t, 6.0, 8.4)
  - (S.geo.bowlHigh - S.geo.bowlLow) * ease(t, 11.8, 13.9);

// Pipe: fills 8.8 to 10.6 to the crest, flows over it, empties back to rest by 13.9.
S.pipeK = t =>
  S.geo.pipeRest
  + (S.geo.pipeCrest - S.geo.pipeRest) * ease(t, 8.8, 10.6)
  - (S.geo.pipeCrest - S.geo.pipeRest) * ease(t, 12.0, 13.9);

// Flap: lifted 3.0 to 4.6 by the chain, closed again 14.3 to 16.0.
S.flapUp = t =>
  ease(t, 3.0, 4.6) - ease(t, 14.3, 16.0);

// Handle: pushed 3.0 to 4.2, released back to rest by 5.6.
S.handleTurn = t =>
  ease(t, 3.0, 4.2) - ease(t, 5.0, 5.6);

// Tap: opens 14.0 to 14.3, closes 17.2 to 17.6 when the float rises.
S.tapOpen = t =>
  ease(t, 14.0, 14.3) - ease(t, 17.2, 17.6);

// Float: rides on the tank water surface, computed exactly as level() does
// (surface y = bottom + 14 - k * (bottom - top + 28)).
S.floatY = t =>
  S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.ground(S.geo.groundY, S.col.ground);

  // the bent pipe (behind the bowl): dark outline, then the empty inside
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe;
    g.line(P.pts, { w: P.w + 14, color: S.col.line });
    g.line(P.pts, { w: P.w, color: S.col.inside });
  });

  // the tank: open box with a floor; the floor has a gap over the outlet
  g.at({ id: "tank" }, g => {
    g.rect(700, 660, 480, 320, { fill: S.col.inside, line: 0 });   // inside, x 460-940, y 500-820
    g.rect(502, 827, 84, 14, { fill: S.col.porcelain });            // floor left of outlet
    g.rect(783, 827, 315, 14, { fill: S.col.porcelain });           // floor right of outlet
    g.rect(467, 667, 14, 334, { fill: S.col.porcelain });           // left wall
    g.rect(933, 667, 14, 334, { fill: S.col.porcelain });           // right wall
  });

  // the bowl: stand, empty inside, open top (outline without the top edge), flush channel
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlFoot, { fill: S.col.porcelain });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line(S.geo.bowl, { w: 14, color: S.col.line });
    g.line([[557, 828], [557, 900]], { w: 10, color: S.col.line });
    g.line([[613, 828], [613, 900]], { w: 10, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("Tank", [700, 500], [0, -50], { at: line(2).s });
  g.label("Trap", [900, 920], [-50, -50], { at: line(4).s });
  g.label("Bowl", [600, 1160], [0, 80], { at: line(5).s });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// Owner's fix: the refill must rise at least 60 px inside 17.2-19.6.
// It starts slowly (quadratic) so most of the 111 px rise lands after 17.2.
// Same start (14.0), same end (19.6), same full level (tankFull) as before.
S.tankK = t => {
  const range = S.geo.tankFull - S.geo.tankLow;
  let u = (t - 14.0) / 5.6;
  if (u < 0) u = 0;
  if (u > 1) u = 1;
  return S.geo.tankFull
    - range * ease(t, 6.0, 8.4)
    + range * u * u;
};

function draw(g, t) {
  const G = S.geo;
  const W = S.col.water;

  // Points of the tank's inside (the water stays inside these).
  const tankPts = [
    [G.tank.x0 + G.tank.wall, G.tank.y0],
    [G.tank.x1 - G.tank.wall, G.tank.y0],
    [G.tank.x1 - G.tank.wall, G.tank.y1],
    [G.tank.x0 + G.tank.wall, G.tank.y1]
  ];

  // Surface height from a level k, same rule as level() and S.floatY.
  function surfaceY(pts, k) {
    let top = Infinity, bottom = -Infinity;
    for (const p of pts) {
      if (p[1] < top) top = p[1];
      if (p[1] > bottom) bottom = p[1];
    }
    return bottom + 14 - k * (bottom - top + 28);
  }

  // Keeps only the part of a closed polygon at or below the line y = ys.
  function clipBelow(poly, ys) {
    const out = [];
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length];
      const ain = a[1] >= ys, bin = b[1] >= ys;
      if (ain) out.push(a);
      if (ain !== bin) {
        const f = (ys - a[1]) / (b[1] - a[1]);
        out.push([a[0] + (b[0] - a[0]) * f, ys]);
      }
    }
    return out;
  }

  // Returns the first part of a polyline up to fraction k of its total length.
  function partial(pts, k) {
    const segs = [];
    let L = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const len = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      segs.push(len);
      L += len;
    }
    const want = Math.max(0, Math.min(1, k)) * L;
    const out = [pts[0]];
    let acc = 0;
    for (let i = 0; i < segs.length; i++) {
      if (acc + segs[i] >= want) {
        const f = segs[i] === 0 ? 0 : (want - acc) / segs[i];
        const a = pts[i], b = pts[i + 1];
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        return out;
      }
      acc += segs[i];
      out.push(pts[i + 1]);
    }
    return out;
  }

  // Tank water: full, drains to low by 8.4, refills 14.0 to 19.6.
  g.at({ id: "tankwater" }, g => {
    const ys = surfaceY(tankPts, S.tankK(t));
    const poly = clipBelow(tankPts, ys);
    if (poly.length >= 3) {
      g.shape(poly, { fill: W, line: 0 });
    }
  });

  // Bowl water, plus the falling water in the flush channel while the tank drains.
  g.at({ id: "bowlwater" }, g => {
    const ys = surfaceY(G.bowl, S.bowlK(t));
    const poly = clipBelow(G.bowl, ys);
    if (poly.length >= 3) {
      g.shape(poly, { fill: W, line: 0 });
    }
    if (t >= 6.0 && t <= 8.4) {
      const amp = bump(t, 6.0, 2.4);
      const h = (G.channel.y1 - G.channel.y0) * amp;
      if (h > 0.5) {
        g.rect(G.channel.x, G.channel.y0 + h / 2, G.channel.w, h, { fill: W, line: 0 });
      }
    }
  });

  // Pipe water: fills from the bowl's start up to pipeK(t) of the trap's length.
  g.at({ id: "pipewater" }, g => {
    const P = partial(G.pipe.pts, S.pipeK(t));
    g.line(P, { w: G.pipe.w - 14, color: W, line: 0, soft: true });
  });

  // Tap stream: only while the tap is open, falling from the mouth to the tank water surface.
  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0.01) {
    const yEnd = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[G.flowX, G.tap.mouth[1]], [G.flowX, yEnd]], {
        w: 16 * open, color: W, line: 0, soft: true
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// ===== mechanism: handle, chain, flap, float, tap =====
function draw(g, t) {
  const geo = S.geo;
  const H = S.handleTurn(t);   // handle turn
  const U = S.flapUp(t);       // flap lift
  const K = S.tapOpen(t);      // tap valve
  // float centre: its bottom sits exactly on the tank water surface from S.floatY
  const surface = S.floatY(t);
  const Y = surface - geo.float.r;

  g.at({ id: "handle" }, g => {
    const grip = geo.gripAt(H);
    const arm = geo.armAt(H);
    const [px, py] = geo.handle.pivot;
    g.line([grip, geo.handle.pivot, arm], { w: 16, color: S.col.handle });
    g.circle(px, py, 14, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    g.line([geo.armAt(H), geo.hookAt(U)], { w: 8, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    const h = geo.flap.hinge;
    const L = geo.flap.len;
    const th = geo.flap.thick / 2;
    const d = geo.flap.deg;
    const pts = [
      [h[0], h[1] - th],
      [h[0] + L, h[1] - th],
      [h[0] + L, h[1] + th],
      [h[0], h[1] + th]
    ].map(p => geo.turn(h, p, d, U));
    g.shape(pts, { fill: S.col.flap, soft: true, line: 0 });
  });

  // float: rides on the tank water surface; its arm runs from the fixed tap pivot to the float's middle
  g.at({ id: "float" }, g => {
    const fx = geo.float.x;
    const r = geo.float.r;
    const ap = geo.tap.armPivot;
    g.line([[ap[0], ap[1]], [fx, Y]], { w: 10, color: S.col.arm });
    g.circle(fx, Y, r, { fill: S.col.float, line: 0 });
  });

  // tap: fixed spout and valve lever, constant size
  g.at({ id: "tap" }, g => {
    const w = geo.tap.wall;
    const m = geo.tap.mouth;
    const ap = geo.tap.armPivot;
    // metal spout from the tank wall
    g.line([w, m], { w: 26, color: S.col.tap });
    g.circle(w[0], w[1], 18, { fill: S.col.tap, line: 0 });
    // valve lever that lifts as the tap opens
    const lev = geo.turn(w, [w[0], w[1] - 40], -45, K);
    g.line([w, lev], { w: 8, color: S.col.tap });
    // fixed pivot of the float arm
    g.circle(ap[0], ap[1], 9, { fill: S.col.arm, line: 0 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  // hand reaches for the grip while the handle is pushed, then lets go
  const reach = ease(t, 2.6, 3.0) - ease(t, 5.2, 5.8);
  const hand = S.geo.gripAt(S.handleTurn(t));
  // leans in to look at the toilet at the start, then stands straight
  const lean = ease(t, 0.3, 2.0) * (1 - ease(t, 4.6, 5.6));
  // thinking at the start, then pleased once the flush is under way
  const mood = ["think", "joy", ease(t, 4.2, 6.0)];

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: S.geo.person.x,
      y: S.geo.person.y,
      h: S.geo.person.h,
      turn: 1,
      shirt: S.col.shirt,
      pants: S.col.pants,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: mood },
      do: [point(reach, hand), leanBy(lean, 8)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
