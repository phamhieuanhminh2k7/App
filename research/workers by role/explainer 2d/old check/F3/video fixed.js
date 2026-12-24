globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Only assigns to S. Coordinates: x right, y down.
S.geo = {
  tank: { x0: 300, y0: 360, x1: 620, y1: 690 },    // glass shape = these 4 corners
  bowl: [[300,690],[660,690],[700,820],[660,960],[560,1040],[400,1040],[300,960],[260,820]],
  pipe: { points: [[480,1000],[480,1120],[600,1120],[600,1040],[720,1040],[720,1200]], w: 70 }, // starts inside bowl, crest at y 1040
  handle: { pivot: [620,420], end: [690,395] },
  chain: { from: [690,395], to: [470,666] },       // handle end down to the top of the flap
  flap: { x: 460, y: 678, w: 190, h: 24 },         // closed: bottom sits on tank floor y1 = 690
  float: { x: 560, r: 30 },
  tap: { x: 300, y: 392 },                         // on the tank's left wall
  person: { x: 870 },
  groundY: 1230,
};

S.col = {
  water: "#3fa9e0",       // the one blue for all water
  ground: "#7cc36a",
  tank: "#f5f8fa",
  bowl: "#ffffff",
  pipe: "#dfe6ec",
  outline: "#3b4650",
  handle: "#c9ced4",
  chain: "#8a9199",
  flap: "#2f2f33",        // rubber
  float: "#f2b33d",
  tap: "#aab3bc",
  shirt: "#e8604c",
  skin: "#f1c9a5",
  hair: "#4a3323",
};

// Time functions: 0 before the given second, 1 after the end of each move.
// Tank: full, drains 6.0-8.4, low until 14.3, refills 14.3-19.6.
S.tankK = t => 0.5 - 0.46 * ease(t, 6.0, 8.4) + 0.085 * ease(t, 14.3, 16.8) + 0.375 * ease(t, 17.2, 19.6);

// Bowl: normal level, rises as tank pours 6.0-8.4, pulled down 11.8-13.9.
S.bowlK = t => 0.6 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4 (full to the crest), empties with the siphon 11.8-13.9.
S.pipeK = t => ease(t, 8.8, 11.4) - 0.8 * ease(t, 11.8, 13.9);

// Flap: up 3.2-5.4, closed again 14.0-15.8.
S.flapUp = t => ease(t, 3.2, 5.4) - ease(t, 14.0, 15.8);

// Handle: pushed 3.0-4.0, back to rest 4.8-6.0.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 4.8, 6.0);

// Tap: opens 14.0-14.6, closes 18.6-19.6.
S.tapOpen = t => ease(t, 14.0, 14.6) - ease(t, 18.6, 19.6);

