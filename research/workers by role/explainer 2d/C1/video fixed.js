globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Coordinates are picture pixels, y DOWN. Toilet on the left, person on the right.
S.geo = {
  groundY: 1300,
  // Tank: open-topped box, floor at y1. The floor has a hole x 390..460 (the flap closes it).
  tank: { x0: 120, y0: 520, x1: 540, y1: 850 },
  tankPts: [[120, 520], [540, 520], [540, 850], [120, 850]], // use for level(); surface y = 864 - k*358
  hole: { x0: 390, x1: 460, y: 850 },
  // Short channel from the hole to the bowl: room draws its walls. Water falling in it belongs to bowlwater, only while the flap is up.
  channel: { x0: 390, x1: 460, y0: 850, y1: 950 },
  // Bowl: top edge open. Its left wall is open from y 1110 to 1180, where the pipe starts.
  bowl: [[360, 950], [720, 950], [695, 1070], [610, 1170], [500, 1200], [380, 1190], [360, 1180], [360, 950]], // surface y = 1214 - k*278
  // Pipe centre line, from the bowl end (first) over the bend (crest at [225,1040]) down into the ground (last).
  pipe: [[390, 1145], [320, 1145], [275, 1080], [225, 1040], [175, 1080], [170, 1180], [170, 1300]],
  pipeW: 70,
  // Levels for level()/along the pipe
  tankFullK: 0.75,  // surface y 595
  tankLowK: 0.12,   // surface y 821
  bowlRestK: 0.5,   // surface y 1075, the lower inner edge of the bend
  bowlHighK: 0.75,  // surface y 1005
  bowlLowK: 0.12,
  pipeRest: 0.3,    // pipeK = fraction of the pipe's length filled, counted from the bowl end; 0.3 = still water before the bend

  // Handle: lever through the tank's right wall. Grip outside (right), arm end inside (left).
  pivot: [520, 590],
  grip: [600, 590],     // at rest
  armEnd: [420, 590],   // at rest
  handleDeg: 22,        // at turn 1: rotate both ends about pivot, clockwise on screen (grip down, arm end up)
  handleAt: (p, turn) => {
    const a = turn * 22 * Math.PI / 180, dx = p[0] - 520, dy = p[1] - 590;
    return [520 + dx * Math.cos(a) - dy * Math.sin(a), 590 + dx * Math.sin(a) + dy * Math.cos(a)];
  },
  // Flap: hinged at its left end, lies on the tank floor over the hole when closed.
  flapHinge: [385, 842],
  flapLen: 80,
  flapThick: 16,
  flapTip: up => {      // up 0..1; the chain's lower end is exactly here
    const a = up * 75 * Math.PI / 180;
    return [385 + 80 * Math.cos(a), 842 - 80 * Math.sin(a)];
  },
  // Chain: from S.geo.handleAt(S.geo.armEnd, S.handleTurn(t)) to S.geo.flapTip(S.flapUp(t)).

  // Float: ball centre = [floatX, S.floatY(t)], half under water. Its arm runs from tapPivot to the ball.
  floatX: 270,
  floatR: 40,
  // Tap: metal pipe from the left wall (tap) to the outlet (tapOut). Water falls straight down from tapOut to the tank surface.
  tap: [120, 545],
  tapOut: [180, 560],
  tapPivot: [155, 540],

  // Person: feet on the ground, faces left; the pushing hand ends on handleAt(grip, turn).
  person: { x: 840, y: 1300, h: 760 },
};
S.col = {
  sky: ["#f4ead8", "#fbf6ec"],
  ground: "#b98d62",
  ink: "#2e3440",
  porcelain: "#ffffff",   // tank, bowl, pipe walls
  inside: "#e6edf2",      // empty inside of tank, bowl, pipe
  water: "#4aa8ea",       // ALL water
  handle: "#c9ced6",
  chain: "#6b7280",
  flap: "#d9534a",
  float: "#f2a33a",
  tap: "#8d99a8",
  shirt: "#5aa66a",
  label: "#2e3440",
};
// Draw order: room, water, mechanism, actor. Room fills must be drawn first so water shows on top; labels go in drawTop.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// Tank: full at rest, drains 6.0-8.4 to low, refills 17.2-19.6.
// Owner's fix: a full tank's water top sits halfway down from the rim (y 520) to the floor (y 850),
// which is y 685. level() gives y = 864 - k * 358, so k = 0.5.
S.geo.tankFullK = 0.5;   // surface y 685

