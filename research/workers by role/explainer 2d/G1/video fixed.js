globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
S.geo = {
  groundY: 1320,
  // TANK: inner rectangle. Room draws its walls just OUTSIDE it (open top, floor at y1 with a gap at the hole).
  tank: { x0: 180, y0: 560, x1: 620, y1: 900 },
  tankPts: [[180,560],[620,560],[620,900],[180,900]],   // use exactly these in level()
  hole: { x0: 385, x1: 475, y: 900 },                   // outlet in the tank floor, closed by the flap
  // Short duct from the hole down into the bowl. Room outlines it; the water role draws the pour in it (inside group bowlwater).
  duct: [[388,900],[472,900],[472,1000],[388,1000]],
  // BOWL: inner outline, open at the top. Use exactly these in level().
  bowl: [[250,990],[620,990],[590,1100],[500,1190],[340,1190],[270,1175],[255,1100]],
  // PIPE (trap): centre line from the bowl end, over the bend (top near [145,1015]), down into the floor.
  pipe: [[290,1150],[220,1150],[190,1110],[180,1050],[145,1015],[110,1050],[100,1130],[100,1320]],
  pipeW: 56,                                            // inner width; water inside it is a bit narrower (48)
  // HANDLE: one rigid lever through the right tank wall. It turns about pivot by S.handleTurn(t)*deg, clockwise on screen.
  handle: { pivot: [620,620], armEnd: [465,620], outEnd: [710,620], deg: 20 },
  // FLAP: a lid from hinge to tip (at rest flat on the floor); turns by S.flapUp(t)*deg, counter-clockwise (tip goes up).
  flap: { hinge: [382,892], tip: [478,892], deg: 45, thick: 16 },
  // CHAIN: from S.armEnd(S.handleTurn(t)) to S.flapTip(S.flapUp(t))
  float: { x: 320, r: 30 },                             // centre y = S.floatY(t)
  tap: { x: 215, y: 578, wallX: 180 },                  // x,y = the spout mouth; body joins the left wall
  floatArm: [215,565],                                  // the float's arm runs from here to [float.x, S.floatY(t)]
  tapflowX: 215,                                        // stream falls from tap.y to the tank water surface
  person: { x: 850, y: 1320, h: 760, turn: -1 },        // y = feet; faces left, his hand reaches handle.outEnd
  // Labels: [text, point on the thing, where the word stands (absolute middle)]
  labels: [
    ["tank", [400,560], [400,500]],
    ["float", [320,650], [110,480]],
    ["flap", [478,892], [720,930]],
    ["bowl", [590,1100], [690,1190]],
    ["bent pipe", [100,1230], [260,1280]]
  ]
};

// Geometry helpers (no timing). k = 0..1
S.rot = (p, c, deg) => {
  const a = deg * Math.PI / 180, dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
S.armEnd = k => S.rot(S.geo.handle.armEnd, S.geo.handle.pivot, k * S.geo.handle.deg);
S.outEnd = k => S.rot(S.geo.handle.outEnd, S.geo.handle.pivot, k * S.geo.handle.deg);   // the person's hand goes here
S.flapTip = k => S.rot(S.geo.flap.tip, S.geo.flap.hinge, -k * S.geo.flap.deg);
S.surfaceY = (pts, k) => {                              // same rule as level()
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};

// Meaning of the fill values (the state role decides when):
// tankK: full = 0.8 (surface y about 620), emptied = 0.12 (about 870)
// bowlK: resting = 0.5, flushing high = 0.8, sucked out = 0.1
// pipeK: fraction of the pipe's centre-line LENGTH filled, counted from the bowl end.
//        resting = 0.28 (held below the bend), over the bend > 0.5, full = 1

S.col = {
  water: "#4aa8ea",                                     // ALL water, no other blue anywhere
  bg: ["#f6ead7", "#fdf6ea"], ground: "#b98a62",
  china: "#ffffff", chinaEdge: "#5b6470", inside: "#eef1f4",
  metal: "#aab3bd", metalDark: "#5b6470", chain: "#6d747c",
  flap: "#d9534a", float: "#f2a03d",
  shirt: "#5fae6e", hair: "#4a3428", skin: "#f0bd94",
  text: "#2f3640", plate: "#ffffff"
};
// Layer order, far to near: room, water, mechanism, person; labels in drawTop.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
const c01 = v => Math.max(0, Math.min(1, v));

// Tank: drains into the bowl (6.0-8.4), refills after the tap opens (16.8-19.4)
// Full = 0.5 (water top halfway down from the rim at y 560 to the floor at y 900, about y 730)
// Emptied = 0.12 (about y 870)
S.tankK = t => {
  const drain = ease(t, 6.0, 8.4), fill = ease(t, 16.8, 19.4);
  return c01(0.5 - 0.38 * drain + 0.38 * fill);
};

// Bowl: rises clearly as tank water pours in (6.0-8.4, rest 0.5 to high 0.8),
// is sucked out (11.8-13.6, down to 0.1), refills to rest (16.0-18.6)
S.bowlK = t => {
  const up = ease(t, 6.0, 8.4), down = ease(t, 11.8, 13.6), refill = ease(t, 16.0, 18.6);
  return c01(0.5 + 0.3 * up - 0.7 * down + 0.4 * refill);
};

// Pipe: water climbs over the bend (8.8-10.2), stays full, drains back to the resting trap (12.5-15.0)
S.pipeK = t => {
  const rise = ease(t, 8.8, 10.2), drain = ease(t, 12.5, 15.0);
  return c01(0.28 + 0.72 * rise - 0.72 * drain);
};

// Flap: lifts with the chain (3.6-4.6), closes again as the handle returns (13.6-14.4)
S.flapUp = t => c01(ease(t, 3.6, 4.6) - ease(t, 13.6, 14.4));

// Handle: pushed (3.0-3.8), held through the flush, released (13.6-14.2)
S.handleTurn = t => c01(ease(t, 3.0, 3.8) - ease(t, 13.6, 14.2));

// Tap: opens at 14.0-14.4 (water pours out during line 6), closes as the tank refills (17.6-19.2)
S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 17.6, 19.2));