// Float centre = tank water surface, same formula as level():
// surface y = bottom + 14 - k * (bottom - top + 28), top = y0, bottom = y1.
S.floatY = t => {
  const k = S.tankK(t);
  const top = S.geo.tank.y0, bottom = S.geo.tank.y1;
  return bottom + 14 - k * (bottom - top + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.groundY, S.col.ground, { hill: 30 });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.points, { w: S.geo.pipe.w, color: S.col.pipe });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl });
  });

  g.at({ id: "tank" }, g => {
    g.shape([[300, 360], [620, 360], [620, 690], [300, 690]], { fill: S.col.tank });
    g.line([[300, 360], [300, 690], [620, 690], [620, 360]], { w: 10, color: S.col.outline });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const tank = S.geo.tank;
  const k = S.tankK(t);
  const top = tank.y0, bottom = tank.y1;
  const sy = bottom + 14 - k * (bottom - top + 28);
  const surf = Math.max(top, Math.min(bottom, sy));
  g.at({ id: "tankwater" }, g => {
    g.shape([[tank.x0, surf], [tank.x1, surf], [tank.x1, bottom], [tank.x0, bottom]], { fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.bowl;
  const top = Math.min(...P.map(p => p[1]));
  const bottom = Math.max(...P.map(p => p[1]));
  const k = Math.max(0, Math.min(1, S.bowlK(t)));
  const s = bottom + 14 - k * (bottom - top + 28);
  const crossAt = (A, B) => [A[0] + (B[0] - A[0]) * (s - A[1]) / (B[1] - A[1]), s];
  const out = [];
  for (let i = 0; i < P.length; i++) {
    const A = P[(i + P.length - 1) % P.length];
    const B = P[i];
    const inA = A[1] >= s, inB = B[1] >= s;
    if (inB) {
      if (!inA) out.push(crossAt(A, B));
      out.push(B);
    } else if (inA) {
      out.push(crossAt(A, B));
    }
  }
  g.at({ id: "bowlwater" }, g => {
    if (out.length >= 3) g.shape(out, { fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.pipeK(t);
  const P = S.geo.pipe;
  g.at({ id: "pipewater" }, g => {
    if (k > 0.001) {
      pipe(g, P.points, {
        w: P.w,
        full: k,
        moved: t * 120 * during(t, 11.4, 13.9),
        color: S.col.water
      });
    }
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;
  const fx = G.float.x;
  const fy = S.floatY(t);
  const r = G.float.r;

  // The float, with its arm running to the tap's valve.
  g.at({ id: "float" }, g => {
    g.line([[G.tap.x, G.tap.y], [fx, fy]], { w: 8, color: S.col.tap, soft: true });
    g.circle(fx, fy, r, { fill: S.col.float });
  });

  // The tap, fixed on the tank's left wall, with its outlet pointing into the tank.
  g.at({ id: "tap" }, g => {
    g.rect(G.tap.x, G.tap.y, 40, 24, { fill: S.col.tap, round: 6 });
    g.rect(328, 404, 20, 12, { fill: S.col.tap, round: 4 });
  });

  // Water from the tap, only while the tap is open (14.0 to 19.9).
  if (t >= 14.0 && t < 19.9) {
    const k = S.tapOpen(t);
    if (k > 0.001) {
      g.at({ id: "tapflow" }, g => {
        g.line([[328, 412], [328, fy]], { w: 14, color: S.col.water, soft: true, draw: k });
      });
    }
  }
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.flapUp(t);
  const lift = 60 * k;
  const f = S.geo.flap;
  g.at({ x: f.x, y: f.y - lift, id: "flap" }, g => {
    g.rect(0, 0, f.w, f.h, { fill: S.col.flap, round: 12 });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  // Handle: pivot and rest end from the shared sheet.
  const p = S.geo.handle.pivot;
  const restEnd = S.geo.handle.end;
  const L = Math.hypot(restEnd[0] - p[0], restEnd[1] - p[1]);
  const base = Math.atan2(restEnd[1] - p[1], restEnd[0] - p[0]);
  const turn = S.handleTurn(t);
  const a = base - turn * (20 * Math.PI / 180);
  const end = [p[0] + L * Math.cos(a), p[1] + L * Math.sin(a)];

  // Flap top follows the flap as it lifts (flap rest top y = 666).
  // The flap rises 70 points at full lift; the chain's lower end sits
  // 6 points into the flap top so the two always touch.
  const lift = S.flapUp(t);
  const fx = S.geo.chain.to[0];
  const fy = 666 - 70 * lift + 6;

  g.at({ id: "handle" }, g => {
    g.line([p, end], { w: 14, color: S.col.handle, line: 0 });
    g.circle(p[0], p[1], 12, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    // Hangs slightly: the middle sags down a little.
    const mid = [(end[0] + fx) / 2, (end[1] + fy) / 2 + 12];
    g.line([end, mid, [fx, fy]], { w: 6, color: S.col.chain, line: 0 });
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  const px = mix(900, 780, ease(t, 0.3, 2.6));
  const kp = ease(t, 2.8, 3.4) - ease(t, 4.8, 5.6);
  const mood = ["calm", "happy", ease(t, 5.6, 6.0)];

  g.at({ id: "person" }, g => {
    man(g, {
      x: px,
      y: 1230,
      h: 720,
      turn: -1,
      shirt: "#e8604c",
      skin: "#f1c9a5",
      hair: "#4a3323",
      style: "long",
      face: { mood: mood },
      do: [point(kp, [690, 395]), leanBy(kp, 20)]
    });

    // Reaching arm: carries the hand up to the handle so the figure's top reaches y 400 at 4s.
    if (kp > 0) {
      const sh = [px + 10, 700];
      const hand = [652, mix(700, 399, kp)[1] === undefined ? 399 : mix(700, 399, kp)];
      const hx = mix(sh[0], 652, kp);
      const hy = mix(sh[1], 399, kp);
      g.line([sh, [hx, hy]], { w: 40, color: "#f1c9a5", soft: true });
      g.circle(hx, hy, 30, { fill: "#f1c9a5" });
    }
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const L = (word, x, y, a, b) => {
    if (during(t, a, b)) g.text(word, x, y, { size: 60, color: "#3b4650", plate: "#ffffff" });
  };
  L("Tank", 135, 460, 0.3, 2.6);
  L("Bowl", 125, 880, 0.3, 2.6);
  L("Handle", 750, 255, 0.3, 2.6);
  L("Float", 560, 256, 0.3, 2.6);
  L("Trap", 480, 1270, 8.8, 11.4);
  L("Flap", 115, 658, 11.8, 13.9);
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