S.tankK = t => S.geo.tankFullK
  - (S.geo.tankFullK - S.geo.tankLowK) * ease(t, 6.0, 8.4)
  + (S.geo.tankFullK - S.geo.tankLowK) * ease(t, 17.2, 19.6);

// Bowl: rises 6.0-8.4 as tank water pours in, falls 11.8-13.9 as it is pulled away.
S.bowlK = t => S.geo.bowlRestK
  + (S.geo.bowlHighK - S.geo.bowlRestK) * ease(t, 6.0, 8.4)
  - (S.geo.bowlHighK - S.geo.bowlLowK) * ease(t, 11.8, 13.9);

// Pipe: from still water (pipeRest, below the crest at 0.43) it climbs steadily
// 8.8-11.4 to full. The water passes the crest about 9.3 s and spills over the top.
// Empties 11.8-13.9, still water (pipeRest) again by 19.6.
S.pipeK = t => {
  const up = clamp(lin(t, 8.8, 11.4), 0, 1);
  return S.geo.pipeRest
    + (1 - S.geo.pipeRest) * up
    - ease(t, 11.8, 13.9)
    + S.geo.pipeRest * ease(t, 16.8, 19.6);
};

// Flap: lifts 3.2-4.6, stays up, closes 14.3-16.0.
S.flapUp = t => ease(t, 3.2, 4.6) - ease(t, 14.3, 16.0);

// Handle: pushed 3.0-4.0, held while the flap is up, released 14.3-15.0.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 14.3, 15.0);

// Tap: open 14.0-14.5 until 19.0-19.6.
S.tapOpen = t => ease(t, 14.0, 14.5) - ease(t, 19.0, 19.6);

// Float: centre sits on the tank water surface, y = 864 - k * 358 (same as level() for tankPts).
S.floatY = t => (850 + 14) - S.tankK(t) * (850 - 520 + 28);

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(S.col.sky);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "tank" }, g => {
    g.rect(330, 685, 420, 330, { fill: S.col.inside, line: 0 });
    g.rect(128, 685, 16, 330, { fill: S.col.porcelain });
    g.rect(532, 685, 16, 330, { fill: S.col.porcelain });
    g.rect(255, 850, 270, 16, { fill: S.col.porcelain });
    g.rect(500, 850, 80, 16, { fill: S.col.porcelain });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([[360, 950], [360, 1110]], { w: 10, color: S.col.ink });
    g.line([[360, 1180], [380, 1190], [500, 1200], [610, 1170], [695, 1070], [720, 950]], { w: 10, color: S.col.ink });
  });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe, { w: 84, color: S.col.ink });
    g.line(S.geo.pipe, { w: 70, color: S.col.porcelain });
    g.line(S.geo.pipe, { w: 54, color: S.col.inside });
  });
}

