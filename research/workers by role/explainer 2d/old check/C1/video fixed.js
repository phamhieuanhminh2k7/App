globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Coordinates are picture pixels, y DOWN. Side view: tank on top, bowl under it, trap behind (left of) the bowl, person on the right.
// Draw order, far to near: room (tank, pipe, bowl) -> water -> mechanism -> actor -> labels (room's drawTop).
// Tank, bowl and pipe insides are pale (S.col.inside); water goes on top of them, so room draws nothing opaque after the water except outlines in drawTop if wanted.
S.geo = {
  groundY: 1330,
  tank: { x0: 170, y0: 500, x1: 650, y1: 840 },            // inside of the open box (no lid); floor is y1
  tankPts: [[170, 500], [650, 500], [650, 840], [170, 840]], // use for level(g, tankPts, { k: S.tankK(t) })
  // water surface y (level() formula): y1 + 14 - k * (y1 - y0 + 28) = 854 - k * 368
  tankFull: 0.5, tankLow: 0.18,                            // k values: surface 670 and 788
  bowl: [[390, 1000], [720, 1000], [700, 1110], [640, 1200], [540, 1230], [440, 1220], [400, 1150]], // open top edge y 1000
  bowlRest: 0.45, bowlHigh: 0.75, bowlLow: 0.08,           // k for level(g, bowl, ...); rest surface about y 1128
  // flush channel from the tank outlet (under the flap) into the bowl: room draws it inside group "bowl",
  // water draws its falling water inside group "bowlwater" while the flap is open and the tank is draining
  down: { pts: [[520, 840], [520, 940], [555, 1020]], w: 46 },
  // bent pipe (trap), centre line from the BOWL end to the drain at the floor; top of the bend is [270,1075]
  pipe: { pts: [[430, 1180], [370, 1180], [320, 1100], [270, 1075], [225, 1110], [215, 1220], [215, 1330]], w: 62 },
  // S.pipeK = fraction of this line's LENGTH filled, from the bowl end: draw with g.line(pts, { w: w - 14, draw: k })
  pipeRest: 0.25, pipeTop: 0.43,                           // rest water; k at the top of the bend
  handle: { pivot: [650, 535], inLen: 95, outLen: 70, maxDeg: 28 }, // pivot on the tank's right wall; positive turn = outer end goes DOWN
  flap: { hinge: [485, 838], len: 70, maxDeg: 75 },        // closed: lies flat on the floor to the RIGHT of the hinge, over the outlet
  float: { x: 330, r: 45 },                                // centre y = S.floatY(t)
  tap: { at: [170, 520], outlet: [225, 520], armPivot: [215, 505] }, // tap on the left wall; arm: armPivot -> float centre; stream: outlet straight down to the water surface
  person: { x: 870, y: 1330, h: 850, turn: -1 },           // feet on the ground, looks left at the toilet
  // label text anchor [x, y] and the point it names [x, y]; only these six at most
  labels: {
    tank:  { at: [300, 440],  to: [300, 500] },
    float: { at: [130, 930],  to: [320, 710] },
    flap:  { at: [330, 930],  to: [495, 830] },
    bowl:  { at: [650, 1285], to: [610, 1190] },
    pipe:  { at: [130, 1000], to: [255, 1077], text: "bent pipe" }
  }
};
// inner end of the handle's arm: the chain's TOP end (turn = S.handleTurn(t))
S.armEnd = turn => {
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] - h.inLen * Math.cos(a), h.pivot[1] - h.inLen * Math.sin(a)];
};
// outer end of the handle, outside the tank: the person's hand goes exactly here
S.pushPoint = turn => {
  const h = S.geo.handle, a = turn * h.maxDeg * Math.PI / 180;
  return [h.pivot[0] + h.outLen * Math.cos(a), h.pivot[1] + h.outLen * Math.sin(a)];
};
// free end of the flap: the chain's BOTTOM end (up = S.flapUp(t))
S.flapTip = up => {
  const f = S.geo.flap, a = up * f.maxDeg * Math.PI / 180;
  return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)];
};
S.col = {
  water: "#4aa8ea",                                        // ALL water, nothing else
  wall: ["#f6ecd9", "#efe0c4"], ground: "#b98a62",
  china: "#ffffff", inside: "#eef3f5", line: "#34404a",
  metal: "#9aa6b0", chain: "#5d6770", flap: "#d9534a", float: "#f2a33a",
  shirt: "#5aa36f", label: "#22303a", plate: "#ffffff"
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
const sm = (t, a, b) => {
  if (t <= a) return 0;
  if (t >= b) return 1;
  const u = (t - a) / (b - a);
  return u * u * (3 - 2 * u);
};

S.tankK = t => {
  const span = S.geo.tankFull - S.geo.tankLow;
  return S.geo.tankFull - span * sm(t, 6.0, 8.4) + span * sm(t, 17.2, 19.6);
};

S.bowlK = t => {
  const rest = S.geo.bowlRest, high = S.geo.bowlHigh, low = S.geo.bowlLow;
  return rest + (high - rest) * sm(t, 6.0, 8.4) - (high - low) * sm(t, 11.8, 13.9);
};

S.pipeK = t => {
  return S.geo.pipeRest + 0.45 * sm(t, 8.8, 11.4) - 0.6 * sm(t, 11.8, 13.9);
};

S.flapUp = t => sm(t, 3.4, 4.6) - sm(t, 13.9, 14.5);

S.handleTurn = t => sm(t, 3.0, 3.8) - sm(t, 5.2, 5.8);

S.tapOpen = t => sm(t, 14.0, 14.3) - sm(t, 19.2, 19.6);

S.floatY = t => {
  const g = S.geo.tank;
  return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;

  g.ground(G.groundY, S.col.ground, { hill: 0 });

  g.at({ id: "tank" }, g => {
    g.shape(G.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[170, 500], [170, 840], [650, 840], [650, 500]], { w: 12, color: S.col.line });
  });

  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.pts, { w: G.pipe.w + 12, color: S.col.line });
    g.line(G.pipe.pts, { w: G.pipe.w - 12, color: S.col.inside });
  });

  g.at({ id: "bowl" }, g => {
    g.line(G.down.pts, { w: G.down.w, color: S.col.inside });
    g.shape(G.bowl, { fill: S.col.inside, line: 0 });
    g.line([...G.bowl, G.bowl[0]], { w: 12, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("tank", [300, 500], [0, -60]);
  g.label("float", [320, 600], [-190, 330]);
  g.label("flap", [495, 830], [-165, 100]);
  g.label("bowl", [610, 1190], [40, 95]);
  g.label("bent pipe", [255, 1077], [-145, 43]);
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const W = S.col.water;
  const G = S.geo;

  // local smoothstep, so this file does not depend on the state file's names
  const wsm = (x, a, b) => {
    if (x <= a) return 0;
    if (x >= b) return 1;
    const u = (x - a) / (b - a);
    return u * u * (3 - 2 * u);
  };

  // tank water level: falls 6.0-8.4 s, rises 17.2-19.6 s
  const span = G.tankFull - G.tankLow;
  const tk = G.tankFull - span * wsm(t, 6.0, 8.4) + span * wsm(t, 17.2, 19.6);

  // bowl water level: rises 6.0-8.4 s, drains 11.8-13.9 s
  const bRest = G.bowlRest, bHigh = G.bowlHigh, bLow = G.bowlLow;
  const bk = bRest + (bHigh - bRest) * wsm(t, 6.0, 8.4) - (bHigh - bLow) * wsm(t, 11.8, 13.9);

  // pipe water: climbs over the bend 8.8-11.4 s, pulled away 11.8-13.9 s
  const pk = G.pipeRest + 0.45 * wsm(t, 8.8, 11.4) - 0.6 * wsm(t, 11.8, 13.9);

  g.at({ id: "tankwater" }, g => {
    level(g, G.tankPts, { k: tk, color: W });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, G.bowl, { k: bk, color: W });
    // falling water from the tank outlet while the flush runs
    const falling = wsm(t, 5.9, 6.1) - wsm(t, 8.4, 8.6);
    if (falling > 0.001) {
      g.line(G.down.pts, { w: G.down.w - 10, color: W, line: 0, draw: falling });
    }
  });

  g.at({ id: "pipewater" }, g => {
    if (pk > 0.001) {
      g.line(G.pipe.pts, { w: G.pipe.w - 14, color: W, line: 0, draw: pk });
    }
  });

  // tap stream: visible only from 14.3 to 19.6 s
  if (t >= 14.3 && t < 19.6) {
    const open = wsm(t, 14.0, 14.3) - wsm(t, 19.2, 19.6);
    if (open > 0.001) {
      const yEnd = G.tank.y1 + 14 - tk * (G.tank.y1 - G.tank.y0 + 28);
      g.at({ id: "tapflow" }, g => {
        g.line([G.tap.outlet, [G.tap.outlet[0], yEnd]], { w: 14, color: W, line: 0, draw: open });
      });
    }
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
// Float position: the float rides on the tank water surface, so its centre is
// S.floatY(t) - r. Before the flush (line 1) the tank is full and the float
// is high (centre about y 625). During line 6 (14.3-16.8 s) the tank is low,
// so the float sits lower (centre about y 743). In line 6 the float also sinks
// a little further as the tap starts to fill, so it visibly drops during the line.
function draw(g, t) {
  const H = S.geo.handle;
  const TAP = S.geo.tap;
  const FL = S.geo.flap;
  const FLT = S.geo.float;
  const turn = S.handleTurn(t);
  const top = S.armEnd(turn);
  const bot = S.flapTip(S.flapUp(t));
  const sink = 14 * sm(t, 14.3, 15.2) - 14 * sm(t, 19.0, 19.8);
  const fy = S.floatY(t) - FLT.r + sink;

  g.at({ id: "tap" }, g => {
    g.rect(197, 519, 56, 24, { fill: S.col.metal, round: 8 });
    g.circle(TAP.armPivot[0], TAP.armPivot[1], 8, { fill: S.col.metal });
  });

  g.at({ id: "float" }, g => {
    g.line([TAP.armPivot, [FLT.x, fy]], { w: 10, color: S.col.metal });
    g.circle(FLT.x, fy, FLT.r, { fill: S.col.float });
  });

  g.at({ id: "handle" }, g => {
    g.line([top, H.pivot, S.pushPoint(turn)], { w: 16, color: S.col.metal });
    g.circle(H.pivot[0], H.pivot[1], 12, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line([top, bot], { w: 5, color: S.col.chain });
    for (let i = 0; i <= 8; i++) {
      const k = i / 8;
      g.circle(top[0] + (bot[0] - top[0]) * k, top[1] + (bot[1] - top[1]) * k, 8, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.line([FL.hinge, bot], { w: 20, color: S.col.flap });
    g.circle(FL.hinge[0], FL.hinge[1], 9, { fill: S.col.metal });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const ramp = (t, a, b) => {
    if (t <= a) return 0;
    if (t >= b) return 1;
    const u = (t - a) / (b - a);
    return u * u * (3 - 2 * u);
  };
  const P = S.geo.person;
  const hand = S.pushPoint(S.handleTurn(t));
  // Start at P.x (870) so the body stays inside x 40..1040; step 50 px toward the toilet during line 1.
  const walk = -50 * ramp(t, 0.3, 2.6);
  const pushK = ramp(t, 2.8, 3.2) - ramp(t, 5.4, 5.9);
  g.at({ id: "person" }, g => {
    man(g, {
      x: P.x + walk,
      y: P.y,
      h: P.h,
      turn: P.turn,
      shirt: S.col.shirt,
      hair: "#3b2a20",
      skin: "#f1c9a5",
      style: "short",
      face: { mood: ["calm", "happy", ramp(t, 11.8, 12.6)] },
      do: [point(pushK, hand)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
