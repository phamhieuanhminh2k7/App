globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet. All numbers are points, x right, y DOWN. Only assigns to S.
S.geo = {
  ground: 1330,
  tank: { x0: 220, y0: 300, x1: 640, y1: 680 },
  bowl: [[300, 880], [660, 880], [640, 1000], [590, 1100], [500, 1130], [400, 1130], [340, 1080], [310, 990]],
  pipe: { w: 70, points: [[600, 1100], [600, 1200], [760, 1200], [760, 1280]] }, // starts inside the bowl's bottom
  handle: { pivot: { x: 640, y: 420 }, end: { x: 760, y: 380 } },                // on the tank's outer right wall
  chain: { from: { x: 620, y: 420 }, to: { x: 430, y: 668 } },                   // hangs from handle lever to flap
  flap: { x: 430, y: 673, w: 150, h: 14 },                                       // closed: rests on tank floor (y 680)
  float: { x: 350, r: 36 },                                                      // rides on the tank water surface
  tap: { x: 580, y: 330 },                                                       // on the tank's inner back wall
  person: { x: 900 },
};

S.col = {
  water: "#2f8fd6",      // the one blue for ALL water
  tank: "#e4ebf0", tankWall: "#9fb3c2",
  bowl: "#f4f7f9", bowlEdge: "#c9d3da",
  pipe: "#aab6bf",
  ground: "#7cc36a",
  handle: "#4f5960", chain: "#6b7177",
  flap: "#3a3a3a",       // rubber, dark
  float: "#f2c14e",
  tap: "#c9d1d6",
  person: "#e8604c",
};

// Tank: full, drains to 0.35 into the bowl (6.0-8.4), refills to 0.95 (14.3-19.6).
S.tankK = t => 1 - 0.65 * ease(t, 6.0, 8.4) + 0.6 * ease(t, 14.3, 19.6);

// Bowl: 0.6 quiet, rises to 0.95 as tank water pours in, falls to 0.2 when pulled away.
S.bowlK = t => 0.6 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9);

// Pipe (trap): fills and climbs over its top (8.8-11.4), empties (11.8-13.9).
S.pipeK = t => ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9);

// Flap: lifts at 3.0-4.2, stays up while water passes, closes at 8.4-9.0.
S.flapUp = t => ease(t, 3.0, 4.2) - ease(t, 8.4, 9.0);

// Handle: pushed 3.0-4.0, springs back 5.6-6.4. Only the handle, not the flap, follows this.
S.handleTurn = t => ease(t, 3.0, 4.0) - ease(t, 5.6, 6.4);

// Tap: open 14.0-14.3 until 19.0, closed by 19.5.
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.0, 19.5);

