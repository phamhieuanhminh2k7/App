globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet: geometry, colours, and the state functions (timing in seconds).
// Keyframes are [second, value]; values move smoothly between keys and hold outside them.
const K = (t, keys) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, va] = keys[i], [b, vb] = keys[i + 1];
    if (t <= b) {
      const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
      return va + (vb - va) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
};

S.geo = {
  ground: { y: 1260 },
  // Tank: open box, floor at y1. Water surface is computed the same way as level().
  tank: { x0: 240, y0: 260, x1: 600, y1: 620 },
  outlet: { x: 420, y: 620, w: 90 },            // hole in the tank floor
  // Bowl: glass shape, top 760, bottom 1010.
  bowl: [[330, 760], [510, 760], [580, 900], [540, 1010], [300, 1010], [260, 900]],
  // Bent pipe (trap): starts inside the bowl's bottom, bends behind it, rises at the right.
  pipe: { points: [[420, 1000], [420, 1140], [760, 1140], [760, 1000]], w: 70 },
  handle: { pivot: { x: 640, y: 330 }, end: { x: 700, y: 300 } },
  // Chain runs from the handle arm end (on the handle) down to the top of the flap.
  chain: { from: { x: 700, y: 300 }, to: { x: 420, y: 604 } },
  // Flap: sits on the tank floor over the outlet when closed; hinge at its left edge.
  flap: { x: 420, y: 612, w: 90, h: 16, hinge: { x: 376, y: 612 } },
  float: { x: 520, r: 34 },                      // rides on the tank water surface
  tap: { x: 600, y: 430, dir: -1 },              // mounted on the tank's right wall, spout points inward
  person: { x: 880, h: 720 },                    // stands beside the toilet, right side
};

S.col = {
  water: "#2f8fd8",                              // the one blue for all water
  ground: "#7cc36a",
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#b8c2c9",
  handle: "#5a6470",
  chain: "#3d4650",
  flap: "#d9534a",
  float: "#f2b33d",
  tap: "#a7b1ba",
  person: "#e8604c",
};

// How full, 0..1 (smooth between the keys).
S.tankK = t => K(t, [[0, 1], [6.0, 1], [8.4, 0.2], [14.3, 0.2], [17.2, 0.25], [19.6, 0.7]]);
S.bowlK = t => K(t, [[0, 0.8], [6.0, 0.8], [8.4, 1], [11.8, 1], [13.9, 0.3], [19.6, 0.8]]);
S.pipeK = t => K(t, [[0, 0.35], [8.8, 0.35], [11.4, 1], [13.9, 1], [14.8, 0.35], [19.6, 0.35]]);

