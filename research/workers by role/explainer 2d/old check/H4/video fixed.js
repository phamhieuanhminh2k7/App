globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET. Seconds are the narrator's. Geometry in 1080x1920, y DOWN.
S.geo = {
  ground: 1300,
  tank: { x0: 200, y0: 240, x1: 600, y1: 600 },
  // glass for level(): top = y0, bottom = y1
  tankPts: [[200, 240], [600, 240], [600, 600], [200, 600]],
  bowl: [[240, 700], [560, 700], [560, 800], [540, 920], [460, 990], [340, 990], [260, 920], [240, 800]],
  // bowl glass for level(): top = 700, bottom = 990
  bowlTop: 700,
  bowlBottom: 990,
  // pipe centre line starts inside the bowl; w = width
  pipe: { w: 70, pts: [[400, 940], [400, 1110], [240, 1200], [140, 1110], [140, 1260]] },
  handle: { pivot: [600, 330], end: [680, 330] },
  chain: { top: [680, 330], bottom: [400, 576] }, // top on handle arm end, bottom on flap top
  flap: { x: 400, y: 588, w: 160, h: 24 },        // closed: sits on the tank floor (y 600)
  float: { x: 540, r: 34 },
  tap: { x: 200, y: 290 },                        // on the tank's left wall
  person: { x: 780, h: 720 },
};

S.col = {
  water: "#3a9be0",                               // ALL water, one blue
  ground: "#7cc36a",
  tank: "#e9eef2",
  bowl: "#f4f7f9",
  pipe: "#b9c4cc",
  handle: "#6b7b88",
  chain: "#7d8a95",
  flap: "#c94a4a",
  float: "#f2b134",
  tap: "#9aa6b0",
  person: "#e8604c",
  label: "#2b2f36",
};

// Handle pushed 3.0-3.8, back at rest 4.8-5.6
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

// Flap lifts with the chain 3.6-4.8, closes again 13.2-14.4
S.flapUp = t => ease(t, 3.6, 4.8) - ease(t, 13.2, 14.4);

// Tank: full, drains into bowl 6.0-8.4, slight rise from tap, refills 17.2-19.6
S.tankK = t => 1 - 0.55 * ease(t, 6.0, 8.4) + 0.05 * ease(t, 14.3, 16.8) + 0.45 * ease(t, 17.2, 19.6);

// Bowl: full, rises 6.0-8.4, drained 11.8-13.9
S.bowlK = t => 0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4, emptied 12.0-13.9
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 12.0, 13.9);

// Tap: open 14.0-14.3 until 17.2, closed by 17.9
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 17.2, 17.9);

// Float centre = tank water surface, same formula as level(): bottom + 14 - k * (bottom - top + 28)
S.floatY = t => {
  const g = S.geo.tank;
  const k = S.tankK(t);
  return g.y1 + 14 - k * (g.y1 - g.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// STATE: what happens when. Times are the narrator's seconds.

// Tank: full at start, drains into the bowl 6.0-8.4, tap adds 0.025 at 14.3-16.8,
// refill 17.2-19.6 brings it back to full. Full = 0.5, so the water top sits
// halfway down from the rim (y 240) to the floor (y 600), at y 420, as level() computes it.
S.tankK = t =>
  0.5 - 0.275 * ease(t, 6.0, 8.4) + 0.025 * ease(t, 14.3, 16.8) + 0.25 * ease(t, 17.2, 19.6);

// Bowl: 0.6 at rest, rises 6.0-8.4, drained 11.8-13.9.
S.bowlK = t =>
  0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.85 * ease(t, 11.8, 13.9);

// Pipe: fills 8.8-11.4, emptied 12.0-13.9.
S.pipeK = t =>
  ease(t, 8.8, 11.4) - ease(t, 12.0, 13.9);

// Flap: lifts with the chain 3.6-4.8, closes again 13.2-14.4.
S.flapUp = t =>
  ease(t, 3.6, 4.8) - ease(t, 13.2, 14.4);

// Handle: pushed 3.0-3.8, back at rest 4.8-5.6.
S.handleTurn = t =>
  ease(t, 3.0, 3.8) - ease(t, 4.8, 5.6);

// Tap: open 14.0-14.3 until 17.2, closed by 17.9.
S.tapOpen = t =>
  ease(t, 14.0, 14.3) - ease(t, 17.2, 17.9);

// Float centre = tank water surface, computed exactly as level() does:
// y = bottom + 14 - k * (bottom - top + 28), top = tank y0, bottom = tank y1.
S.floatY = t => {
  const tank = S.geo.tank;
  const k = S.tankK(t);
  return tank.y1 + 14 - k * (tank.y1 - tank.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Bent pipe (trap): hollow tube, starts inside the bowl
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.pts;
    g.line(P, { w: S.geo.pipe.w + 14, color: dark(S.col.pipe), soft: true });
    g.line(P, { w: S.geo.pipe.w, color: S.col.pipe, soft: true });
    g.line(P, { w: S.geo.pipe.w - 24, color: "#eef6fa", soft: true });
  });

  // Bowl: open outline it can hold water in
  g.at({ id: "bowl" }, g => {
    const B = S.geo.bowl;
    g.line(B, { w: 22, color: dark(S.col.bowl), soft: true });
    g.line(B, { w: 12, color: S.col.bowl, soft: true });
  });

  // Tank: open box with a floor, no lid
  g.at({ id: "tank" }, g => {
    const P = [[200, 240], [200, 600], [600, 600], [600, 240]];
    g.line(P, { w: 30, color: dark(S.col.tank), soft: true });
    g.line(P, { w: 18, color: S.col.tank, soft: true });
  });
}

function drawTop(g, t) {
  g.label("Tank", [600, 300], [180, -40], { at: at("tank") });
  g.label("Bowl", [560, 760], [200, 40], { at: at("bowl") });
  g.label("Pipe", [400, 1110], [150, 40], { at: at("pipe") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// ===== the file of the role "water": tank, bowl, pipe and tap stream =====

// All water is one blue, S.col.water, with the same 40% white sheen everywhere.
const WATER_SHEEN = "rgba(255,255,255,.4)";

// The first `frac` (0..1) of a polyline's length, as a new polyline.
function pipeUpTo(pts, frac) {
  const f = Math.max(0, Math.min(1, frac));
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push(L);
    total += L;
  }
  const want = total * f;
  const out = [pts[0]];
  let acc = 0;
  for (let i = 0; i < segs.length; i++) {
    const L = segs[i];
    if (acc + L <= want) {
      out.push(pts[i + 1]);
      acc += L;
    } else {
      const k = L > 0 ? (want - acc) / L : 0;
      const a = pts[i], b = pts[i + 1];
      out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  // Tank water: full = 0.5, so the water top sits halfway between the rim (y 240)
  // and the floor (y 600), at y 420: 600 + 14 - 0.5 * (360 + 28) = 420.
  // Drains into the bowl 6.0-8.4, rises again from the tap and refill 14.3-19.6.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, {
      k: S.tankK(t),
      color: S.col.water,
      glass: WATER_SHEEN
    });
  });

  // Bowl water: rises 6.0-8.4, drained 11.8-13.9.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, {
      k: S.bowlK(t),
      color: S.col.water,
      glass: WATER_SHEEN
    });
  });

  // Pipe water: climbs from the bowl into the bent pipe 8.8-11.4, drained 12.0-13.9.
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    const pts = pipeUpTo(S.geo.pipe.pts, k);
    if (pts.length >= 2 && k > 0.001) {
      g.line(pts, { w: S.geo.pipe.w, color: S.col.water, line: 0 });
      g.line(pts, { w: S.geo.pipe.w, color: WATER_SHEEN, line: 0 });
    }
  });

  // Tap stream: only while the tap is open (not before 14.0, gone before 19.9).
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t <= 19.9) {
      const k = S.tapOpen(t);
      const surf = S.floatY(t);
      stream(g, [[230, 292], [230, surf]], {
        n: 9,
        moved: t * 200,
        k: k,
        draw: (g, i, kk) => {
          g.circle(0, 0, 12, { fill: S.col.water, line: 0 });
          g.circle(0, 0, 12, { fill: WATER_SHEEN, line: 0 });
        }
      });
    }
  });
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// MECHANISM: handle, chain, flap, float, tap
// Parts drawn only in their named groups. Geometry and state from the sheet.

