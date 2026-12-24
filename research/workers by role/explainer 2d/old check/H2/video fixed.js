globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET: geometry and colours only. Timing functions (S.tankK, S.bowlK, ...) are defined by the state role.
// Coordinates: x right, y DOWN. Everything is above y 1370 and inside x 40..1040.
S.geo = {
  ground: { y: 1360 },
  // Tank: open-top box outline, floor at y1.
  tank: { x0: 200, y0: 240, x1: 680, y1: 600 },
  // Bowl: outline open at the top; the water rim is at rimY.
  bowl: {
    rimY: 880,
    points: [[180, 880], [700, 880], [660, 1040], [580, 1150], [440, 1180], [300, 1150], [220, 1040]]
  },
  // Pipe (trap): centre line starts INSIDE the bowl bottom, runs behind the bowl, bends, ends at the drain.
  pipe: { w: 70, points: [[520, 1130], [520, 1250], [760, 1250], [760, 1340]] },
  // Handle: pivot on the tank's outer right wall; end is where the chain hangs from.
  handle: { pivot: [700, 330], end: [790, 300] },
  // Chain: from the handle's arm end to the flap.
  chain: { from: [790, 300], to: [460, 572] },
  // Flap: closed rubber flap sitting on the tank floor (floor y = 600, so its bottom edge is 600).
  flap: { x: 440, y: 586, w: 120, h: 28, floor: 600 },
  // Float: ball radius 40. Its middle rides on the tank water surface (see surfaceY).
  float: { x: 600, r: 40 },
  // Tap: metal tap at the tank's right wall.
  tap: { x: 668, y: 290 },
  // Person stands right of the toilet; his hand reaches the handle's arm end.
  person: { x: 880 },
  bowlX: 440,
  // Water surface y for tank fill k (0..1). Full (k=1) sits halfway between tank.y0 and tank.y1.
  // bottom + 14 - k * (bottom - mid + 14), with mid = (top + bottom) / 2, top = tank.y0, bottom = tank.y1.
  surfaceY(k) {
    const top = this.tank.y0, bottom = this.tank.y1;
    return bottom + 14 - k * (bottom - (top + bottom) / 2 + 14);
  }
};

S.col = {
  sky: "#dff0f7",
  ground: "#7cc36a",
  water: "#3b9de0",      // the ONE blue for all water (tank, bowl, pipe, tap stream)
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#dfe6ea",
  outline: "#3d4650",
  handle: "#8a94a0",
  chain: "#6b737c",
  flap: "#b5523b",
  float: "#f2c94c",
  tap: "#b8c2cc",
  shirt: "#e8604c",
  skin: "#f1c27d",
  hair: "#3a2a1f",
  label: "#222222"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// STATE: what happens when. Each function takes second t and returns a value.
// sm(t, a, b) rises smoothly from 0 at second a to 1 at second b.
const sm = (t, a, b) => {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
};
const clampK = v => Math.min(1, Math.max(0, v));

// Tank: full and quiet (0.3-6.0), pours down into the bowl (6.0-8.4),
// settles low while the float drops (14.0-16.8), refills after the tap opens (17.2-19.6).
S.tankK = function (t) {
  const v = 1
    - 0.65 * sm(t, 6.0, 8.4)
    - 0.23 * sm(t, 14.0, 16.8)
    + 0.88 * sm(t, 17.2, 19.6);
  return clampK(v);
};

// Bowl: nearly full at rest, rises to full as the tank pours (6.0-8.4),
// drains through the pipe (11.8-13.9), refills a little by the end (14.3-19.6).
S.bowlK = function (t) {
  const v = 0.8
    + 0.2 * sm(t, 6.0, 8.4)
    - 0.85 * sm(t, 11.8, 13.9)
    + 0.65 * sm(t, 14.3, 19.6);
  return clampK(v);
};

// Pipe (trap): half full at rest, climbs full and over the top (8.8-11.4),
// empties as everything is pulled away (12.0-13.9), refills to half (17.5-19.6).
S.pipeK = function (t) {
  const v = 0.5
    + 0.5 * sm(t, 8.8, 11.4)
    - 1.0 * sm(t, 12.0, 13.9)
    + 0.5 * sm(t, 17.5, 19.6);
  return clampK(v);
};

// Flap: rises as the chain pulls (3.4-4.4), stays up while the tank drains,
// closes again (14.2-16.0).
S.flapUp = function (t) {
  const v = sm(t, 3.4, 4.4) - sm(t, 14.2, 16.0);
  return clampK(v);
};

// Handle: pushed down (3.0-3.8), held (3.8-5.0), returns to rest (5.0-6.0).
S.handleTurn = function (t) {
  const v = sm(t, 3.0, 3.8) - sm(t, 5.0, 6.0);
  return clampK(v);
};

// Tap: open from 14.0 to 19.6, when the water has risen enough to close it.
S.tapOpen = function (t) {
  const v = sm(t, 14.0, 14.4) - sm(t, 19.2, 19.6);
  return clampK(v);
};

// Float: its middle rides on the tank water surface, computed exactly as level() does.
S.floatY = function (t) {
  return S.geo.surfaceY(S.tankK(t));
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill([S.col.sky, S.col.sky]);
  g.ground(S.geo.ground.y, S.col.ground);

  // Pipe (trap): drawn first so it sits behind the bowl.
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 12, color: S.col.outline });
    g.line(P, { w: S.geo.pipe.w - 12, color: S.col.pipe });
  });

  // Tank: open-top box with a floor at y1.
  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.shape([[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.tank, line: 0 });
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 12, color: S.col.outline });
  });

  // Bowl: outline open at the top, rim at rimY.
  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    g.shape(B.points, { fill: S.col.bowl, line: 0 });
    g.line(B.points, { w: 12, color: S.col.outline });
  });
}

