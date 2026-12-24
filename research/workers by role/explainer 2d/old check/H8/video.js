globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet. Coordinates in pixels, y DOWN. Times are the narrator's seconds.

// ---- state (what happens when) ----
// Tank drains 6.0-8.4 to 0.3, refills 14.3-19.6.
S.tankK = t => 1 - 0.7 * ease(t, 6.0, 8.4) + 0.6 * ease(t, 14.3, 19.6);
// Bowl rises 6.0-8.4, empties 11.8-13.9.
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9);
// Pipe holds water at rest, fills 8.8-11.4, drains 11.8-13.9.
S.pipeK = t => 0.4 + 0.6 * ease(t, 8.8, 11.4) - 1.0 * ease(t, 11.8, 13.9);
// Handle pushed down 3.0-3.8, released 5.4-6.2.
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 5.4, 6.2);
// Flap opens 3.6-4.6, closes 13.6-14.2.
S.flapUp = t => ease(t, 3.6, 4.6) - ease(t, 13.6, 14.2);
// Tap open 14.0-14.3 through 19.4-19.6.
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.4, 19.6);
// Float centre sits on the water surface. Same formula as level():
// top = y0, bottom = y1 of the tank shape.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

// ---- geo (where things are) ----
S.geo = {
  ground: 1290,                                  // floor line; nothing below y 1370 is drawn
  tank: { x0: 340, y0: 400, x1: 740, y1: 680 },  // open box above the bowl
  bowl: [[300, 800], [330, 1010], [390, 1090], [510, 1120],
         [630, 1090], [690, 1010], [720, 800]],  // open-top bowl outline
  pipe: {                                        // trap, starts at the bowl's bottom
    w: 70,
    points: [[500, 1100], [500, 1220], [820, 1220], [820, 980]]
  },
  handle: { pivot: [770, 420], end: [880, 420] }, // lever on the tank's outer wall
  chain: { from: [800, 420], to: [560, 660] },    // from a point on the handle arm to the flap top
  flap: { x: 560, y: 670, w: 150, h: 20 },        // closed, sitting on the tank floor
  float: { x: 600, r: 34 },                       // ball; centre y comes from S.floatY
  tap: { x: 350, y: 360 },                        // spout at the tank's wall, above the water
  person: { x: 930 },                             // stands beside the toilet, right side
};

// ---- colours ----
S.col = {
  water: "#3a9ee0",   // one blue for all water
  glass: "rgba(255,255,255,.3)",
  ground: "#7cc36a",
  tank: "#e9eef2",
  bowl: "#f4f6f8",
  pipe: "#c9d1d8",
  handle: "#9aa3ad",
  chain: "#6b7280",
  flap: "#b5483a",
  float: "#f2c14e",
  tap: "#b0b8c1",
  skin: "#e8b48c",
  shirt: "#e8604c",
  hair: "#3b2a1e",
  label: "#222222",
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// State: what happens when. Each function takes the narrator's second t.
// Uses ease(t, a, b) from the kit, as in the shared sheet: 0 before a, 1 after b.

// ---- state (what happens when) ----
// Tank drains 6.0-8.4 to 0.3, refills 14.3-19.6.
S.tankK = t => 1 - 0.7 * ease(t, 6.0, 8.4) + 0.6 * ease(t, 14.3, 19.6);

// Bowl rises 6.0-8.4, empties 11.8-13.9.
S.bowlK = t => 0.7 + 0.25 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9);

// Pipe holds water at rest, fills 8.8-11.4, drains 11.8-13.9.
S.pipeK = t => 0.4 + 0.6 * ease(t, 8.8, 11.4) - 1.0 * ease(t, 11.8, 13.9);

// Handle pushed down 3.0-3.8, released 5.4-6.2.
S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 5.4, 6.2);

// Flap opens 3.6-4.6, closes 13.6-14.2.
S.flapUp = t => ease(t, 3.6, 4.6) - ease(t, 13.6, 14.2);

// Tap open 14.0-14.3 through 19.4-19.6.
S.tapOpen = t => ease(t, 14.0, 14.3) - ease(t, 19.4, 19.6);

// Float centre sits on the tank water surface, same formula as level():
// y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

// ---- geo (needed by floatY) ----
S.geo = {
  ground: 1290,
  tank: { x0: 340, y0: 400, x1: 740, y1: 680 },
  bowl: [[300, 800], [330, 1010], [390, 1090], [510, 1120],
         [630, 1090], [690, 1010], [720, 800]],
  pipe: {
    w: 70,
    points: [[500, 1100], [500, 1220], [820, 1220], [820, 980]]
  },
  handle: { pivot: [770, 420], end: [880, 420] },
  chain: { from: [800, 420], to: [560, 660] },
  flap: { x: 560, y: 670, w: 150, h: 20 },
  float: { x: 600, r: 34 },
  tap: { x: 350, y: 360 },
  person: { x: 930 },
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    g.line([[340, 400], [340, 680], [740, 680], [740, 400]], { w: 14, color: "#6b7785" });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 14, color: "#6b7785" });
  });

  g.at({ id: "pipe" }, g => {
    pipe(g, S.geo.pipe.points, { w: S.geo.pipe.w, full: 0, color: "#6b7785" });
  });
}