// Open/closed and pushed/rest.
S.flapUp = t => K(t, [[0, 0], [3.0, 0], [5.0, 1], [8.4, 1], [10.0, 0]]);
S.handleTurn = t => K(t, [[0, 0], [3.0, 0], [4.4, 1], [5.6, 1], [6.6, 0]]);
S.tapOpen = t => K(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

// Float centre = tank water surface, exactly as level() computes it for the tank rectangle.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// State functions: what happens when (seconds), following the narrator's lines.
// Relies on K() and S.geo from the shared sheet.

// Tank: full until the push (6.0), drains fast through line 3, stays low through the flush,
// then refills from the tap in lines 6-7.
S.tankK = t => K(t, [[0, 1], [6.0, 1], [8.0, 0.1], [14.3, 0.1], [17.2, 0.25], [19.6, 0.75]]);

// Bowl: rises during line 3 (6.0-8.4), stays full through the pipe filling,
// then drains fast during line 5 (11.8-13.9).
S.bowlK = t => K(t, [[0, 0.5], [6.0, 0.5], [8.4, 1], [11.8, 1], [13.9, 0.1], [19.6, 0.6]]);

// Pipe: empty at rest, fills and climbs during line 4 (8.8-11.4), drains with the bowl in line 5.
S.pipeK = t => K(t, [[0, 0.2], [8.8, 0.2], [11.4, 1], [13.9, 1], [14.8, 0.2], [19.6, 0.2]]);

// Flap: closed at rest, goes fully up during line 2 (3.0-5.6), closes after the flush.
S.flapUp = t => K(t, [[0, 0], [3.0, 0], [4.2, 1], [8.4, 1], [10.0, 0]]);

// Handle: pushed during line 2 (3.0-5.6), returns to rest after the flap is up.
S.handleTurn = t => K(t, [[0, 0], [3.0, 0], [3.9, 1], [5.6, 1], [6.4, 0]]);

// Tap: opens at the drop of the float (14.0), runs through line 6, closes in line 7.
S.tapOpen = t => K(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

// Float centre = tank water surface, exactly as level() computes it for the tank rectangle.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
// ROOM: ground, empty tank, bowl and bent pipe, and their labels.
function draw(g, t) {
  // Ground first (painted over the whole picture).
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground.y, S.col.ground, { hill: 30 });

  // Far to near: pipe (behind the bowl), then bowl, then tank.
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe;
    const h = P.w / 2;                 // half width of the tube
    // Outer wall of the bent tube.
    g.line([[420 - h, 1000], [420 - h, 1140 + h], [760 + h, 1140 + h], [760 + h, 1000]],
      { w: 10, color: "#6f7b86", fill: null });
    // Inner wall of the bent tube.
    g.line([[420 + h, 1000], [420 + h, 1140 - h], [760 - h, 1140 - h], [760 - h, 1000]],
      { w: 10, color: "#6f7b86", fill: null });
  });

  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    const closed = B.concat([B[0]]);   // close the glass outline
    g.line(closed, { w: 12, color: "#6f7b86", fill: null });
  });

  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    const o = S.geo.outlet;
    const left = o.x - o.w / 2;        // the hole in the floor
    const right = o.x + o.w / 2;
    // Open box: left wall and floor up to the hole.
    g.line([[T.x0, T.y0], [T.x0, T.y1], [left, T.y1]], { w: 14, color: S.col.tank, fill: null });
    // Floor after the hole and right wall, open at the top.
    g.line([[right, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 14, color: S.col.tank, fill: null });
    // Dark edge so the light tank reads against the sky.
    g.line([[T.x0, T.y0], [T.x0, T.y1], [left, T.y1]], { w: 4, color: "#6f7b86", fill: null });
    g.line([[right, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 4, color: "#6f7b86", fill: null });
  });
}

