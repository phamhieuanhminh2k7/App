globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// LAYOUT: side view. Person on the left, toilet on the right. All coordinates are the picture's own (use g.at({id}) with no x, y, or subtract).
// Draw order: room, water, mechanism, actor, then labels (drawTop). Room fills are behind the water, so the water stays visible.
S.col = {
  wall: "#f3ead9", floor: "#b9916b", china: "#ffffff", inside: "#eef3f6", line: "#3d4a57",
  water: "#4aa8ea",            // the ONE blue: tank, bowl, pipe, pour, tap stream. No other part uses blue.
  metal: "#9aa6b2", chain: "#5f6872", flap: "#d9534a", float: "#f29a2e",
  shirt: "#5fae6b", pants: "#4a4e69", skin: "#f1c27d", hair: "#4a2f22",
  text: "#24303c", plate: "#ffffff"
};
S.geo = {
  groundY: 1320,
  tank: { x0: 470, y0: 560, x1: 960, y1: 860 },
  tankPts: [[470,560],[960,560],[960,860],[470,860]],   // use for level(); open top; wall stroke 12
  outlet: { x0: 600, x1: 700, y: 860 },                 // gap in the tank floor, under the flap
  neck: { x0: 610, x1: 690, y0: 860, y1: 940 },         // short channel tank->bowl; room draws it inside the "bowl" group
  // level() on bowlPts: surfaceY = 1134 - k*208. Rest k 0.6 (y 1010), highest 0.9, emptied 0.12
  bowlPts: [[480,940],[760,940],[750,1030],[715,1095],[640,1120],[560,1100],[505,1035]],
  // trap: starts inside the bowl, up over the bend (top near x 890, y 980), then down into the floor
  pipePts: [[700,1080],[780,1095],[830,1040],[870,980],[920,990],[940,1080],[940,1320]],
  pipeW: 70, pipeWaterW: 50,   // straight segments (no soft). pipeK = fraction of this line's length filled from its start
  pipeRestK: 0.25,             // standing water at rest; k about 0.6 is over the bend; 1 = full
  // handle: one rigid lever through the left tank wall. turn 1: outer end goes DOWN, inner end goes UP (25 degrees)
  handlePivot: [470,640],
  handleEnd: [390,640],        // outer end at rest; the person's hand goes here (follow it down when pushed)
  armEnd: [610,640],           // inner end at rest; pushed: [597,581]. Chain top = this end, rotated
  // flap: hinge at right, closed lies on the floor over the outlet; up = free end rotates 70 degrees up about hinge
  flap: { hinge: [705,854], len: 110, thick: 16, maxDeg: 70 },
  chainAtFlap: 100,            // chain bottom = point this far from hinge along the flap (closed: [605,854])
  float: { x: 790, r: 38 },    // y = S.floatY(t) = water surface
  // tankK: full 0.75 (surface y 628), low 0.18 (y 815). surfaceY = 874 - tankK*328
  tap: { x: 960, y: 590, spout: [915,612], pivot: [915,590] },  // fixed to right wall; float arm runs pivot -> float middle
  flowW: 22,                   // tapflow: from spout straight down to the tank surface
  // pour: while the flap is up and the tank drains, water role draws a stream through the neck to the bowl surface, inside "bowlwater"
  pourX: 650, pourW: 56,
  person: { x: 230, y: 1320, h: 860, turn: 0.8 },  // stays left of x 450 (except the reaching hand)
  labels: {                    // suggested text centres, clear of the parts
    tank: [715,505], flap: [360,800], float: [780,450], tap: [970,505], bowl: [420,1180], pipe: [820,1220]
  }
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// STATE: what happens when. Each function takes the second t.

S.tankK = function (t) {
  // full 0.75 until 6.0; drains to 0.18 by 13.6; refills to 0.75 by 18.6
  return 0.75 - 0.57 * ease(t, 6.0, 13.6) + 0.57 * ease(t, 14.3, 18.6);
};

S.bowlK = function (t) {
  // rest 0.6; rises to 0.9 by 8.4; emptied to 0.12 by 13.9; back to 0.6 by 19.6
  return 0.6 + 0.3 * ease(t, 6.0, 8.4) - 0.78 * ease(t, 11.8, 13.9) + 0.48 * ease(t, 17.6, 19.6);
};

S.pipeK = function (t) {
  // rest 0.25; fills to 0.9 by 11.0 (over the bend); pulled down to 0.25 by 13.9
  return 0.25 + 0.65 * ease(t, 8.8, 11.0) - 0.65 * ease(t, 11.8, 13.9);
};

S.flapUp = function (t) {
  // closed 0; lifts 3.6 to 4.4; stays up while draining; closed again 14.2 to 15.4
  return ease(t, 3.6, 4.4) - ease(t, 14.2, 15.4);
};

S.handleTurn = function (t) {
  // rest 0; pushed 3.0 to 3.6; held until 5.6; released by 6.4
  return ease(t, 3.0, 3.6) - ease(t, 5.6, 6.4);
};

S.tapOpen = function (t) {
  // closed until 14.2; open by 14.6; closes 18.4 to 18.8 when the float reaches full
  return ease(t, 14.2, 14.6) - ease(t, 18.4, 18.8);
};

S.floatY = function (t) {
  // y of the tank water surface, same as level() computes it for S.geo.tankPts
  const ys = S.geo.tankPts.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
ROLE_ERRORS["room"] = "does not parse: Unexpected end of input";
try { (() => {
function draw(g, t) {
  const W = S.col.water;
  const G = S.geo;

  // surface y of a level() shape, same formula as level() uses
  function surf(pts, k) {
    const ys = pts.map(p => p[1]);
    const top = Math.min(...ys);
    const bot = Math.max(...ys);
    return bot + 14 - k * (bot - top + 28);
  }

  // tank water: drains 6.0-13.6, refills 14.3-18.6
  g.at({ id: "tankwater" }, g => {
    level(g, G.tankPts, { k: S.tankK(t), color: W });
  });

  // bowl water, plus the pour through the neck while the flap is up and the tank drains
  g.at({ id: "bowlwater" }, g => {
    const bk = S.bowlK(t);
    level(g, G.bowlPts, { k: bk, color: W });
    const pour = ease(t, 5.8, 6.2) * (1 - ease(t, 13.6, 14.0));
    if (pour > 0.02) {
      const sy = surf(G.bowlPts, bk);
      const top = G.outlet.y;
      const len = sy + 6 - top;
      if (len > 0) {
        g.rect(G.pourX, top + len / 2, G.pourW, len, { fill: W, line: 0, round: 0 });
      }
    }
  });

  // pipe (trap) water: fills from the bowl end over the bend, pulled away 11.8-13.9
  g.at({ id: "pipewater" }, g => {
    pipe(g, G.pipePts, { w: G.pipeWaterW, full: S.pipeK(t), color: W });
  });

  // stream from the tap into the tank: only while the tap is open
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t <= 19.9 && S.tapOpen(t) > 0.02) {
      const y0 = G.tap.spout[1];
      const y1 = S.floatY(t);
      if (y1 > y0) {
        g.rect(G.tap.spout[0], (y0 + y1) / 2, G.flowW, y1 - y0, { fill: W, line: 0, round: 0 });
      }
    }
  });
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function rot(p, c, deg) {
  const a = deg * Math.PI / 180;
  const dx = p[0] - c[0], dy = p[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
}

function draw(g, t) {
  const P = S.geo.handlePivot;
  const hd = -25 * S.handleTurn(t);
  const outer = rot(S.geo.handleEnd, P, hd);
  const armTop = rot(S.geo.armEnd, P, hd);

  const H = S.geo.flap.hinge;
  const fd = 70 * S.flapUp(t);
  const free = rot([H[0] - S.geo.flap.len, H[1]], H, fd);
  const fb = rot([H[0] - S.geo.chainAtFlap, H[1]], H, fd);

  const fx = S.geo.float.x;
  const fy = S.floatY(t) - 12;
  const TP = S.geo.tap.pivot;

  g.at({ id: "handle" }, g => {
    g.line([outer, armTop], { w: 14, color: S.col.metal });
    g.circle(P[0], P[1], 14, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line([armTop, fb], { w: 10, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([H, free], { w: S.geo.flap.thick, color: S.col.flap });
    g.circle(H[0], H[1], 9, { fill: S.col.metal });
  });

  g.at({ id: "float" }, g => {
    g.line([TP, [fx, fy]], { w: 8, color: S.col.metal });
    g.circle(fx, fy, S.geo.float.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.line([[1000, 590], [930, 590], [S.geo.tap.spout[0], S.geo.tap.spout[1]]], { w: 22, color: S.col.metal });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const sh = bump(t, 0.3, 2.3);
  const ph = S.handleTurn(t);
  g.at({ id: "person" }, g => {
    man(g, {
      id: "pat", x: 230, y: 1320, h: 860, turn: 0.8,
      shirt: S.col.shirt, hair: S.col.hair, skin: S.col.skin,
      face: { mood: ["calm", "happy", ease(t, 17.2, 19.6)] },
      do: [shrug(sh), push(ph, t), nod(t, 17.2)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
