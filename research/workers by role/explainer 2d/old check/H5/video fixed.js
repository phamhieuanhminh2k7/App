globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// SHARED SHEET: geometry and colours only. Picture 1080x1920, x right, y DOWN.
// Nothing above is timed here; the state role owns what happens when.
S.geo = {
  ground: 1330,                                   // ground line; nothing of the scene below y 1370 except ground
  tank: { x0: 260, y0: 380, x1: 820, y1: 740 },   // open box, floor at y1
  tankPts: [[260, 380], [820, 380], [820, 740], [260, 740]], // glass shape for level()
  // bowl: open cup under the tank; its drain sits under the flap
  bowl: [[380, 820], [400, 1040], [480, 1120], [720, 1120], [800, 1040], [820, 820]],
  // pipe: centre line starts inside the bowl, rises over a bend, drains to the ground; drawn behind the bowl
  pipe: { w: 70, pts: [[600, 1080], [600, 1200], [240, 1200], [240, 1010], [330, 1010], [330, 1250]] },
  // handle: pivot on the tank's outer wall; armEnd is its rest position (pushing turns it around pivot)
  handle: { pivot: [870, 560], armEnd: [940, 540] },
  // chain: from the handle's arm end to the top of the flap
  chain: { from: [940, 540], to: [540, 718] },
  // flap: closed, sits on the tank floor (y 740) over the drain
  flap: { x: 540, y: 729, w: 150, h: 22 },
  // float: ball rides on the tank water surface; its centre y is that surface
  float: { x: 720, r: 36 },
  // tap: spout on the tank wall, above the full water line
  tap: { x: 640, y: 340 },
  // person: stands beside the toilet on the ground, x is the middle of his body
  person: { x: 950 },
};

S.col = {
  water: "#3a9ee6",          // ALL water (tank, bowl, pipe, tapflow) is this one blue
  bg: ["#8cc6ea", "#dff0f7"],
  ground: "#7cc36a",
  tank: "#c9d6e0",
  bowl: "#eef3f6",
  pipe: "#aab6c0",
  handle: "#5d6875",
  chain: "#7d8793",
  flap: "#3b3f4a",
  float: "#f2a33a",
  tap: "#b5c0c9",            // metal
  person: {
    shirt: "#e8604c",
    skin: "#f0c09a",
    hair: "#3b2a20",
    pants: "#2d3e50",
  },
  text: "#1f2d3a",
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// Owner's note: a full tank's water top sits halfway down from the rim (y0 = 380) to the floor (y1 = 740),
// i.e. y = 560. level() puts the surface at bottom + 14 - k * (bottom - top + 28) = 754 - 388k,
// so the fullest fill level is k = 0.5. FULL scales every tank fill value to that maximum.
const FULL = 0.5;

S.tankK = t => FULL * Math.max(0, Math.min(1, 1 - 0.8 * ease(t, 6.0, 14.3) + 0.75 * ease(t, 14.3, 19.6)));

S.bowlK = t => Math.max(0, Math.min(1, 0.6 + 0.25 * ease(t, 6.0, 8.4) - 0.75 * ease(t, 11.8, 13.9)));

S.pipeK = t => Math.max(0, Math.min(1, ease(t, 8.8, 11.4) - ease(t, 11.8, 13.9)));

S.flapUp = t => Math.max(0, Math.min(1, ease(t, 3.0, 5.0) - ease(t, 13.0, 14.2)));

S.handleTurn = t => Math.max(0, Math.min(1, ease(t, 3.0, 4.2) - ease(t, 5.6, 6.8)));

S.tapOpen = t => Math.max(0, Math.min(1, ease(t, 14.0, 14.4) - ease(t, 18.9, 19.6)));

S.floatY = t => {
  const ys = S.geo.tankPts.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(S.col.bg);
  g.ground(S.geo.ground, S.col.ground, { hill: 30 });

  // pipe first: it stands behind the bowl
  g.at({ id: "pipe" }, g => {
    g.line(S.geo.pipe.pts, { w: S.geo.pipe.w, color: S.col.pipe, soft: true });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 18, color: S.col.bowl, soft: true, shade: true });
  });

  g.at({ id: "tank" }, g => {
    g.line([[260, 380], [260, 740], [820, 740], [820, 380]], { w: 18, color: S.col.tank, soft: true });
  });
}