// Labels lie over everybody. At most 3 here, 1 to 3 words each, inside x 40 to 1040,
// never on the subtitle band y 1385 to 1515.
function drawTop(g, t) {
  g.label("Tank", [240, 260], [-100, -60], { at: at("tank") });
  g.label("Bowl", [300, 880], [-200, 0], { at: at("bowl") });
  g.label("Trap pipe", [385, 1140], [-170, 0], { at: at("pipe") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function waterRamp(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i][0], va = keys[i][1];
    const b = keys[i + 1][0], vb = keys[i + 1][1];
    if (t <= b) {
      const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
      return va + (vb - va) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
}

function draw(g, t) {
  // Same numbers as the shared sheet, computed here so this file does not depend on K.
  const tankK = waterRamp(t, [[0, 1], [6.0, 1], [8.4, 0.2], [14.3, 0.2], [17.2, 0.25], [19.6, 0.7]]);
  const bowlK = waterRamp(t, [[0, 0.8], [6.0, 0.8], [8.4, 1], [11.8, 1], [13.9, 0.3], [19.6, 0.8]]);
  const pipeK = waterRamp(t, [[0, 0.35], [8.8, 0.35], [11.4, 1], [13.9, 1], [14.8, 0.35], [19.6, 0.35]]);
  const tapK = waterRamp(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

  // Tank water: the rectangle of the tank.
  const tankPts = [[240, 260], [600, 260], [600, 620], [240, 620]];
  // Bowl water: the glass shape of the bowl.
  const bowlPts = [[330, 760], [510, 760], [580, 900], [540, 1010], [300, 1010], [260, 900]];
  // Pipe water: the inside of the bent pipe (70 wide, legs at x 420 and x 760, bend at y 1140).
  const tubePts = [[385, 1000], [455, 1000], [455, 1105], [725, 1105], [725, 1000], [795, 1000], [795, 1175], [385, 1175]];

  g.at({ id: "tankwater" }, g => {
    level(g, tankPts, { k: tankK, color: S.col.water });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, bowlPts, { k: bowlK, color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    level(g, tubePts, { k: pipeK, color: S.col.water });
  });

  // Tap stream: from the spout tip (tap at x 600, y 430, spout points left) down to the tank water surface.
  if (t >= 14.0 && t < 19.9 && tapK > 0.01) {
    // Surface of the tank water, same formula as level() for the tank rectangle (bottom 620, top 260).
    const sy = 620 + 14 - tankK * (620 - 260 + 28);
    g.at({ id: "tapflow" }, g => {
      g.line([[570, 444], [570, sy]], { w: 14, color: S.col.water, soft: true, draw: tapK });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// Mechanism: handle, chain, flap, float, tap.
// Guard: use the shared K() if present, otherwise provide the same function.
if (typeof K === "undefined") {
  globalThis.K = function (t, keys) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 0; i < keys.length - 1; i++) {
      const [a, va] = keys[i], [b, vb] = keys[i + 1];
      if (t <= b) {
        const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
        return va + (vb - va) * (u * u * (3 - 2 * u));
      }
    }
    return keys[keys.length - 1][1];
  };
}

function draw(g, t) {
  const flapK = S.flapUp(t);
  const hk = S.handleTurn(t);
  const tapK = S.tapOpen(t);
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;

  // Handle: pivot at the tank's top right; the arm end lifts when pushed.
  const hp = S.geo.handle.pivot;
  const he = S.geo.handle.end;
  const th = -hk * 0.5;
  const dx = he.x - hp.x, dy = he.y - hp.y;
  const hx = hp.x + dx * Math.cos(th) - dy * Math.sin(th);
  const hy = hp.y + dx * Math.sin(th) + dy * Math.cos(th);

  g.at({ id: "handle" }, g => {
    g.line([[hp.x, hp.y], [hx, hy]], { w: 18, color: S.col.handle, line: 0 });
    g.circle(hp.x, hp.y, 14, { fill: S.col.handle, line: 0 });
    g.circle(hx, hy, 10, { fill: S.col.handle, line: 0 });
  });

  // Flap: hinged at its left edge, rotates up when lifted.
  const fl = S.geo.flap;
  const a2 = flapK * -65 * Math.PI / 180;
  const ca = Math.cos(a2), sa = Math.sin(a2);
  const hX = fl.hinge.x, hY = fl.hinge.y;
  const L = fl.w, hh = fl.h / 2;
  const nx = -sa * hh, ny = ca * hh;
  const fX = hX + L * ca, fY = hY + L * sa;

  g.at({ id: "flap" }, g => {
    g.shape([
      [hX + nx, hY + ny],
      [fX + nx, fY + ny],
      [fX - nx, fY - ny],
      [hX - nx, hY - ny]
    ], { fill: S.col.flap, line: 0 });
  });

  // Chain: from the handle arm end down to the top middle of the flap.
  const mX = hX + (L / 2) * ca, mY = hY + (L / 2) * sa;
  const ex = mX - nx, ey = mY - ny;

  g.at({ id: "chain" }, g => {
    g.line([[hx, hy], [ex, ey]], { w: 8, color: S.col.chain, line: 0, soft: true });
  });

  // Float: rides on the tank water surface, with its arm.
  g.at({ id: "float" }, g => {
    g.line([[fx, fy - fr], [fx + 60, fy - fr - 40]], { w: 8, color: S.col.float, line: 0 });
    g.circle(fx, fy, fr, { fill: S.col.float, line: 0 });
  });

  // Tap: mounted on the tank's right wall (x 600), spout pointing inward.
  const tp = S.geo.tap;
  g.at({ id: "tap" }, g => {
    g.rect(tp.x + 25, tp.y - tapK * 6, 50, 26, { fill: S.col.tap, round: 8, line: 0 });
    g.rect(tp.x - 14, tp.y, 28, 16, { fill: S.col.tap, round: 6, line: 0 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const x = S.geo.person.x - 100 * ease(t, 0.3, 2.6);
  const reach = ease(t, 3.0, 4.4) * (1 - ease(t, 5.6, 6.6));
  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: S.geo.ground.y,
      h: S.geo.person.h,
      turn: -1,
      shirt: S.col.person,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: ["calm", "happy", ease(t, 16.8, 18)] },
      do: [point(reach, [700, 300])]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
