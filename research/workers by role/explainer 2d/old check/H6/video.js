globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet. Times are the narrator's seconds. Every S.* function takes t and returns 0..1 (floatY returns a y).
S.geo = {
  ground: 1330,
  tank: { x0: 480, y0: 330, x1: 800, y1: 620 },   // open box; its floor is y1
  bowl: [[400, 900], [420, 1080], [480, 1170], [640, 1200], [760, 1170], [810, 1080], [830, 900]],
  pipe: { w: 70, points: [[690, 1180], [690, 1250], [880, 1250], [880, 1040], [960, 1040]] }, // starts inside the bowl; arch top at (880, 1040)
  handle: { pivot: [470, 540], end: [390, 610] }, // on the tank's left wall; arm end reachable by the person
  chain: [[390, 610], [610, 600]],                // from handle arm end to flap
  flap: { x: 640, y: 609, w: 130, h: 22 },        // closed: sits on the tank floor over the drain
  float: { x: 700, r: 40 },
  tap: { x: 770, y: 330 },                        // on the tank's top edge, at the wall
  person: { x: 260 },
};

S.col = {
  water: "#2a9fd8",                               // the one blue for all water
  tank: "#eef4f8", bowl: "#f7fbfd", pipe: "#b9c3cc",
  handle: "#8a94a0", chain: "#6d7782", flap: "#2b2b2b",
  float: "#f2c94c", tap: "#9aa5b1",
  ground: "#7cc36a", label: "#222222",
  shirt: "#e8604c", skin: "#f1c7a5", hair: "#3b2a20",
};