function drawTop(g, t) {
  g.label("Tank", [440, 400], [0, -200]);
  g.label("Bowl", [200, 1000], [-150, -40]);
  g.label("Trap pipe", [520, 1250], [-240, 40]);
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// WATER: the tank water, the bowl water, the pipe water and the stream from the tap.

// Points of the bowl's left and right walls, both ordered by increasing y.
const BOWL_LEFT = [[180, 880], [220, 1040], [300, 1150], [440, 1180]];
const BOWL_RIGHT = [[700, 880], [660, 1040], [580, 1150], [440, 1180]];

// x of a wall chain at height y (chain ordered by increasing y).
function wallX(chain, y) {
  for (let i = 0; i < chain.length - 1; i++) {
    const a = chain[i], b = chain[i + 1];
    if (y >= a[1] && y <= b[1]) {
      return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]);
    }
  }
  return chain[chain.length - 1][0];
}

// The bowl's water polygon up to surface height ys (inside the bowl outline only).
function bowlWaterPoly(ys) {
  const poly = [[wallX(BOWL_LEFT, ys), ys]];
  for (const p of BOWL_LEFT) {
    if (p[1] > ys) poly.push(p);
  }
  const rightFromBottom = BOWL_RIGHT.slice().reverse().slice(1);
  for (const p of rightFromBottom) {
    if (p[1] > ys) poly.push(p);
  }
  poly.push([wallX(BOWL_RIGHT, ys), ys]);
  return poly;
}

