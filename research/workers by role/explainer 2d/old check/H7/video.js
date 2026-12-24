globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Shared sheet: geometry and state. Only assigns to S.
// Coordinates: x right, y DOWN. Everything sits above y 1370.

S.geo = {
  ground: { y: 1340 },
  // Tank: open box, floor at y1. Water surface uses the same top/bottom as level().
  tank: { x0: 330, y0: 170, x1: 700, y1: 470 },
  // Bowl: outline with rim at top 560 and floor at bottom 1060.
  bowl: [[330, 560], [370, 1000], [460, 1060], [600, 1060], [690, 1000], [730, 560]],
  // Bent pipe (trap): starts inside the bowl, width 70.
  pipe: { w: 70, points: [[560, 1030], [560, 1150], [640, 1200], [740, 1200], [800, 1140], [800, 1000]] },
  // Handle: pivot on the tank wall, arm end outside.
  handle: { pivot: [700, 440], end: [800, 440] },
  // Chain: top on the handle arm, bottom on the top edge of the flap.
  chain: { top: [712, 440], bottom: [520, 450] },
  // Flap: closed, it sits on the tank floor (floor y 470, flap bottom 470).
  flap: { x: 520, y: 460, w: 120, h: 20 },
  // Float: ball, its middle is placed on the water surface by floatY.
  float: { x: 640, r: 26 },
  // Tap: at the inner top of the tank's left wall. Tap flow starts here.
  tap: { x: 360, y: 190 },
  // Person: stands beside the toilet on the right, feet on the ground.
  person: { x: 900, feet: 1340 },
};

S.col = {
  water: "#2f9fe0",          // one blue for all water
  tank: "#dfe7ee",
  bowl: "#f4f7f9",
  pipe: "#b9c2c9",
  handle: "#5c6670",
  chain: "#8a949c",
  flap: "#e05a4f",
  float: "#f2c94c",
  tap: "#b8c0c6",
  ground: "#7cc36a",
  shirt: "#e8604c",
};

// State functions. Each takes the video second t. Every value is smooth.
// Tank: full (0.85) at rest, drains to 0.15 during line 3, refills during line 6-7.
S.tankK = t => 0.85 - 0.7 * ease(t, 6.0, 8.4) + 0.7 * ease(t, 14.0, 19.2);

// Bowl: rest 0.8, rises while the tank drains, is emptied through the pipe, refills at the end.
S.bowlK = t => 0.8 + 0.15 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9) + 0.8 * ease(t, 15.5, 19.5);

// Pipe: fills and goes over the top, then empties as the bowl is pulled away.
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.0, 13.9));

// Flap: goes up with the chain during line 2, closes again in line 6.
S.flapUp = t => ease(t, 3.6, 4.4) - ease(t, 14.3, 15.2);

// Handle: pushed during line 2, returns to rest after the flush.
S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 5.8, 6.4);

// Tap: open from 14.0 until it closes at 19.0-19.5.
S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

// Float: the y of the tank water surface, computed exactly as level() does it.
// level() surface y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// State functions: each takes the video second t and returns a smooth value.

// Tank: nearly full (0.95) at rest, drains to 0.05 exactly over line 3 (6.0-8.4),
// stays low while the float is down and the tap is open, refills exactly over line 7 (17.2-19.6).
S.tankK = t => 0.95 - 0.9 * ease(t, 6.0, 8.4) + 0.85 * ease(t, 17.2, 19.6);

// Bowl: rest 0.5, rises to full (1.0) exactly over line 3 (6.0-8.4),
// is emptied through the pipe exactly over line 5 (11.8-13.9), refills at the end.
S.bowlK = t => 0.5 + 0.5 * ease(t, 6.0, 8.4) - 0.98 * ease(t, 11.8, 13.9) + 0.95 * ease(t, 15.5, 19.5);

// Pipe: fills and climbs over the top exactly over line 4 (8.8-11.4), then empties as the bowl is pulled away.
S.pipeK = t => ease(t, 8.8, 11.4) * (1 - ease(t, 12.0, 13.9));

// Flap: goes up with the chain during line 2, closes again in line 6.
S.flapUp = t => ease(t, 3.6, 4.4) - ease(t, 14.3, 15.2);

// Handle: pushed during line 2, returns to rest after the flush.
S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 5.8, 6.4);

// Tap: open from 14.0 until it closes at 19.0-19.5.
S.tapOpen = t => ease(t, 14.0, 14.4) * (1 - ease(t, 19.0, 19.5));