// Line 1 (0.3-2.6): full and quiet. Line 2 (3.0-5.6): push, handle turns, flap lifts.
// Line 3 (6.0-8.4): tank drains down, bowl rises. Line 4 (8.8-11.4): pipe fills over its top.
// Line 5 (11.8-13.9): bowl empties through the pipe. Line 6 (14.3-16.8): tap opens, flap closes.
// Line 7 (17.2-19.6): tank rises, float rides up, tap closes.
S.tankK = t => 1 - 0.7 * ease(t, 6.0, 8.4) + 0.65 * ease(t, 16.8, 19.6);
S.bowlK = t => 0.7 + 0.3 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9);
S.pipeK = t => 0.3 + 0.7 * ease(t, 8.8, 11.4) - 0.7 * ease(t, 11.8, 13.9);
S.handleTurn = t => ease(t, 3.0, 4.2) - ease(t, 12.5, 13.5);
S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.0);
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 19.6);

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const G = S.geo.tank;
  return G.y1 + 14 - S.tankK(t) * (G.y1 - G.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// Shared state. Each function takes the video second t and returns 0..1 (floatY returns a y).

S.tankK = t => 1 - 0.9 * ease(t, 6.0, 8.4) + 0.9 * ease(t, 16.8, 19.6);

S.bowlK = t => 0.6 + 0.4 * ease(t, 6.0, 8.4) - 1.0 * ease(t, 11.8, 13.9);

S.pipeK = t => 0.3 + 0.7 * ease(t, 8.8, 11.4) - 1.0 * ease(t, 11.8, 13.9);

S.flapUp = t => ease(t, 3.8, 4.8) - ease(t, 14.3, 15.0);

S.handleTurn = t => ease(t, 3.0, 4.2) - ease(t, 12.5, 13.5);

S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 19.6);

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const G = S.geo.tank;
  return G.y1 + 14 - S.tankK(t) * (G.y1 - G.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  // Ground first: sky, then grass to the ground line.
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Tank: open box outline with a floor, empty.
  g.at({ id: "tank" }, g => {
    const pts = [[480, 330], [480, 620], [800, 620], [800, 330]];
    g.line(pts, { w: 22, color: dark(S.col.tank) });
    g.line(pts, { w: 14, color: S.col.tank });
  });

  // Bowl: outline only, empty.
  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 20, color: dark(S.col.bowl) });
    g.line(S.geo.bowl, { w: 12, color: S.col.bowl });
  });

  // Pipe (trap): two walls of the bent tube, empty.
  g.at({ id: "pipe" }, g => {
    const wall1 = [[655, 1180], [655, 1285], [915, 1285], [915, 1075], [960, 1075]];
    const wall2 = [[725, 1180], [725, 1215], [845, 1215], [845, 1005], [960, 1005]];
    g.line(wall1, { w: 16, color: dark(S.col.pipe) });
    g.line(wall2, { w: 16, color: dark(S.col.pipe) });
    g.line(wall1, { w: 10, color: S.col.pipe });
    g.line(wall2, { w: 10, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  // Labels: 1 to 3 words each, never the words the subtitle shows at the same time.
  g.label("tank", [800, 470], [120, -160], { at: at("why") });
  g.label("bowl", [830, 950], [130, -120], { at: at("why") });
  g.label("trap", [930, 1005], [0, -80], { at: at("why") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
const WATER = S.col.water;

// Water inside the pipe: a stroke along the pipe's own centre line, as long as the
// fraction k of its length, with the pipe's width, so it never leaves the pipe.
function pipeSub(points, k) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < points.length - 1; i++) {
    const dx = points[i + 1][0] - points[i][0];
    const dy = points[i + 1][1] - points[i][1];
    const len = Math.hypot(dx, dy);
    segs.push(len);
    total += len;
  }
  let target = total * k;
  const out = [points[0]];
  for (let i = 0; i < segs.length; i++) {
    const [x0, y0] = points[i];
    const [x1, y1] = points[i + 1];
    if (target >= segs[i]) {
      out.push([x1, y1]);
      target -= segs[i];
    } else {
      const f = segs[i] > 0 ? target / segs[i] : 0;
      out.push([x0 + (x1 - x0) * f, y0 + (y1 - y0) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  g.at({ id: "tankwater" }, g => {
    level(g, [[480, 330], [800, 330], [800, 620], [480, 620]], { k: S.tankK(t), color: WATER, shade: false });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: WATER, shade: false });
  });

  g.at({ id: "pipewater" }, g => {
    const k = Math.max(0, Math.min(1, S.pipeK(t)));
    if (k <= 0) return;
    const sub = pipeSub(S.geo.pipe.points, k);
    if (sub.length < 2) return;
    g.line(sub, { w: S.geo.pipe.w, color: WATER, line: 0, shade: false });
  });

  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0) {
    const tap = S.geo.tap;
    const sy = Math.max(S.floatY(t), tap.y + 10);
    g.at({ id: "tapflow" }, g => {
      stream(g, [[tap.x, tap.y + 10], [tap.x, sy]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: WATER, line: 0, shade: false })
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  // Handle: pivot fixed on the tank's left wall, arm turns about it.
  const hp = S.geo.handle.pivot;
  const ang = S.handleTurn(t) * 35 * Math.PI / 180;
  const ex = hp[0] + (-80 * Math.cos(ang) - 70 * Math.sin(ang));
  const ey = hp[1] + (-80 * Math.sin(ang) + 70 * Math.cos(ang));

  // Flap: closed on the tank floor, lifts 70 px when pulled.
  const F = S.geo.flap;
  const lift = 70 * S.flapUp(t);
  const fy = F.y - lift;
  const ax = F.x - 30;      // chain attaches at the flap's left part
  const ay = fy - 9;        // rest position gives (610, 600), as in the sheet

  g.at({ id: "handle" }, g => {
    g.line([[hp[0], hp[1]], [ex, ey]], { w: 14, color: S.col.handle });
    g.circle(hp[0], hp[1], 12, { fill: S.col.handle });
    g.circle(ex, ey, 9, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([[ex, ey], [ax, ay]], { w: 6, color: S.col.chain, dash: [14, 10] });
  });

  g.at({ id: "flap" }, g => {
    g.rect(F.x, fy, F.w, F.h, { fill: S.col.flap, round: 6 });
  });

  // Float: rides on the tank water surface; its arm reaches the tap lever.
  const fx = S.geo.float.x;
  const fyF = S.floatY(t);
  const tap = S.geo.tap;
  g.at({ id: "float" }, g => {
    g.line([[fx, fyF], [tap.x - 18, tap.y - 12]], { w: 8, color: S.col.float });
    g.circle(fx, fyF, S.geo.float.r, { fill: S.col.float });
  });

  // Tap: metal fitting at the tank's top edge.
  g.at({ id: "tap" }, g => {
    g.rect(tap.x, tap.y - 12, 64, 24, { fill: S.col.tap, round: 8 });
    g.rect(tap.x + 36, tap.y - 4, 40, 12, { fill: S.col.tap, round: 6 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function pushK(t) {
  return ease(t, 2.9, 3.9) - ease(t, 4.8, 5.6);
}

function draw(g, t) {
  const P = S.geo.person;
  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: P.x,
      y: 1320,
      h: 720,
      turn: 1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: {
        mood: ["calm", "happy", ease(t, 5.5, 6.5)],
        blink: false
      },
      do: [push(pushK(t), t)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