function draw(g, t) {
  const G = S.geo;
  const hx0 = G.handle.pivot[0], hy0 = G.handle.pivot[1];
  const hEnd = G.handle.end;
  const turn = S.handleTurn(t);

  // Handle arm end swings down a little when pushed (rotation about pivot).
  const ang = turn * 18 * Math.PI / 180;
  const ex = hx0 + (hEnd[0] - hx0) * Math.cos(ang);
  const ey = hy0 + (hEnd[1] - hy0) + (hEnd[0] - hx0) * Math.sin(ang);
  const armEnd = [ex, ey];

  // Flap rises with chain: from closed (y 588) to lifted (y 520).
  const fk = S.flapUp(t);
  const flapY = G.flap.y - 68 * fk;
  const flapX = G.flap.x;

  // Chain runs from the handle arm end to the flap top.
  const chainTop = armEnd;
  const chainBottom = [flapX, flapY - G.flap.h / 2];

  // Float centre rides ON the tank water surface, using the same formula as level():
  // surface = bottom + 14 - k * (bottom - top + 28), with the same k as the tank water.
  const tank = G.tank;
  const kTank = Math.max(0, Math.min(1, S.tankK(t)));
  const surfaceY = tank.y1 + 14 - kTank * (tank.y1 - tank.y0 + 28);
  const fx = G.float.x;
  const fy = surfaceY;

  // Tap opening: tap lever swings a little when open.
  const tapK = S.tapOpen(t);
  const tapX = G.tap.x, tapY = G.tap.y;

  g.at({ id: "handle" }, g => {
    g.line([[hx0, hy0], armEnd], { w: 22, color: S.col.handle, soft: true });
    g.circle(hx0, hy0, 26, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([chainTop, chainBottom], { w: 8, color: S.col.chain, soft: true, dash: [20, 12] });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapX, flapY, G.flap.w, G.flap.h, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.circle(fx, fy, G.float.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tapX, tapY, 36, 70, { fill: S.col.tap, round: 8 });
    g.line([[tapX + 18, tapY - 4], [tapX + 18 + 26 * tapK, tapY - 4 - 22 * tapK]], { w: 10, color: S.col.tap, soft: true });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const k = S.handleTurn(t);
  const mood = t < 6 ? "calm" : t < 14 ? "worried" : "happy";
  const reach = t < 3
    ? leanBy(bump(t, 0.3, 2.3), 4)
    : point(k, S.geo.handle.end);

  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: 760,
      y: S.geo.ground,
      h: S.geo.person.h,
      arm: 480,
      shirt: S.col.person,
      turn: -1,
      face: { mood },
      do: [reach],
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