// Float centre = tank water surface, same formula as level():
// bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const T = S.geo.tank;
  const k = S.tankK(t);
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  const closed = p => p.concat([p[0]]);

  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground);

  g.at({ id: "tank" }, g => {
    g.rect(430, 490, 420, 380, { fill: S.col.tank, line: 0 });
    g.rect(228, 490, 16, 380, { fill: S.col.tankWall, line: 0 });
    g.rect(632, 490, 16, 380, { fill: S.col.tankWall, line: 0 });
    g.rect(430, 688, 420, 16, { fill: S.col.tankWall, line: 0 });
  });

  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.points, { w: S.geo.pipe.w, color: S.col.pipe, line: 0 });
  });

  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowl, { fill: S.col.bowl, line: 0 });
    g.line(closed(S.geo.bowl), { w: 8, color: S.col.bowlEdge });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const k = S.tankK(t);
  // Surface height from the same formula as the shared sheet, kept inside the tank walls.
  let sy = T.y1 + 14 - k * (T.y1 - T.y0 + 28);
  if (sy < T.y0) sy = T.y0;
  if (sy > T.y1) sy = T.y1;
  g.at({ id: "tankwater" }, g => {
    g.shape([[T.x0, sy], [T.x1, sy], [T.x1, T.y1], [T.x0, T.y1]], { fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    const k = Math.max(0, Math.min(1, S.bowlK(t)));
    level(g, S.geo.bowl, { k: k, color: S.col.water, fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.pipe;
  const k = S.pipeK(t);
  g.at({ id: "pipewater" }, g => {
    if (k > 0.001) {
      g.line(P.points, { w: P.w - 14, color: S.col.water, line: 0, soft: false, draw: k });
    }
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const tap = S.geo.tap;

  // float: rides on the tank water surface, kept inside the tank walls, with its arm up to the tap.
  // Note: the float's height follows the water (S.floatY), so at 16.4 it sits near y 429 inside the tank.
  // The "water tank" label must be placed clear of that spot (x 314-386, y 393-465) by the label worker.
  g.at({ id: "float" }, g => {
    g.inside(c => c.rect(T.x0, T.y0, T.x1 - T.x0, T.y1 - T.y0), g => {
      g.line([[fx + fr - 6, fy - 6], [tap.x - 40, tap.y + 10]], { w: 8, color: "#8a949b", soft: true });
      g.circle(fx, fy, fr, { fill: S.col.float });
    });
  });

  // tap: fixed on the tank's inner back wall
  g.at({ id: "tap" }, g => {
    g.rect(tap.x, tap.y, 80, 28, { fill: S.col.tap, round: 8 });
    g.rect(tap.x - 30, tap.y - 6, 24, 16, { fill: S.col.tap, round: 6 });
  });

  // tapflow: water from the tap, only while the tap is open
  const k = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && k > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const startY = tap.y + 16;
      const endY = startY + (fy - startY) * k;
      g.line([[tap.x, startY], [tap.x, endY]], { w: 14, color: S.col.water, soft: true });
    });
  }
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const F = S.geo.flap;
  const k = S.flapUp(t);
  g.at({ x: F.x, y: F.y - 80 * k, r: -25 * k, id: "flap" }, g => {
    g.rect(0, 0, F.w, F.h, { fill: S.col.flap, round: 6, line: 0 });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const H = S.geo.handle;
  const C = S.geo.chain;
  const F = S.geo.flap;

  // The handle turns about its pivot: pushed down 3.0-4.0, springs back 5.6-6.4.
  const turn = S.handleTurn(t);
  const ang = -25 * Math.PI / 180 * turn;

  const rot = (p) => {
    const dx = p.x - H.pivot.x;
    const dy = p.y - H.pivot.y;
    return [
      H.pivot.x + dx * Math.cos(ang) - dy * Math.sin(ang),
      H.pivot.y + dx * Math.sin(ang) + dy * Math.cos(ang)
    ];
  };

  // The flap lifts (flapUp), so the chain's far end rises with it.
  const k = S.flapUp(t);
  const start = rot(C.from);
  const end = [C.to.x, C.to.y - 70 * k];

  g.at({ id: "handle" }, g => {
    g.line([[H.pivot.x, H.pivot.y], rot(H.end)], { w: 22, color: S.col.handle });
    g.circle(H.pivot.x, H.pivot.y, 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    chain(g, [start, end], {
      n: 9,
      moved: 0,
      draw: g => g.oval(0, 0, 16, 26, { fill: S.col.chain, line: 0 })
    });
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  const reach = ease(t, 2.8, 3.6) - ease(t, 5.6, 6.4);
  const mood = t < 3 ? "calm" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      id: "person",
      x: S.geo.person.x,
      y: 1330,
      h: 720,
      shirt: S.col.person,
      hair: "#3b2a1e",
      skin: "#f1c7a0",
      style: "long",
      face: { mood: mood },
      do: [point(reach, [S.geo.handle.end.x, S.geo.handle.end.y])]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {
  // Labels only; no parts drawn here.
}

function drawTop(g, t) {
  const ok = (v, d) => (typeof v === "number" && isFinite(v) ? v : d);
  const floatAt = tt => {
    const y = S.floatY(ok(tt, 0));
    return [350, ok(y, 480)];
  };
  g.label("water tank", [300, 500], [0, -120], { at: at("tank") });
  g.label("float", floatAt, [-170, -40], { at: at("float") });
  g.label("flap", [430, 673], [-190, 60], { at: at("flap") });
  g.label("toilet bowl", [640, 960], [120, 0], { at: at("bowl") });
  g.label("trap pipe", [700, 1200], [-260, 60], { at: at("pipe") });
  g.label("tap", [ok(S.geo.tap.x, 580), ok(S.geo.tap.y, 330)], [-110, -60], { at: at("tap") });
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