// Float: the y of the tank water surface, computed exactly as level() does it.
// level() surface y = bottom + 14 - k * (bottom - top + 28), with top = y0 and bottom = y1.
S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  g.fill(["#8cc6ea", "#dff0f7"]);
  g.ground(S.geo.ground.y, S.col.ground, { hill: 30 });

  g.at({ id: "tank" }, g => {
    g.line([[330, 170], [330, 470], [700, 470], [700, 170]], { w: 18, color: S.col.tank });
  });

  g.at({ id: "bowl" }, g => {
    g.line(S.geo.bowl, { w: 18, color: S.col.bowl });
  });

  g.at({ id: "pipe" }, g => {
    pipe(g, S.geo.pipe.points, { w: S.geo.pipe.w, full: 0, color: S.col.pipe });
  });
}

function drawTop(g, t) {
  g.label("Tank", [330, 300], [-180, 0]);
  g.label("Bowl", [730, 780], [190, 0]);
  g.label("Trap pipe", [800, 1100], [150, 0]);
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  // Tank water: the tank is an open box, so its glass shape follows the tank walls.
  const tankShape = [[330, 170], [330, 470], [700, 470], [700, 170]];
  g.at({ id: "tankwater" }, g => {
    level(g, tankShape, { k: S.tankK(t), color: S.col.water });
  });

  // Bowl water: fills the bowl outline, drains through the pipe.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  // Pipe water: starts inside the bowl, climbs the trap, empties as it is pulled away.
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.points, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });

  // Tap flow: timing comes from S.tapOpen; the colour matches the tank water as it is shown.
  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0.01) {
    const shownWater = tint(S.col.water, "#ffffff", 0.4);
    g.at({ id: "tapflow" }, g => {
      const top = [S.geo.tap.x, S.geo.tap.y + 10];
      const bottom = [S.geo.tap.x, S.floatY(t) + 6];
      stream(g, [top, bottom], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9 * open, { fill: shownWater, line: 0 })
      });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const T = S.geo.tank, B = S.geo.bowl, H = S.geo.handle, C = S.geo.chain, F = S.geo.flap, FL = S.geo.float, TP = S.geo.tap;
  const handleA = S.handleTurn(t) * -28;
  const endX = H.end[0], endY = H.end[1];
  const pv = H.pivot;
  const rot = (x, y, a) => {
    const r = a * Math.PI / 180, dx = x - pv[0], dy = y - pv[1];
    return [pv[0] + dx * Math.cos(r) - dy * Math.sin(r), pv[1] + dx * Math.sin(r) + dy * Math.cos(r)];
  };
  const armEnd = rot(endX, endY, handleA);
  const flapK = S.flapUp(t);
  const flapY = F.y - flapK * 60;
  const flapX = F.x;
  const surfaceY = S.floatY(t);
  const floatCY = surfaceY - FL.r;
  const tapK = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([pv, armEnd], { w: 22, color: S.col.handle, line: 0 });
    g.circle(pv[0], pv[1], 16, { fill: S.col.handle });
  });

  const chainTop = armEnd;
  const chainBot = [flapX, flapY - F.h / 2];
  g.at({ id: "chain" }, g => {
    g.line([chainTop, chainBot], { w: 6, color: S.col.chain, line: 0 });
  });

  g.at({ id: "flap" }, g => {
    g.rect(flapX, flapY, F.w, F.h, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.circle(FL.x, floatCY, FL.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(TP.x, TP.y, 60, 22, { fill: S.col.tap, round: 6 });
    g.rect(TP.x + 30, TP.y + 14, 14, 28, { fill: S.col.tap, round: 4 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const reach = ease(t, 2.6, 3.2) - ease(t, 5.8, 6.4);
  const mood = t < 6.4 ? "calm" : t < 17.2 ? "happy" : "proud";
  const pushing = t >= 2.6 && t < 6.4;

  g.at({ id: "person" }, g => {
    man(g, {
      x: 820,
      y: 1340,
      h: 900,
      shirt: S.col.shirt,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "long",
      face: { mood: mood, blink: !pushing },
      do: [
        t < 6.4 ? leanBy(reach, -14) : cheer(ease(t, 17.2, 18.0), t),
        t < 6.4 ? point(reach, [800, 440]) : cheer(ease(t, 17.2, 18.0), t)
      ]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
