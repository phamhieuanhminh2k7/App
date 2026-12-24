globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
```js
// Shared sheet: geometry, colours, and when each state happens. Units: px, y DOWN.
const c01 = v => Math.min(1, Math.max(0, v));

S.geo = {
  tank: { x0: 260, y0: 360, x1: 720, y1: 700 },   // open box; y1 is the tank floor
  bowl: [[330, 880], [670, 880], [640, 1000], [600, 1150], [520, 1200], [470, 1200], [400, 1150], [360, 1000]],
  pipe: { points: [[560, 1190], [560, 1290], [700, 1290], [700, 1000], [850, 1000], [850, 1300]], w: 60 },  // starts at the bowl outlet; crest at y 1000
  handle: { pivot: [740, 430], end: [830, 400] },  // end = the arm end on the outside of the tank
  chain: { from: [830, 400], to: [490, 691] },     // from the handle arm end to the top of the flap
  flap: { x: 490, y: 700, w: 120, h: 18 },        // closed, it sits on the tank floor (y 700)
  float: { x: 360, r: 26 },                        // the float ball's x and radius
  tap: { x: 260, y: 380 },                         // on the tank's left wall
  person: { x: 930 },                              // beside the toilet, facing the handle
  ground: 1340                                     // nothing above 1370 is hidden by subtitles
};

S.col = {
  water: "#2f9be0",   // the ONE blue for all water: tank, bowl, pipe, tap stream
  sky: "#8cc6ea", ground: "#7cc36a",
  tank: "#e9eef2", bowl: "#f7fbff", pipe: "#b9c4cc",
  handle: "#7d8790", chain: "#5c6670", flap: "#3d3d3d",
  float: "#f2c14e", tap: "#a8b2ba",
  shirt: "#e8604c", skin: "#f1c7a0", hair: "#3b2a20",
  text: "#222222"
};

// Tank: full, drains 6.0-8.4 to 0.4, refills 14.3-19.6 to 0.95
S.tankK = t => c01(1 - 0.6 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.6));

// Bowl: 0.5, rises to 0.85 with the tank water (6.0-8.4), empties 11.8-13.9 to 0.1
S.bowlK = t => c01(0.5 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9));

// Pipe: fills 8.8-11.4, drains 11.8-13.9
S.pipeK = t => c01(ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9));

// Flap: goes up 3.0-4.2, stays up during the flush, closes 13.6-14.9
S.flapUp = t => c01(ease(t, 3.0, 4.2) * (1 - ease(t, 13.6, 14.9)));

// Handle: pushed 3.0-3.8, held, released 13.4-14.2 (with the flap closing)
S.handleTurn = t => c01(ease(t, 3.0, 3.8) * (1 - ease(t, 13.4, 14.2)));

// Tap: opens 14.0-14.4, closes 19.2-19.6
S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 19.2, 19.6));

// Float ball centre = the tank water surface, computed exactly as level() does
// (top = tank y0, bottom = tank y1, surface = bottom + 14 - k * (bottom - top + 28)).
S.floatY = t => {
  const k = S.tankK(t), T = S.geo.tank;
  return T.y1 + 14 - k * (T.y1 - T.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// State: what happens when. Every function takes a second t and returns a value in 0..1 (floatY returns y in px).
// Timings follow the narrator's lines 1 to 7.

// Tank level as level() reads it: 0.5 = full. The surface of a full tank is then
// halfway down from the rim (y 530) instead of above it.
S.tankK = t => 0.5 * c01(1 - 0.6 * ease(t, 6.0, 8.4) + 0.55 * ease(t, 14.3, 19.6));

S.bowlK = t => c01(0.5 + 0.35 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9));

S.pipeK = t => c01(ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9));

S.flapUp = t => c01(ease(t, 3.0, 4.2) * (1 - ease(t, 13.6, 14.9)));

S.handleTurn = t => c01(ease(t, 3.0, 3.8) * (1 - ease(t, 13.4, 14.2)));

S.tapOpen = t => c01(ease(t, 14.0, 14.4) - ease(t, 19.2, 19.6));

// Same formula as level(): surface = bottom + 14 - k * (bottom - top + 28), with top = tank y0 and bottom = tank y1.
S.floatY = t => {
  const k = S.tankK(t), T = S.geo.tank;
  const top = T.y0, bottom = T.y1;
  return bottom + 14 - k * (bottom - top + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill([S.col.sky, "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // Tank: open box with walls and a floor, no water
  g.at({ id: "tank" }, g => {
    const T = S.geo.tank;
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], {
      w: 14,
      color: dark(S.col.tank),
      soft: true
    });
  });

  // Bowl: outline only, empty
  g.at({ id: "bowl" }, g => {
    const pts = S.geo.bowl.concat([S.geo.bowl[0]]);
    g.line(pts, { w: 12, color: dark(S.col.bowl), soft: true });
  });

  // Pipe: bent tube outline with empty interior
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe.points;
    g.line(P, { w: S.geo.pipe.w + 12, color: dark(S.col.pipe), soft: true });
    g.line(P, { w: S.geo.pipe.w - 12, color: "#dfe8ee", soft: true });
  });
}

function drawTop(g, t) {
  g.label("tank", [260, 500], [-170, 0], { at: at("tank") });
  g.label("bowl", [330, 930], [-200, 0], { at: at("bowl") });
  g.label("pipe", [850, 1100], [100, -120], { at: at("pipe") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const tankPts = [[T.x0, T.y0], [T.x1, T.y0], [T.x1, T.y1], [T.x0, T.y1]];

  g.at({ id: "tankwater" }, g => {
    level(g, tankPts, { k: S.tankK(t), color: S.col.water });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.points, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  const open = S.tapOpen(t);
  if (open > 0) {
    const x = 290, top = 384, bottom = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[x, top], [x, bottom]], { w: 14 * open, color: S.col.water, soft: true });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank;
  const H = S.geo.handle;
  const F = S.geo.flap;
  const fl = S.geo.float;
  const tp = S.geo.tap;

  const hk = S.handleTurn(t);
  const ang = hk * -28;
  const armEnd = [H.end[0] + 0, H.end[1] + 0];
  const rot = (p, deg) => {
    const r = deg * Math.PI / 180;
    const dx = p[0] - H.pivot[0], dy = p[1] - H.pivot[1];
    return [H.pivot[0] + dx * Math.cos(r) - dy * Math.sin(r),
            H.pivot[1] + dx * Math.sin(r) + dy * Math.cos(r)];
  };
  const hEnd = rot(H.end, ang);

  const fk = S.flapUp(t);
  const flapTop = [F.x, F.y - F.h / 2];
  const flapLift = fk * 70;
  const flapCY = F.y - flapLift;

  const floatY = S.floatY(t);
  const tapK = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([H.pivot, hEnd], { w: 22, color: S.col.handle, soft: true });
    g.circle(H.pivot[0], H.pivot[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const from = hEnd;
    const to = [F.x, flapCY - F.h / 2];
    g.line([from, to], { w: 8, color: S.col.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.rect(F.x, flapCY, F.w, F.h, { fill: S.col.flap, round: 6 });
  });

  g.at({ id: "float" }, g => {
    g.line([[fl.x, floatY - fl.r - 60], [fl.x, floatY - fl.r * 0.5]], { w: 6, color: S.col.float });
    g.circle(fl.x, floatY, fl.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tp.x - 12, tp.y - 10, 40, 20, { fill: S.col.tap, round: 6 });
    g.line([[tp.x - 12, tp.y], [tp.x - 40, tp.y]], { w: 14, color: S.col.tap, soft: true });
    g.circle(tp.x - 40, tp.y, 10, { fill: S.col.tap });
    if (tapK > 0) {
      g.line([[tp.x - 40, tp.y + 10], [tp.x - 40, tp.y + 10 + 6 * tapK]], { w: 0, color: S.col.water });
    }
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  // Hand pushes the handle in line 2 (3.0-3.8), holds, lets go at the flap close (13.4-14.2).
  const push = S.handleTurn(t);
  // Body leans toward the tank while pushing.
  const lean = ease(t, 2.6, 3.8) * (1 - ease(t, 13.4, 14.2));
  // Calm while the toilet is quiet; a small smile once the flush has started.
  const smile = ease(t, 3.8, 4.6) * (1 - ease(t, 13.4, 14.2));

  g.at({ id: "person" }, g => {
    man(g, {
      x: 930,
      y: 1340,
      h: 720,
      turn: -1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: ["calm", "happy", smile] },
      do: [
        point(push, [830, 420]),
        leanBy(lean, 6)
      ]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
