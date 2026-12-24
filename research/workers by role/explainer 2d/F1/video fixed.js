globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared geometry and colours. Only S.geo and S.col are defined here; the state role defines the S.* functions.
// Everything sits above y 1370 and inside x 40..1040. Ground y is 1340.
S.geo = {
  ground: 1340,
  // Tank: open box, water inside it, floor at y1.
  tank: { x0: 330, y0: 260, x1: 750, y1: 600 },
  // Bowl: outline points, top rim at y 780, bottom at y 1060.
  bowl: [[380, 780], [420, 1000], [500, 1060], [620, 1060], [700, 1000], [740, 780]],
  // Pipe (trap): centre line starts inside the bowl's bottom-back and ends on the floor. Width 70.
  pipe: { points: [[600, 1040], [600, 1140], [500, 1180], [420, 1180], [420, 1340]], w: 70 },
  // Handle: pivot on the tank's outer right wall; arm end is where the chain attaches and where the hand pushes.
  handle: { pivot: { x: 760, y: 420 }, armEnd: { x: 860, y: 380 } },
  // Chain: runs from the handle's arm end to the top of the flap.
  chain: { from: { x: 860, y: 380 }, to: { x: 560, y: 588 } },
  // Flap: sits on the tank floor over the drain when closed. Centre x, y, width, height.
  flap: { x: 540, y: 600, w: 110, h: 26 },
  // Float: centre x and radius. Its y is set by the state role from the tank water surface.
  float: { x: 690, r: 34 },
  // Tap: sits on the tank's top rim. Its stream falls into the tank.
  tap: { x: 600, y: 250 },
  // Person: stands beside the toilet, right of the handle. Height 720 on the ground.
  person: { x: 960, h: 720 }
};

S.col = {
  water: "#2f8fe0",          // the only water colour, for tank, bowl, pipe and tap stream
  ground: "#7cc36a",
  sky: "#8cc6ea",
  tankFill: "#e8f1f6",
  ceramic: "#f4f7f8",
  outline: "#4a5a66",
  pipe: "#cfd8de",
  metal: "#9aa5ad",          // tap
  handle: "#7d8a94",
  chain: "#5b6670",
  flap: "#c0392b",           // rubber flap
  float: "#f2b134",
  shirt: "#e8604c",
  skin: "#f1c7a5",
  hair: "#3b2a20"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// State timeline. Times are the narrator's seconds.

S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 5.6, 6.2);

S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.2);

S.tankK = t => {
  if (t < 6.0) return 1;
  if (t < 8.4) return mix(1, 0.3, ease(t, 6.0, 8.4));
  if (t < 14.0) return mix(0.3, 0.15, ease(t, 8.4, 14.0));
  if (t < 16.8) return mix(0.15, 0.2, ease(t, 14.0, 16.8));
  return mix(0.2, 1, ease(t, 17.2, 19.6));
};

// Water fill to pass to level(). A full tank (1) stands halfway down from
// the rim to the floor: level() puts the surface at bottom + 14 - k * (bottom - top + 28),
// so k = 0.5 gives y = 614 - 184 = 430, which is the halfway point between rim 260 and floor 600.
S.tankLevel = t => S.tankK(t) * 0.5;

S.bowlK = t => {
  if (t < 6.0) return 0.75;
  if (t < 8.4) return mix(0.75, 0.95, ease(t, 6.0, 8.4));
  if (t < 11.8) return 0.95;
  if (t < 13.9) return mix(0.95, 0.1, ease(t, 11.8, 13.9));
  return 0.1;
};

// The pipe starts empty at 8.8 and climbs steadily to full at 11.4,
// so the water visibly rises up the pipe and over the top of the bend.
S.pipeK = t => {
  if (t < 8.8) return 0;
  if (t < 11.4) return mix(0, 1, ease(t, 8.8, 11.4));
  if (t < 13.9) return 1;
  if (t < 15.0) return mix(1, 0, ease(t, 13.9, 15.0));
  return 0;
};

S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.4, 19.8);