function drawTop(g, t) {
  g.label("tank", [300, 380], [0, -70], { at: at("tank") });
  g.label("bowl", [380, 960], [-150, -20], { at: at("bowl") });
  g.label("pipe", [240, 1100], [-100, 0], { at: at("pipe") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
// ===== role "water": all water and only water =====
const WATER_LIGHT = tint(S.col.water, "#ffffff", 0.4); // same look as the level() water in the tank

// Height of the bowl's water surface for a fill k (same formula as level()).
function bowlSurfaceY(k) {
  const ys = S.geo.bowl.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - k * (bottom - top + 28);
}

// Water is drawn over the glass of the tank, bowl and pipe so it stays visible.
function drawTop(g, t) {
  // Tank water: clipped to the inside of the tank so it never shows outside it.
  g.at({ id: "tankwater" }, g => {
    g.inside(c => c.rect(262, 382, 556, 356), g => {
      level(g, S.geo.tankPts, { k: S.tankK(t), color: S.col.water });
    });

    // Water pouring from the tank drain down onto the bowl water during line 3.
    const pour = bump(t, 6.0, 2.4);
    if (pour > 0.001) {
      const landY = bowlSurfaceY(S.bowlK(t));
      g.at({ a: pour }, g => {
        stream(g, [[540, 736], [540, landY]], {
          n: 7,
          moved: t * 300,
          draw: (g, i, k) => g.circle(0, 0, 9, { fill: WATER_LIGHT, line: 0 })
        });
      });
    }
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.pts, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });
}

function draw(g, t) {
  // The stream from the tap is drawn only while the tap is open.
  const open = S.tapOpen(t);
  if (open > 0.001) {
    g.at({ id: "tapflow", a: open }, g => {
      const surf = S.floatY(t);
      stream(g, [[S.geo.tap.x, S.geo.tap.y + 12], [S.geo.tap.x, surf]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 10, { fill: WATER_LIGHT, line: 0 })
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  // ----- handle: turns around its pivot when pushed -----
  const P = S.geo.handle.pivot;
  const hk = S.handleTurn(t);
  const th0 = Math.atan2(-20, 70);          // rest angle, so the arm end is S.geo.handle.armEnd
  const L = Math.hypot(70, 20);
  const th = th0 + hk * 0.698;              // pushed: about 40 degrees down
  const end = [P[0] + L * Math.cos(th), P[1] + L * Math.sin(th)];

  // ----- flap: closed on the tank floor, lifts when the chain pulls -----
  const fk = S.flapUp(t);
  const fcx = S.geo.flap.x;
  const fcy = S.geo.flap.y - 90 * fk;       // flap centre
  const top = [fcx, fcy - S.geo.flap.h / 2]; // top of the flap, where the chain ends

  // ----- float: its centre is the tank water surface, rising with the fill -----
  const ys = S.geo.tankPts.map(p => p[1]);
  const topY = Math.min(...ys);
  const botY = Math.max(...ys);
  const fill = S.tankK(t);
  const fy = botY + 14 - fill * (botY - topY + 28);   // same surface as level()
  const fx = S.geo.float.x;

  g.at({ id: "handle" }, g => {
    g.line([P, end], { w: 14, color: S.col.handle });
    g.circle(P[0], P[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const n = 9;
    g.line([end, top], { w: 6, color: S.col.chain });
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      const x = end[0] + (top[0] - end[0]) * u;
      const y = end[1] + (top[1] - end[1]) * u;
      g.circle(x, y, 6, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.rect(fcx, fcy, S.geo.flap.w, S.geo.flap.h, { fill: S.col.flap, round: 6 });
  });

  g.at({ id: "tap" }, g => {
    g.rect(S.geo.tap.x, S.geo.tap.y + 2, 60, 22, { fill: S.col.tap, round: 8 });
    g.rect(S.geo.tap.x, S.geo.tap.y + 24, 16, 14, { fill: S.col.tap });
  });

  g.at({ x: fx, y: fy, id: "float" }, g => {
    // float arm: from the ball up to the tap body (ball stays on the water surface)
    g.line([[0, 0], [S.geo.tap.x + 30 - fx, S.geo.tap.y + 12 - fy]], { w: 8, color: S.col.tap });
    g.circle(0, 0, S.geo.float.r, { fill: S.col.float });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.person;
  // Start well inside the frame and walk to the handle side, keeping the whole body within x 40 to 1040.
  const x = mix(760, 860, ease(t, 0.3, 2.6));
  const mood = t < 6.0 ? "calm" : t < 14.3 ? "worried" : "happy";
  // Arm rises toward the handle (940, 540) during line 2, then lets go.
  const reach = Math.max(0, Math.min(1, ease(t, 2.6, 3.4) - ease(t, 5.2, 5.9)));
  g.at({ id: "person" }, g => {
    man(g, {
      x: x,
      y: 1320,
      h: 720,
      shirt: S.col.person.shirt,
      skin: S.col.person.skin,
      hair: S.col.person.hair,
      style: "long",
      turn: -1,
      face: { mood: mood },
      do: [t < 6.0 ? point(reach, [940, 540]) : startle(t, 6.0)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