// Float rides on the tank water surface, computed exactly as level() does
S.floatY = t => S.surfaceY(S.geo.tankPts, S.tankK(t));

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe, { w: 68, color: S.col.chinaEdge });
    g.line(S.geo.pipe, { w: 52, color: S.col.inside });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([...S.geo.bowl, S.geo.bowl[0]], { w: 12, color: S.col.chinaEdge });
    g.line([[388, 900], [388, 1000]], { w: 12, color: S.col.chinaEdge });
    g.line([[472, 900], [472, 1000]], { w: 12, color: S.col.chinaEdge });
  });

  g.at({ id: "tank" }, g => {
    g.shape(S.geo.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[172, 560], [172, 908], [385, 908]], { w: 16, color: S.col.chinaEdge });
    g.line([[628, 560], [628, 908], [475, 908]], { w: 16, color: S.col.chinaEdge });
  });
}

function drawTop(g, t) {
  g.label("tank", [400, 560], [0, -60]);
  g.label("float", [320, 650], [-210, -170]);
  g.label("flap", [478, 892], [242, 38]);
  g.label("bowl", [590, 1100], [100, 90]);
  g.label("bent pipe", [100, 1230], [160, 50]);
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// ===== role "water": all water, only water =====

// Local clamp, so this file does not depend on the state file's helper.
const wc01 = v => Math.max(0, Math.min(1, v));

// Returns the first part of a polyline, as far as the fraction frac of its total length.
function waterPartial(pts, frac) {
  const segs = [];
  let L = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push(d);
    L += d;
  }
  let want = wc01(frac) * L;
  const out = [pts[0]];
  for (let i = 0; i < segs.length; i++) {
    const a = pts[i], b = pts[i + 1], d = segs[i];
    if (want >= d) {
      out.push(b);
      want -= d;
    } else {
      const f = d > 0 ? want / d : 0;
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  // Tank water: drains 6.0-8.4, refills 16.8-19.4
  g.at({ id: "tankwater" }, g => {
    const k = S.tankK(t);
    if (k > 0.001) {
      level(g, S.geo.tankPts, { k: k, color: S.col.water });
    }
  });

  // Bowl water: pour column down the duct (6.0-8.4), rises, is sucked out, refills to rest.
  // The group is always entered so the part is present in every second.
  g.at({ id: "bowlwater" }, g => {
    const pourK = wc01(ease(t, 6.0, 6.4) - ease(t, 8.0, 8.4));
    if (pourK > 0.001) {
      const h = 100 * pourK;
      g.rect(430, 900 + h / 2, 60, h, { fill: S.col.water, line: 0 });
    }
    const k = S.bowlK(t);
    if (k > 0.001) {
      level(g, S.geo.bowl, { k: k, color: S.col.water });
    }
  });

  // Pipe water: fills from the bowl end, over the bend, and drains back to rest.
  // The group is always entered so the part is present in every second.
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    if (k > 0.001) {
      const pts = waterPartial(S.geo.pipe, k);
      if (pts.length >= 2) {
        g.line(pts, { w: 48, color: S.col.water });
      }
    }
  });

  // Tap stream: exists from 14.0 to 19.9, pours only while the tap is open,
  // from the spout down to the tank water surface.
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t < 19.9) {
      const open = S.tapOpen(t);
      if (open > 0.01) {
        const y = S.floatY(t);
        g.line([[S.geo.tap.x, S.geo.tap.y], [S.geo.tapflowX, y]], { w: 14, color: S.col.water });
      }
    }
  });
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  // HANDLE: one rigid lever through the right tank wall, turning about its pivot
  const hk = S.handleTurn(t);
  const hA = S.armEnd(hk);
  const hO = S.outEnd(hk);
  const hP = S.geo.handle.pivot;
  g.at({ id: "handle" }, g => {
    g.line([hA, hP, hO], { w: 16, color: S.col.metal });
    g.circle(hP[0], hP[1], 16, { fill: S.col.metalDark });
  });

  // CHAIN: from the handle's arm end to the flap tip, hanging with a small sag
  const fk = S.flapUp(t);
  const hinge = S.geo.flap.hinge;
  const tipK = S.flapTip(fk);
  const A = hA;
  const B = tipK;
  const sag = 10;
  const M = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 2 * sag];
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const u = i / 8;
    const x = (1 - u) * (1 - u) * A[0] + 2 * (1 - u) * u * M[0] + u * u * B[0];
    const y = (1 - u) * (1 - u) * A[1] + 2 * (1 - u) * u * M[1] + u * u * B[1];
    chainPts.push([x, y]);
  }
  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 7, color: S.col.chain });
    chainPts.forEach(p => g.circle(p[0], p[1], 6, { fill: S.col.chain }));
  });

  // FLAP: a lid from its hinge to its tip, lying on the tank floor at rest
  g.at({ id: "flap" }, g => {
    g.line([hinge, tipK], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(hinge[0], hinge[1], 9, { fill: S.col.metalDark });
  });

  // FLOAT: rides on the tank water surface, with its arm up to the tap
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  g.at({ id: "float" }, g => {
    g.line([S.geo.floatArm, [fx, fy]], { w: 8, color: S.col.metal });
    g.circle(fx, fy, fr, { fill: S.col.float });
  });

  // TAP: metal tap body on the left tank wall, with a small lever that lifts when it opens
  const tapOpen = S.tapOpen(t);
  const tapX = S.geo.tap.x;
  const tapY = S.geo.tap.y;
  const wallX = S.geo.tap.wallX;
  const leverPivot = [195, 566];
  const leverTip = S.rot([195, 540], leverPivot, -tapOpen * 40);
  g.at({ id: "tap" }, g => {
    g.line([[wallX, tapY], [tapX, tapY]], { w: 20, color: S.col.metal });
    g.circle(leverPivot[0], leverPivot[1], 7, { fill: S.col.metalDark });
    g.line([leverPivot, leverTip], { w: 8, color: S.col.metalDark });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
const c01 = v => Math.max(0, Math.min(1, v));

// Tank: drains into the bowl (6.0-8.4), refills after the tap opens (16.8-19.4)
S.tankK = t => {
  const drain = ease(t, 6.0, 8.4), fill = ease(t, 16.8, 19.4);
  return c01(0.8 - 0.68 * drain + 0.68 * fill);
};

// Bowl: rises as tank water pours in (6.0-8.4), is sucked out (11.8-13.6), refills to rest (16.0-18.6)
S.bowlK = t => {
  const up = ease(t, 6.0, 8.4), down = ease(t, 11.8, 13.6), refill = ease(t, 16.0, 18.6);
  return c01(0.5 + 0.3 * up - 0.7 * down + 0.4 * refill);
};

// Pipe: water climbs over the bend (8.8-10.2), stays full, drains back to the resting trap (12.5-15.0)
S.pipeK = t => {
  const rise = ease(t, 8.8, 10.2), drain = ease(t, 12.5, 15.0);
  return c01(0.28 + 0.72 * rise - 0.72 * drain);
};

// Flap: lifts with the chain (3.6-4.6), closes again as the handle returns (13.6-14.4)
S.flapUp = t => c01(ease(t, 3.6, 4.6) - ease(t, 13.6, 14.4));

// Handle: pushed (3.0-3.8), held through the flush, released (13.6-14.2)
S.handleTurn = t => c01(ease(t, 3.0, 3.8) - ease(t, 13.6, 14.2));

// Tap: opens at 14.0-14.4, closes as the tank refills (17.6-19.2)
S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 17.6, 19.2));

// Float rides on the tank water surface, computed exactly as level() does
S.floatY = t => S.surfaceY(S.geo.tankPts, S.tankK(t));


// ===== your file (corrected) =====
function draw(g, t) {
  const P = S.geo.person;
  const k = S.handleTurn(t);

  let mood = "calm";
  if (t >= 11.8 && t < 13.9) mood = "shocked";
  else if (t >= 18.6) mood = "happy";

  // The startle pose threw the body out of the frame; keep him in his place,
  // holding the handle, and show the shock through the face only.
  const pose = (t >= 18.6)
    ? cheer(ease(t, 18.6, 19.4), t)
    : push(k, t);

  man(g, {
    id: "person",
    x: P.x,
    y: P.y,
    h: P.h,
    turn: P.turn,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "long",
    face: { mood: mood },
    do: [pose]
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
