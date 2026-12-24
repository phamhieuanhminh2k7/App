globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
S.geo = {
  groundY: 1300, // floor line; subtitles start at 1385
  // Open box, open at the top. x0/x1 are the wall centre lines, y1 the floor. Water shape = these four corners.
  tank: { x0: 180, y0: 520, x1: 640, y1: 860 },
  tankPts: [[180, 520], [640, 520], [640, 860], [180, 860]],
  tankFull: 0.50, tankLow: 0.15, // level() k values of a full and a flushed tank
  // Outlet duct from the tank floor (under the flap) down into the bowl; the floor has a gap here.
  // room draws its walls as part of "bowl". Water falling in it belongs to "bowlwater" (only while the flap is up).
  neck: { x0: 470, x1: 570, y0: 860, y1: 932 },
  // Bowl: open at the top (first to last point is the open rim). Its left lower side opens into the pipe.
  bowl: [[340, 930], [720, 930], [705, 1030], [650, 1105], [560, 1140], [420, 1140], [345, 1125]],
  bowlFull: 0.70, bowlLow: 0.15, // level() k values; 0.70 is level with the bend's crest
  // Trap, centre line FROM the bowl TO the drain; it lies behind (left of) the bowl.
  pipe: { pts: [[370, 1100], [300, 1100], [255, 1065], [235, 990], [200, 955], [160, 975], [145, 1040], [145, 1300]], w: 60 },
  // pipeK = fraction of the centre line's LENGTH filled, counted from the bowl end.
  pipeRest: 0.32, pipeCrest: 0.45, // standing water at rest; above pipeCrest it spills over the bend
  // Handle turns about pivot (on the tank's right wall). grip is outside (the person's hand), arm end inside (the chain).
  handle: { pivot: [640, 590], gripLen: 90, armLen: 100, maxDeg: 22 },
  // Flap hinged on the tank floor; closed it lies flat over the neck. The chain ties to its tip.
  flap: { hinge: [450, 854], len: 100, maxDeg: 70, thick: 14 },
  float: { x: 340, r: 42 }, // middle y = S.floatY(t)
  // Tap: fixed on the left wall; water leaves at mouth and falls straight down to the tank surface.
  tap: { wall: [180, 540], mouth: [235, 562], armFrom: [210, 540] }, // float arm: armFrom to the float's middle
  person: { x: 890, y: 1300, h: 880 } // feet on the ground, faces left; hand goes to S.gripAt(S.handleTurn(t))
};

// Shared geometry, so that touching parts meet exactly.
S.gripAt = turn => {            // outer end of the handle, goes DOWN when pushed
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] + h.gripLen * Math.cos(a), h.pivot[1] + h.gripLen * Math.sin(a)];
};
S.armEndAt = turn => {          // inner end, goes UP; top end of the chain
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] - h.armLen * Math.cos(a), h.pivot[1] - h.armLen * Math.sin(a)];
};
S.flapTipAt = up => {           // bottom end of the chain
  const f = S.geo.flap, a = up * f.maxDeg * Math.PI / 180;
  return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)];
};
// Water surface y of a shape filled to k, the same rule as level().
S.surfaceY = (pts, k) => {
  const ys = pts.map(p => p[1]), top = Math.min(...ys), bot = Math.max(...ys);
  return bot + 14 - k * (bot - top + 28);
};