function drawTop(g, t) {
  g.label("tank", [330, 520], [-120, -40], { at: at("tank") });
  g.label("handle", [600, 590], [70, -90], { at: at("handle") });
  g.label("tap", [120, 545], [-70, -50], { at: at("tap") });
  g.label("bowl", [360, 950], [-150, -30], { at: at("bowl") });
  g.label("pipe", [175, 1180], [-100, 0], { at: at("pipe") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// Helper: the first `frac` (0..1) of a polyline's length, as a new polyline.
function pipeSub(pts, frac) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
    segs.push(L);
    total += L;
  }
  let want = clamp(frac, 0, 1) * total;
  const out = [pts[0]];
  for (let i = 0; i < segs.length; i++) {
    const a = pts[i], b = pts[i + 1], L = segs[i];
    if (want >= L) {
      out.push(b);
      want -= L;
    } else {
      const f = L > 0 ? want / L : 0;
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  const W = S.col.water;

  // Tank water: stays inside the tank, rises and falls with the state.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the stream entering the bowl while the flap is up.
  // The stream starts at the bowl's top edge (y 950), so no water stands above the bowl.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: W });
    const pour = ease(t, 6.0, 8.4) * (1 - ease(t, 11.8, 13.9)) * S.flapUp(t);
    if (pour > 0.01) {
      const h = 100 * pour;
      g.rect(425, 950 + h / 2, 70, h, { fill: W, line: 0 });
    }
  });

  // Pipe water: starts at the bowl end, climbs over the bend between 8.8 and 11.4,
  // spills down the far leg, drains by 13.9, and returns to still water.
  g.at({ id: "pipewater" }, g => {
    const frac = S.pipeK(t);
    if (frac > 0.005) {
      const pts = pipeSub(S.geo.pipe, frac);
      g.line(pts, { w: S.geo.pipeW, color: W, line: 0 });
    }
  });

  // Stream from the tap's outlet into the tank, only while the tap is open (14.1 to before 19.9).
  if (t >= 14.1 && t < 19.85 && S.tapOpen(t) > 0.01) {
    g.at({ id: "tapflow", a: S.tapOpen(t) }, g => {
      const surf = 864 - S.tankK(t) * 358;
      stream(g, [[117, 550], [150, 562], [180, 566], [180, surf]], { n: 9, moved: t * 300, color: W });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const turn = S.handleTurn(t);
  const arm = S.geo.handleAt(S.geo.armEnd, turn);
  const grip = S.geo.handleAt(S.geo.grip, turn);
  const up = S.flapUp(t);
  const tip = S.geo.flapTip(up);
  const hinge = S.geo.flapHinge;
  const fy = S.floatY(t);
  const fx = S.geo.floatX;
  const k = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([arm, grip], { w: 22, color: S.col.handle });
    g.circle(S.geo.pivot[0], S.geo.pivot[1], 16, { fill: S.col.ink });
  });

  g.at({ id: "chain" }, g => {
    g.line([arm, tip], { w: 6, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: S.geo.flapThick, color: S.col.flap });
  });

  g.at({ id: "float" }, g => {
    g.line([S.geo.tapPivot, [fx, fy]], { w: 8, color: S.col.tap });
    g.circle(fx, fy, S.geo.floatR, { fill: S.col.float });
  });

  // The tap is a fitting outside the tank's left wall (wall at x 120).
  // Its spout ends just short of the wall so it does not lie over the tank.
  g.at({ id: "tap" }, g => {
    const end = [108, 545];
    g.line([[76, 545], end], { w: 22, color: "#ffffff" });
    g.line([[76, 545], end], { w: 18, color: S.col.tap });
    const tab = [88 - 4 * k, 545 - 24 * (1 - k)];
    g.line([end, tab], { w: 8, color: S.col.tap });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.person;
  const turn = S.handleTurn(t);
  const grip = S.geo.handleAt(S.geo.grip, turn);
  const lean = ease(t, 0.3, 1.2) - ease(t, 2.6, 3.0) * 0.5;
  const calm = ease(t, 5.6, 6.4);

  g.at({ id: "person" }, g => {
    man(g, {
      x: P.x,
      y: P.y,
      h: P.h,
      turn: -1,
      shirt: S.col.shirt,
      hair: "#6b4a3a",
      skin: "#f1c7a5",
      style: "long",
      face: { mood: ["calm", "happy", calm] },
      do: [
        leanBy(lean, 6),
        point(turn, grip)
      ]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
