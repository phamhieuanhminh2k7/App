globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet. Points, 1080 x 1920, y DOWN. Time = seconds of the video.
S.geo = {
  groundY: 1100,
  // tank: cut-open box; all tank water stays inside it
  tank: { x0: 300, y0: 330, x1: 700, y1: 640 },
  // bowl: closed outline standing on groundY
  bowl: [[350, 740], [650, 740], [660, 850], [625, 1000], [575, 1100], [425, 1100], [375, 1000], [340, 850]],
  // pipe (the trap): centre line starts inside the bowl, arches over its top near y 880
  pipe: { points: [[590, 1000], [690, 1010], [740, 960], [770, 880], [810, 880], [850, 960], [880, 1060]], w: 60 },
  // handle: lever pivoting on the tank wall. Inner end (inside the tank) is the chain top.
  // Pushed, the outer end goes down and the inner end goes up.
  handle: { pivot: [700, 420], inner: [560, 440], end: [790, 400], endPushed: [790, 460] },
  // chain: from the handle inner end down to the flap
  chain: { top: [560, 440], bottom: [500, 626] },
  // flap: rubber disc on the tank floor over the drain; closed, it sits on the floor at y1
  flap: { x: 500, y: 632, w: 120, h: 14 },
  // float: ball rides ON the tank water surface (its centre is at the surface); arm goes to the tap
  float: { x: 430, r: 30 },
  // tap: on the tank rim at the left wall; spout points into the tank
  tap: { x: 340, y: 326 },
  // person: stands on the ground, reaches the handle end
  person: { x: 900, base: 1100, h: 720 }
};

// One colour per kind; all water is the same blue.
S.col = {
  sky: "#8cc6ea", ground: "#7cc36a",
  tank: "#e9eef3", bowl: "#fbfcfd", pipe: "#b9c4cd",
  handle: "#6d7b87", chain: "#5b6670", flap: "#2f3b45",
  float: "#f2b33d", tap: "#b8c2cc",
  water: "#3c9ee6",
  ink: "#1d2a35"
};

// How full each part is (0 = empty, 1 = full), following the narrator's seconds.
S.tankK = t => 0.5 - 0.364 * ease(t, 6.0, 8.4) + 0.011 * ease(t, 14.3, 16.8) + 0.353 * ease(t, 17.2, 19.6);
S.bowlK = t => 0.6 + 0.25 * ease(t, 6.0, 8.4) - 0.83 * ease(t, 11.8, 13.9);
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 13.2, 14.0);

// Flap: 0 closed, 1 fully up. Handle: 0 rest, 1 pushed.
S.flapUp = t => ease(t, 3.4, 4.6) - ease(t, 13.0, 14.2);
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.6, 5.4);

// Tap: 0 closed, 1 open. Water stream only while tapOpen > 0.
S.tapOpen = t => ease(t, 14.3, 14.8) - ease(t, 19.0, 19.6);