function drawTop(g, t) {
  g.label("water tank", [540, 400], [0, -70], {});
  g.label("bowl", [300, 950], [-200, 0], {});
  g.label("trap pipe", [660, 1220], [0, 80], {});
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const bowlPts = S.geo.bowl;
  const pipeGeo = S.geo.pipe;
  const tankBox = [[340, 400], [740, 400], [740, 680], [340, 680]];

  // Water in the tank: rises and falls with S.tankK, same surface the float rides on.
  g.at({ id: "tankwater" }, g => {
    level(g, tankBox, { k: S.tankK(t), color: S.col.water, glass: S.col.glass });
  });

  // Water in the bowl: rises 6.0-8.4, empties 11.8-13.9.
  g.at({ id: "bowlwater" }, g => {
    level(g, bowlPts, { k: S.bowlK(t), color: S.col.water, glass: S.col.glass });
  });

  // Water in the bent pipe: fills 8.8-11.4, drains 11.8-13.9.
  g.at({ id: "pipewater" }, g => {
    pipe(g, pipeGeo.points, {
      w: pipeGeo.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  // Stream from the tap: only while the tap is open (not before 14.0, gone before 19.9).
  // Colour matched to the rendered tank water, rgb(137,197,236) = #89c5ec.
  if (t >= 14.0 && t <= 19.9) {
    g.at({ id: "tapflow" }, g => {
      const k = S.tapOpen(t);
      const surY = S.floatY(t);
      stream(g, [[350, 372], [350, surY]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, kk) => {
          g.circle(0, 0, 9 * k + 1, { fill: "#89c5ec", line: 0 });
        }
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// Mechanism: handle, chain, flap, float, tap.
// Each part is drawn in its own named group; positions follow the shared state.

function draw(g, t) {
  const hk = S.handleTurn(t);          // 0..1 handle pushed
  const fk = S.flapUp(t);              // 0..1 flap open
  const tapK = S.tapOpen(t);

  // float centre rides on the tank water surface, same formula as level()
  const tg = S.geo.tank;
  const surfK = S.tankK(t);
  const fy = tg.y1 + 14 - surfK * (tg.y1 - tg.y0 + 28);

  const hp = S.geo.handle.pivot;       // [770, 420]
  const he = S.geo.handle.end;         // [880, 420]
  const arm = he[0] - hp[0];
  const ang = hk * 28 * Math.PI / 180;
  const armTip = [
    hp[0] + arm * Math.cos(ang),
    hp[1] + arm * Math.sin(ang)
  ];

  // flap: closed on tank floor (its top at y 670), lifts when open
  const fl = S.geo.flap;
  const flapCx = fl.x;
  const flapCy = fl.y - fk * 90;
  const flapTopY = flapCy - fl.h / 2;

  // chain: from the handle arm tip to the flap top
  const chainStart = armTip;
  const chainEnd = [flapCx, flapTopY];

  g.at({ id: "handle" }, g => {
    g.line([hp, armTip], { w: 16, color: S.col.handle, line: 0 });
    g.circle(hp[0], hp[1], 14, { fill: S.col.handle, line: 0 });
    g.circle(armTip[0], armTip[1], 9, { fill: S.col.handle, line: 0 });
  });

  g.at({ id: "chain" }, g => {
    const n = 9;
    const pts = [];
    for (let i = 0; i <= n; i++) {
      const k = i / n;
      pts.push([
        chainStart[0] + (chainEnd[0] - chainStart[0]) * k,
        chainStart[1] + (chainEnd[1] - chainStart[1]) * k + Math.sin(k * Math.PI) * 6 * (1 - fk)
      ]);
    }
    g.line(pts, { w: 6, color: S.col.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapCx, flapCy, fl.w, fl.h, { fill: S.col.flap, round: 8, line: 0 });
  });

  g.at({ id: "float" }, g => {
    const fx = S.geo.float.x;
    const fr = S.geo.float.r;
    // float arm: from a pivot on the tank's inner wall down to the ball
    const armPivot = [tg.x1 - 20, tg.y0 + 40];
    g.line([armPivot, [fx, fy]], { w: 8, color: S.col.handle, line: 0 });
    g.circle(fx, fy, fr, { fill: S.col.float, line: 0 });
  });

  g.at({ id: "tap" }, g => {
    const tp = S.geo.tap;
    // metal spout at the tank's wall, above the water
    g.rect(tp.x, tp.y, 60, 22, { fill: S.col.tap, round: 6, line: 0 });
    g.rect(tp.x - 24, tp.y + 14, 18, 40, { fill: S.col.tap, round: 6, line: 0 });
  });

  g.at({ id: "tapflow" }, g => {
    if (t < 14.0 || t > 19.9) return;
    const k = tapK;
    if (k <= 0) return;
    const tp = S.geo.tap;
    const topY = tp.y + 60;
    const botY = topY + 200 * k;
    g.line([[tp.x - 24, topY], [tp.x - 24, botY]], { w: 10, color: S.col.water, soft: true });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  // Stands in frame beside the toilet. Steps in a little during line 1.
  const go = path(t, 720, [0, 850], [2.6, 840]);

  // Raises the arm to the handle during line 2, lets go after.
  const reachK = S.handleTurn(t);

  // Watches the flush, then cheers when the float rises.
  const cheerK = bump(t, 18.0, 2.0);

  const mood = t > 14 ? "happy" : "calm";

  g.at({ id: "person" }, g => {
    man(g, {
      go,
      y: 1290,
      h: 720,
      arm: 380,
      shirt: "#e8604c",
      hair: "#3b2a1e",
      skin: "#e8b48c",
      style: "long",
      face: { mood },
      do: [point(reachK, [880, 430]), cheer(cheerK, t)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