S.col = {
  water: "#4aa8ea",                       // ALL water, no other blue anywhere
  wallBg: "#f6ead7", ground: "#b98a5e",
  line: "#3b3a45",
  porcelain: "#ffffff",                   // thick walls of tank, bowl, pipe
  inside: "#eef0f2",                      // empty inside of tank, bowl, pipe (room paints it; water goes on top)
  handle: "#c9ced6", chain: "#6b6f7a", flap: "#e8604c", float: "#f2a93b",
  tap: "#9aa3ad", arm: "#8a8f99",
  shirt: "#5bb56b", hair: "#4a2f23", skin: "#f1c19b",
  label: "#3b3a45", plate: "#ffffff"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.tankK = t => S.geo.tankFull - (S.geo.tankFull - S.geo.tankLow) * (ease(t, 14.3, 16.8) - lin(t, 17.2, 19.6));

S.bowlK = t => S.geo.bowlFull
  + (0.82 - S.geo.bowlFull) * ease(t, 6.0, 8.4)
  - (0.82 - S.geo.bowlLow) * ease(t, 11.8, 13.9);

S.pipeK = t => S.geo.pipeRest
  + (0.62 - S.geo.pipeRest) * (ease(t, 8.8, 11.4) - ease(t, 13.9, 15.5));

S.flapUp = t => ease(t, 3.8, 5.2) * (1 - ease(t, 13.9, 14.4));

S.handleTurn = t => ease(t, 3.0, 4.0) * (1 - ease(t, 13.8, 14.3));

S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

S.floatY = t => S.surfaceY(S.geo.tankPts, S.tankK(t));

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill([S.col.wallBg, S.col.wallBg]);
  g.ground(S.geo.groundY, S.col.ground, { hill: 0 });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w + 14, color: S.col.line });
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w, color: S.col.inside });
  });

  g.at({ id: "tank" }, g => {
    const r = S.geo.tank;
    g.rect((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, r.x1 - r.x0, r.y1 - r.y0, { fill: S.col.inside, line: 0 });
    g.line([[r.x0, r.y0], [r.x0, r.y1], [470, r.y1]], { w: 22, color: S.col.line });
    g.line([[570, r.y1], [r.x1, r.y1], [r.x1, r.y0]], { w: 22, color: S.col.line });
  });

  g.at({ id: "bowl" }, g => {
    const b = S.geo.bowl;
    g.shape(b, { fill: S.col.inside, line: 0 });
    g.rect(520, 896, 100, 72, { fill: S.col.inside, line: 0 });
    g.line(b, { w: 22, color: S.col.line });
    g.line([[470, 860], [470, 932]], { w: 22, color: S.col.line });
    g.line([[570, 860], [570, 932]], { w: 22, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("water tank", [410, 520], [0, -50], { at: at("tank") });
  g.label("handle", [730, 590], [110, -60], { at: at("handle") });
  g.label("flap", [450, 854], [-150, -10], { at: at("flap") });
  g.label("bowl", [420, 1140], [0, 70], { at: at("bowl") });
  g.label("pipe", [200, 955], [-80, -70], { at: at("pipe") });
  g.label("float", [340, 600], [-190, 30], { at: at("float") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// Pipe water: a thick stroke along the trap's centre line, filled from the bowl end up to k.
// It stays low in the trap until 8.8 s, rises over the top bend by 11.4 s, flows while the bowl
// empties, and settles back to the low level by 14.3 s.
function pipeRun(pts, k) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push({ a, b, d, s: total });
    total += d;
  }
  const want = total * Math.max(0, Math.min(1, k));
  const out = [pts[0]];
  for (const s of segs) {
    if (want >= s.s + s.d) {
      out.push(s.b);
    } else if (want > s.s) {
      const f = (want - s.s) / s.d;
      out.push([s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1] + (s.b[1] - s.a[1]) * f]);
      break;
    } else {
      break;
    }
  }
  return out;
}

function draw(g, t) {
  const W = S.col.water;
  const geo = S.geo;

  g.at({ id: "tankwater" }, g => {
    level(g, geo.tankPts, { k: S.tankK(t), color: W });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, geo.bowl, { k: S.bowlK(t), color: W });

    // Water falling down the neck from the tank into the bowl (flap up only).
    const flow = ease(t, 6.0, 6.3) * (1 - ease(t, 8.2, 8.6)) * S.flapUp(t);
    if (flow > 0.01) {
      for (let i = 0; i < 4; i++) {
        const y = 866 + ((t * 400 + i * 22) % 66);
        g.circle(520, y, 9, { fill: W, line: 0 });
      }
    }
  });

  // Pipe water: low in the trap at rest (top near y 1100), over the top bend by 11.4 s,
  // flowing through 13.9 s, back to low by 14.3 s.
  const lowK = 0.10, hiK = 0.46;
  const pk = lowK + (hiK - lowK) * (ease(t, 8.8, 11.4) - ease(t, 13.9, 14.3));
  const run = pipeRun(geo.pipe.pts, pk);
  g.at({ id: "pipewater" }, g => {
    if (run.length > 1) {
      g.line(run, { w: geo.pipe.w, color: W, soft: false });
    }
  });

  // Stream from the tap mouth down to the tank water surface (only while the tap is open).
  const open = S.tapOpen(t);
  if (open > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const m = geo.tap.mouth;
      const surf = S.surfaceY(geo.tankPts, S.tankK(t));
      const len = surf - m[1];
      g.line([[m[0], m[1]], [m[0], surf]], { w: 14, color: W, soft: true, draw: open });
      for (let i = 0; i < 5; i++) {
        const y = m[1] + ((t * 300 + i * 50) % len);
        g.circle(m[0], y, 9, { fill: W, line: 0 });
      }
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const turn = S.handleTurn(t);
  const up = S.flapUp(t);
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const pivot = S.geo.handle.pivot;
  const armEnd = S.armEndAt(turn);
  const grip = S.gripAt(turn);
  const tip = S.flapTipAt(up);
  const hinge = S.geo.flap.hinge;

  g.at({ id: "tap" }, g => {
    g.line([[140, 530], S.geo.tap.wall, S.geo.tap.mouth], { w: 22, color: S.col.tap });
    g.circle(S.geo.tap.wall[0], S.geo.tap.wall[1], 12, { fill: S.col.tap });
  });

  g.at({ id: "handle" }, g => {
    g.line([armEnd, pivot, grip], { w: 14, color: S.col.handle });
    g.circle(pivot[0], pivot[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([armEnd, tip], { w: 6, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(hinge[0], hinge[1], 10, { fill: S.col.flap });
  });

  g.at({ id: "float" }, g => {
    g.line([S.geo.tap.armFrom, [fx, fy]], { w: 8, color: S.col.arm });
    g.circle(fx, fy, fr, { fill: S.col.float });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.person;
  const X = 820; // moved left so the figure stays inside the right edge (x 1080)

  // Push: the arm goes out toward the handle during line 2 (3.0-5.6), then comes back.
  const pushK = ease(t, 3.0, 3.6) * (1 - ease(t, 4.8, 5.6));

  // Before the push, think while the question is asked; after the push, celebrate the finished flush.
  const pose = t < 3.0
    ? think(t, 0.3)
    : (t < 5.8
      ? push(pushK, t)
      : cheer(ease(t, 17.2, 18.0), t));

  // Face: calm, worried at the rush of water (around 6.0), then happy once the tank refills.
  const mood = ["calm", "worried", bump(t, 6.0, 2.4)];
  const happy = ease(t, 17.0, 18.0);

  man(g, {
    id: "person",
    x: X,
    y: P.y,
    h: P.h,
    turn: -1,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "short",
    face: { mood: happy > 0.5 ? "happy" : mood },
    blink: true,
    do: [pose]
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