// Float: y of the tank water surface, computed exactly as level() does
// (bottom + 14 - k * (bottom - top + 28)), with top = y0 and bottom = y1 of the tank.
S.floatY = t => {
  const T = S.geo.tank;
  const k = S.tankK(t);
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;
  const C = S.col;

  // ground and sky first
  g.fill(C.sky);
  g.ground(G.groundY, C.ground);

  // pipe (the trap): drawn first so it lies behind the bowl
  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.points, { w: G.pipe.w, color: C.pipe, soft: true });
  });

  // bowl: closed outline standing on the ground
  g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: C.bowl, soft: true });
  });

  // tank: cut-open box, shell only (left wall, right wall, floor)
  const T = G.tank;
  const th = 16;
  g.at({ id: "tank" }, g => {
    // left wall
    g.rect(T.x0 - th / 2, (T.y0 + T.y1 + th) / 2, th, T.y1 - T.y0 + th, { fill: C.tank, round: 0 });
    // right wall
    g.rect(T.x1 + th / 2, (T.y0 + T.y1 + th) / 2, th, T.y1 - T.y0 + th, { fill: C.tank, round: 0 });
    // floor
    g.rect((T.x0 + T.x1) / 2, T.y1 + th / 2, T.x1 - T.x0 + 2 * th, th, { fill: C.tank, round: 0 });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const pts = [[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]];
  g.at({ id: "tankwater" }, g => {
    level(g, pts, { k: S.tankK(t), color: S.col.water });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const pts = S.geo.bowl;
  const k = S.bowlK(t);
  g.at({ id: "bowlwater" }, g => {
    level(g, pts, { k: k, color: S.col.water });
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.pipeK(t);
  g.at({ id: "pipewater" }, g => {
    if (k <= 0.001) return;
    g.inside(c => c.rect(560, 840, 350, 250), g => {
      pipe(g, S.geo.pipe.points, {
        w: S.geo.pipe.w,
        full: k,
        moved: t * 200,
        color: S.col.water,
        line: 0
      });
    });
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const F = S.geo.float;
  const TP = S.geo.tap;
  const fy = S.floatY(t);

  // float: ball on the tank water surface, arm running up to the tap
  g.at({ id: "float", x: F.x, y: fy }, g => {
    g.line([[0, 0], [TP.x - F.x, TP.y - fy]], { w: 8, color: S.col.chain });
    g.circle(0, 0, F.r, { fill: S.col.float, line: 0 });
  });

  // tap: body on the tank's left wall, spout pointing into the tank
  g.at({ id: "tap" }, g => {
    g.rect(320, TP.y, 40, 24, { fill: S.col.tap, round: 6 });
    g.line([[TP.x, TP.y], [385, TP.y]], { w: 14, color: S.col.tap });
  });

  // water stream from the tap, only while the tap is open
  if (t >= 14.0 && t < 19.9 && S.tapOpen(t) > 0.001) {
    g.at({ id: "tapflow" }, g => {
      g.line([[385, TP.y + 8], [385, fy]], { w: 10, color: S.col.water });
    });
  }
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.flapUp(t);
  g.at({ x: 500, y: 632 - 70 * k, id: "flap" }, g => {
    g.rect(0, 0, 120, 14, { fill: S.col.flap, round: 7 });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const H = S.geo.handle;
  const C = S.geo.chain;

  // Handle turns about its pivot: 0 at rest, 36.5 degrees when pushed.
  const k = S.handleTurn(t);
  const a = (36.5 * Math.PI / 180) * k;
  const ca = Math.cos(a), sa = Math.sin(a);
  const P = H.pivot;
  const rot = p => {
    const x = p[0] - P[0], y = p[1] - P[1];
    return [P[0] + x * ca - y * sa, P[1] + x * sa + y * ca];
  };
  const inner = rot(H.inner);   // chain top, moves with the handle
  const end = rot(H.end);

  // Chain bottom hangs on the flap; the flap lifts with flapUp (assumed 70 px of travel).
  const lift = S.flapUp(t);
  const top = inner;
  const bottom = [C.bottom[0], C.bottom[1] - 70 * lift];

  g.at({ id: "handle" }, g => {
    g.line([inner, P, end], { w: 26, color: S.col.handle });
    g.circle(P[0], P[1], 14, { fill: S.col.handle });
    g.circle(end[0], end[1], 18, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([top, bottom], { w: 8, color: S.col.chain });
    const n = 9;
    for (let i = 0; i < n; i++) {
      const f = i / (n - 1);
      const x = top[0] + (bottom[0] - top[0]) * f;
      const y = top[1] + (bottom[1] - top[1]) * f;
      g.circle(x, y, 8, { fill: S.col.chain });
    }
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  // Line 1 (0.3-2.6): the person walks in and stops at the toilet, looking left at the handle.
  const go = path(t, 720, [0, 880], [2.6, 820, -1]);

  // Line 2 (3.0-5.6): the hand pushes the handle down, then lets it go.
  const k = ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      go,
      y: 1100,
      h: 720,
      shirt: "#e8604c",
      hair: "#3b2a20",
      skin: "#f1c27d",
      style: "long",
      face: { mood: t > 4.6 ? "happy" : "calm" },
      do: [push(k, t)]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {
  // labels only; nothing drawn here
}

function drawTop(g, t) {
  if (during(t, 3.0, 5.6))
    g.label("Flush valve", t => [500, 632 - 60 * S.flapUp(t)], [-260, 60], { at: 3.0 });

  if (during(t, 6.0, 8.4))
    g.label("Gravity drop", [640, 700], [150, -10], { at: 6.0 });

  if (during(t, 8.8, 11.4))
    g.label("Siphon starts", [790, 870], [-40, -90], { at: 8.8 });

  if (during(t, 11.8, 13.9))
    g.label("Down the drain", [425, 1100], [-180, 60], { at: 11.8 });

  if (during(t, 14.3, 16.8))
    g.label("Fill valve", [340, 326], [-120, -90], { at: 14.3 });

  if (during(t, 17.2, 19.6))
    g.label("Shut-off", t => [430, S.floatY(t)], [-220, -40], { at: 17.2 });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