// Same formula as level(), using the same fill that level() receives (S.tankLevel),
// so the float rides exactly on the tank water's surface.
S.floatY = t => {
  const top = S.geo.tank.y0;
  const bottom = S.geo.tank.y1;
  const k = S.tankLevel(t);
  return bottom + 14 - k * (bottom - top + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.shape([[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.tankFill, line: 0 });
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: 14, color: S.col.outline });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.ceramic, line: 0 });
    g.line(S.geo.bowl, { w: 14, color: S.col.outline });
  });

  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 14, color: S.col.outline });
    g.line(P, { w: S.geo.pipe.w, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  g.label("water tank", [540, 300], [0, -150], { at: 0.5 });
  g.label("bowl", [380, 900], [-220, 0], { at: 0.5 });
  g.label("trap", [420, 1260], [-220, 0], { at: 0.5 });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;

  // Water in the pipe: it climbs from the outlet end up through the bend
  // and over the top near y 998 at full. Points run from the floor to the bowl.
  const PIPE_RISE = [[420, 1340], [420, 1180], [500, 1180], [600, 1140], [600, 1040], [600, 998]];

  const partialPath = (P, f) => {
    const k = Math.max(0, Math.min(1, f));
    if (k <= 0) return null;
    const segs = [];
    let total = 0;
    for (let i = 0; i < P.length - 1; i++) {
      const len = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]);
      segs.push(len);
      total += len;
    }
    const want = total * k;
    const out = [P[0]];
    let acc = 0;
    for (let i = 0; i < segs.length; i++) {
      if (acc + segs[i] <= want) {
        out.push(P[i + 1]);
        acc += segs[i];
      } else {
        const r = segs[i] > 0 ? (want - acc) / segs[i] : 0;
        const a = P[i], b = P[i + 1];
        out.push([a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r]);
        break;
      }
    }
    return out.length >= 2 ? out : null;
  };

  g.at({ id: "tankwater" }, g => {
    level(g, [[G.tank.x0, G.tank.y0], [G.tank.x1, G.tank.y0], [G.tank.x1, G.tank.y1], [G.tank.x0, G.tank.y1]], {
      k: S.tankK(t),
      color: S.col.water
    });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, G.bowl, {
      k: S.bowlK(t),
      color: S.col.water
    });
  });

  g.at({ id: "pipewater" }, g => {
    const pts = partialPath(PIPE_RISE, S.pipeK(t));
    if (pts) {
      g.line(pts, {
        w: G.pipe.w,
        color: S.col.water,
        soft: true
      });
    }
  });

  if (t >= 14.0 && t < 19.9) {
    g.at({ id: "tapflow" }, g => {
      const k = S.tapOpen(t);
      const yEnd = S.floatY(t);
      g.line([[G.tap.x, G.tap.y + 12], [G.tap.x, yEnd]], {
        w: 14 * Math.max(k, 0.05),
        color: S.col.water,
        soft: true
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// Mechanism: handle, chain, flap, float (with its arm) and the metal tap.
// Positions come from the shared sheet S.geo; the timing comes from the state functions.

function handleEnd(t) {
  const P = S.geo.handle.pivot;
  const A0 = S.geo.handle.armEnd;
  const th = S.handleTurn(t) * 35 * Math.PI / 180;
  const dx = A0.x - P.x;
  const dy = A0.y - P.y;
  return [
    P.x + dx * Math.cos(th) - dy * Math.sin(th),
    P.y + dx * Math.sin(th) + dy * Math.cos(th)
  ];
}

function flapCentreY(t) {
  return S.geo.flap.y - S.flapUp(t) * 70;
}

function flapTopPoint(t) {
  const c = S.geo.chain.to;
  return [c.x, flapCentreY(t) - 12];
}

function draw(g, t) {
  const P = S.geo.handle.pivot;
  const E = handleEnd(t);
  const F = flapTopPoint(t);

  // Handle: lever pivoting on the tank's outer right wall.
  g.at({ id: "handle" }, g => {
    g.line([[P.x, P.y], E], { w: 18, color: S.col.handle });
    g.circle(P.x, P.y, 16, { fill: S.col.handle });
    g.circle(E[0], E[1], 13, { fill: S.col.handle });
  });

  // Chain: from the handle's arm end down to the top of the flap.
  g.at({ id: "chain" }, g => {
    const A = E;
    const B = F;
    g.line([A, B], { w: 7, color: S.col.chain });
    const n = 9;
    for (let i = 1; i < n - 1; i++) {
      const k = i / (n - 1);
      const x = A[0] + (B[0] - A[0]) * k;
      const y = A[1] + (B[1] - A[1]) * k;
      g.oval(x, y, 18, 12, { fill: i % 2 ? S.col.chain : S.col.metal });
    }
  });

  // Flap: rubber flap over the drain, sitting on the tank floor when closed.
  g.at({ id: "flap" }, g => {
    const fy = flapCentreY(t);
    g.rect(S.geo.flap.x, fy, S.geo.flap.w, S.geo.flap.h, { fill: S.col.flap, round: 10 });
  });

  // Float with its arm to the tap valve. The float rides on the tank water surface.
  g.at({ id: "float" }, g => {
    const cx = S.geo.float.x;
    const r = S.geo.float.r;
    const cy = S.floatY(t) - 20;
    g.line([[cx, cy], [620, 245]], { w: 6, color: S.col.metal });
    g.circle(cx, cy, r, { fill: S.col.float });
  });

  // Metal tap on the tank's top rim.
  g.at({ id: "tap" }, g => {
    g.rect(600, 245, 40, 30, { fill: S.col.metal, round: 8 });
    g.rect(600, 267, 16, 16, { fill: S.col.metal, round: 4 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const reach = S.handleTurn(t);
  g.at({ id: "person" }, g => {
    man(g, {
      x: 880,
      y: 1340,
      h: S.geo.person.h,
      turn: 0,
      arm: 400,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "short",
      face: { mood: t < 14 ? "calm" : "happy" },
      do: [point(reach, [860, 380])]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