function draw(g, t) {
  const tankK = S.tankK(t);
  const bowlK = S.bowlK(t);
  const pipeK = S.pipeK(t);
  const { x0, y0, x1, y1 } = S.geo.tank;
  const botY = y1;
  const surf = S.geo.surfaceY(tankK);

  // Tank water: fills the tank box up to the surface, stays inside the tank.
  g.at({ id: "tankwater" }, g => {
    if (tankK > 0.001) {
      g.shape([
        [x0 + 6, surf],
        [x1 - 6, surf],
        [x1 - 6, botY - 6],
        [x0 + 6, botY - 6]
      ], { fill: S.col.water, line: 0 });
    }
  });

  // Bowl water: same blue as the tank, surface rises and falls with bowlK.
  g.at({ id: "bowlwater" }, g => {
    const k = Math.max(bowlK, 0.01);
    const top = 880, bottom = 1180;
    let ys = bottom + 14 - k * (bottom - top + 28);
    ys = Math.max(top, Math.min(1170, ys));
    g.shape(bowlWaterPoly(ys), { fill: S.col.water, line: 0 });
  });

  // Pipe water: fills from the drain end, so the water front climbs the first leg
  // and goes over the top into the bowl as pipeK rises.
  g.at({ id: "pipewater" }, g => {
    const rev = [[760, 1340], [760, 1250], [520, 1250], [520, 1130]];
    const T = track(rev);
    const f = Math.max(pipeK, 0.01);
    const steps = 40;
    const pts = [];
    for (let i = 0; i <= steps; i++) {
      const p = T.place(i / steps * f);
      pts.push([p[0], p[1]]);
    }
    g.line(pts, { w: S.geo.pipe.w - 14, color: S.col.water, line: 0 });
  });

  // Tap stream: only while the tap is open (14.0 to 19.9).
  g.at({ id: "tapflow" }, g => {
    const k = S.tapOpen(t);
    if (k > 0.001 && t >= 14.0 && t < 19.9) {
      const tx = S.geo.tap.x;
      const ty = S.geo.tap.y + 14;
      const len = Math.max(surf - ty, 1);
      g.rect(tx, ty + len / 2, 14, len, { fill: S.col.water, line: 0 });
    }
  });
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const fk = S.flapUp(t);
  const hk = S.handleTurn(t);
  const tk = S.tapOpen(t);

  // Handle: pivot on the tank's outer right wall, arm end rises when pushed.
  const px = 700, py = 330;
  const ang = -25 * Math.PI / 180 * hk;
  const vx = 90, vy = -30;
  const ex = px + vx * Math.cos(ang) - vy * Math.sin(ang);
  const ey = py + vx * Math.sin(ang) + vy * Math.cos(ang);

  // Flap: closed on the tank floor (bottom edge 600), lifted by the chain.
  const flapY = 586 - 60 * fk;
  const ax = 460, ay = flapY - 14;

  // Float: middle rides on the tank water surface.
  const fy = S.floatY(t);
  const fx = 600;

  // Tap: at the tank's right wall.
  const tapX = 668, tapY = 290;

  g.at({ id: "handle" }, g => {
    g.line([[px, py], [ex, ey]], { w: 14, color: S.col.handle });
    g.circle(px, py, 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const sag = 16 * (1 - fk);
    const mx = (ex + ax) / 2;
    const my = (ey + ay) / 2 + sag;
    g.line([[ex, ey], [mx, my], [ax, ay]], {
      w: 8, color: S.col.chain, dash: [16, 10], soft: true
    });
  });

  g.at({ id: "flap" }, g => {
    g.rect(440, flapY, 120, 28, { fill: S.col.flap, round: 10 });
  });

  g.at({ id: "float" }, g => {
    g.line([[fx, fy], [tapX, tapY]], { w: 10, color: S.col.tap });
    g.circle(fx, fy, 40, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tapX, tapY, 50, 28, { fill: S.col.tap, round: 6 });
    g.line([[tapX, tapY - 14], [tapX, tapY - 14 - 24 * tk]], { w: 8, color: S.col.tap });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  // Local smooth step (0 before a, 1 after b). Defined here so this file does not depend on the state file.
  const smooth = (t, a, b) => {
    const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
    return k * k * (3 - 2 * k);
  };

  // Line 1 (0.3-2.6): the person steps in from the right and stops beside the toilet.
  // Kept inside the frame: starts at x 900 (right edge stays under 1080), ends at the sheet's x 880.
  const walkIn = smooth(t, 0.3, 2.6);
  const x = 880 + 20 * (1 - walkIn);

  // Line 2 (3.0-5.6): the arm reaches up to the handle's arm end [790, 300] and pushes it.
  const reach = Math.min(1, Math.max(0,
    smooth(t, 2.6, 3.2) - smooth(t, 5.4, 6.0)));

  // Face: calm while the toilet is full and quiet, happy when the flush is done and the tank refills.
  const mood = t < 11.8 ? "calm" : t < 17.2 ? "happy" : "proud";

  // Gesture: think while he asks (0.3-2.6), reach and push the handle (2.6-5.6),
  // rest, then cheer once the water is back (17.2 on).
  let doList = [];
  if (t < 2.6) {
    doList = [think(1, t)];
  } else if (t < 5.7) {
    doList = [point(reach, [790, 300])];
  } else if (t >= 17.2) {
    doList = [cheer(smooth(t, 17.2, 17.8), t)];
  }

  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: 1340,
      h: 960,
      turn: -1,
      shirt: "#e8604c",
      skin: "#f1c27d",
      hair: "#3a2a1f",
      style: "long",
      face: { mood: mood },
      do: doList
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
