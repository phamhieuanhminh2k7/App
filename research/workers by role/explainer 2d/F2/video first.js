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

S.tankK = t => K(t, [[0, 1], [6.0, 1], [8.4, 0.2], [14.3, 0.2], [17.2, 0.25], [19.6, 0.7]]);
S.bowlK = t => K(t, [[0, 0.8], [6.0, 0.8], [8.4, 1], [11.8, 1], [13.9, 0.3], [19.6, 0.8]]);
S.pipeK = t => K(t, [[0, 0.35], [8.8, 0.35], [11.4, 1], [13.9, 1], [14.8, 0.35], [19.6, 0.35]]);

S.flapUp = t => K(t, [[0, 0], [3.0, 0], [5.0, 1], [8.4, 1], [10.0, 0]]);
S.handleTurn = t => K(t, [[0, 0], [3.0, 0], [4.4, 1], [5.6, 1], [6.6, 0]]);
S.tapOpen = t => K(t, [[0, 0], [14.0, 0], [14.3, 1], [17.2, 1], [18.8, 0]]);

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
function draw(g, t) {
  // Tank water: the rectangle of the tank; its surface is S.floatY(t), the same line the float rides on.
  const tankPts = [[240, 260], [600, 260], [600, 620], [240, 620]];
  // Bowl water: the glass shape of the bowl.
  const bowlPts = [[330, 760], [510, 760], [580, 900], [540, 1010], [300, 1010], [260, 900]];
  // Pipe water: the inside of the bent pipe (70 wide, legs at x 420 and x 760, bend at y 1140).
  const tubePts = [[385, 1000], [455, 1000], [455, 1105], [725, 1105], [725, 1000], [795, 1000], [795, 1175], [385, 1175]];

  g.at({ id: "tankwater" }, g => {
    level(g, tankPts, { k: S.tankK(t), color: S.col.water });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, bowlPts, { k: S.bowlK(t), color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    level(g, tubePts, { k: S.pipeK(t), color: S.col.water });
  });

  // Tap stream: from the spout tip (tap at x 600, y 430, spout points left) down to the tank water surface.
  const flow = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && flow > 0.01) {
    const sy = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[570, 444], [570, sy]], { w: 14, color: S.col.water, soft: true, draw: flow });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const tk = S.tankK(t);
  const flapK = S.flapUp(t);
  const hk = S.handleTurn(t);
  const tapK = S.tapOpen(t);
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;

  // Handle: pivot at the tank's top right, arm turns down when pushed.
  const hp = S.geo.handle.pivot;
  const he = S.geo.handle.end;
  const ang = hk * 22; // degrees the arm lifts/turns
  const hx = he.x + Math.sin(ang * Math.PI / 180) * 0;
  const hy = he.y + hk * 30;

  g.at({ id: "handle" }, g => {
    g.line([[hp.x, hp.y], [hx, hy]], { w: 18, color: S.col.handle, line: 0 });
    g.circle(hp.x, hp.y, 14, { fill: S.col.handle, line: 0 });
    g.circle(hx, hy, 10, { fill: S.col.handle, line: 0 });
  });

  // Chain: from the handle arm end down to the top of the flap, sagging when slack.
  const cf = S.geo.chain.from;
  const ct = S.geo.chain.to;
  const lift = flapK * 0; // flap rises: chain stays attached to the flap top
  const fTopY = S.geo.flap.y - S.geo.flap.h / 2 - flapK * 60;
  const chainStartX = hx, chainStartY = hy;
  const chainEndX = ct.x, chainEndY = fTopY + 0;
  const slack = Math.max(0, 1 - hk) * 0; // chain is taut between handle and flap
  g.at({ id: "chain" }, g => {
    g.line([[chainStartX, chainStartY], [chainEndX, chainEndY]], { w: 8, color: S.col.chain, line: 0, soft: true });
  });

  // Flap: sits on the tank floor over the outlet when closed; hinges at its left edge and lifts.
  const fl = S.geo.flap;
  const ang2 = flapK * -65 * Math.PI / 180;
  const hingeX = fl.hinge.x, hingeY = fl.hinge.y;
  const cx = hingeX + Math.cos(ang2) * (fl.w / 2 + 0);
  const cy = hingeY + Math.sin(ang2) * (fl.w / 2 + 0);
  g.at({ id: "flap" }, g => {
    g.shape([
      [hingeX, hingeY - fl.h / 2],
      [hingeX + fl.w * Math.cos(ang2), hingeY + fl.w * Math.sin(ang2) - fl.h / 2],
      [hingeX + fl.w * Math.cos(ang2), hingeY + fl.w * Math.sin(ang2) + fl.h / 2],
      [hingeX, hingeY + fl.h / 2]
    ], { fill: S.col.flap, line: 0 });
  });

  // Float: rides on the tank water surface, arm to the tank wall pivot.
  g.at({ id: "float" }, g => {
    g.line([[fx, fy - fr], [fx + 60, fy - fr - 40]], { w: 8, color: S.col.float, line: 0 });
    g.circle(fx, fy, fr, { fill: S.col.float, line: 0 });
  });

  // Tap: mounted on the tank's right wall, spout pointing inward.
  const tp = S.geo.tap;
  g.at({ id: "tap" }, g => {
    g.rect(tp.x + 40, tp.y, 60, 26, { fill: S.col.tap, round: 8, line: 0 });
    g.rect(tp.x + 90, tp.y - 14, 22, 40, { fill: S.col.tap, round: 6, line: 0 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "person" }, g => {
    man(g, {
      x: S.geo.person.x,
      y: S.geo.ground.y,
      h: S.geo.person.h,
      turn: -1,
      shirt: S.col.person,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: ["calm", "happy", ease(t, 16.8, 18)] },
      do: [
        shrug(bump(t, 0.3, 2.3)),
        push(S.handleTurn(t), t)
      ]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
