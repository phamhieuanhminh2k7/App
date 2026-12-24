globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// All coordinates are picture coordinates (1080x1920, y down). State functions are S.name(t), written by the state role.
S.geo = {
  groundY: 1320,
  // Side view: person on the LEFT, toilet faces left, tank upper right, trap runs off to the right.
  // tank: OUTER box = the level() points (no inset in y): surface y = y1+14 - k*(y1-y0+28)
  tank: { x0: 500, y0: 640, x1: 900, y1: 930, wall: 12, fullK: 0.75, lowK: 0.1 },  // full surface y≈706, low ≈912
  // bowl: polygon, open at the top (edge first→last is the open rim: no outline there). Use as level() points.
  bowl: { pts: [[390,1010],[640,1010],[615,1140],[570,1200],[450,1200],[405,1115]], restK: 0.55 },  // rest surface y≈1094
  // flush: channel from the tank's outlet to the bowl (room draws it inside group "bowl";
  // water draws the rushing water in it inside group "bowlwater", only while flap is up and tank is draining)
  flush: { pts: [[610,930],[610,975],[585,1030]], w: 40 },
  // pipe: centre line, starts at the bowl, up over the bend, down into the ground.
  // S.pipeK = fraction of this line's LENGTH filled with water, from the bowl end; restK stops before the bend, ~0.65 is over the top
  pipe: { pts: [[585,1170],[650,1185],[710,1130],[760,1060],[820,1070],[850,1150],[850,1340]], w: 60, restK: 0.36 },
  // handle: pivot on tank's left wall. Outer knob goes DOWN when pushed, inner arm end goes UP.
  // a = S.handleTurn(t)*25 degrees; knob = [px - out*cos a, py + out*sin a]; armEnd = [px + in*cos a, py - in*sin a]
  handle: { pivot: [500,690], out: 65, in: 90, deg: 25 },
  // flap: hinge on the tank floor, plate reaches LEFT from hinge and covers the outlet when closed.
  // b = S.flapUp(t)*65 degrees; tip = [hx - len*cos b, hy - len*sin b]
  flap: { hinge: [660,922], len: 70, deg: 65, thick: 14 },
  // chain: from handle armEnd to flap tip (both formulas above); may sag when slack
  float: { x: 760, r: 36 },                 // centre y = S.floatY(t)
  // tap: metal body through the right wall; float arm runs from armPivot to [float.x, S.floatY(t)]
  tap: { wallX: 900, y: 655, spout: [860,672], armPivot: [872,650] },
  // tapflow: vertical stream at x = spout x, from spout down to the tank water surface (= S.floatY(t))
  person: { x: 270, y: 1320, h: 720 }       // y = feet; his hand meets the knob (formula above)
};
S.col = {
  bgTop: "#f6ead8", bgBottom: "#fbf5ea", ground: "#b98d62",
  line: "#2f3a4a",
  porcelain: "#ffffff",   // tank, bowl walls
  inside: "#eef2f5",      // empty inside of tank, bowl, pipe
  pipe: "#c9d1d8",
  water: "#3f9fe0",       // ALL water, nothing else
  metal: "#8d99a6",       // handle, tap, float arm
  chain: "#5b636e",
  flap: "#d9534a",
  float: "#f29a2e",
  shirt: "#5aa36f", hair: "#4a3326", skin: "#f1c29b",
  text: "#2f3a4a", plate: "#ffffff"
};
// Layer order, far to near: ground, tank/bowl/pipe, water, flap/chain/float/tap/handle, person, labels (drawTop).
// Labels stay above y 600 or clear of parts and person, and never below y 1370.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.tankK = t => 0.75 - 0.65 * ease(t, 6.0, 8.4) + 0.10 * ease(t, 14.3, 16.8) + 0.55 * ease(t, 17.2, 19.6);

S.bowlK = t => 0.45 + 0.50 * ease(t, 6.0, 8.4) - 0.95 * ease(t, 11.8, 13.9) + 0.55 * ease(t, 15.0, 19.6);

S.pipeK = t => (0.36 + 0.44 * ease(t, 8.8, 11.4)) * (1 - ease(t, 12.4, 14.2)) + 0.36 * ease(t, 15.0, 19.6);

S.flapUp = t => ease(t, 3.0, 5.6) * (1 - ease(t, 13.6, 14.2));

S.handleTurn = t => ease(t, 3.0, 3.8) * (1 - ease(t, 5.0, 5.6));

S.tapOpen = t => ease(t, 14.0, 14.3) * (1 - ease(t, 19.2, 19.6));

S.floatY = t => S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo, C = S.col;

  g.fill([C.bgTop, C.bgBottom]);
  g.ground(G.groundY, C.ground, { hill: 0 });

  g.at({ id: "tank" }, g => {
    const T = G.tank;
    const w = T.wall;
    // empty inside of the tank
    g.rect((T.x0 + T.x1) / 2, (T.y0 + T.y1) / 2, T.x1 - T.x0, T.y1 - T.y0, { fill: C.inside, line: 0 });
    // open-top box: left wall, floor, right wall (no lid)
    g.line([[T.x0, T.y0], [T.x0, T.y1], [T.x1, T.y1], [T.x1, T.y0]], { w: w, color: C.line });
  });

  g.at({ id: "bowl" }, g => {
    const B = G.bowl.pts;
    // empty inside of the bowl
    g.shape(B, { fill: C.inside, line: 0 });
    // walls only; the open top (between the first and second point) has no outline
    g.line([B[0], B[5], B[4], B[3], B[2], B[1]], { w: 10, color: C.line });
    // the flush channel from the tank outlet into the bowl
    g.line(G.flush.pts, { w: G.flush.w + 10, color: C.line });
    g.line(G.flush.pts, { w: G.flush.w, color: C.inside });
  });

  g.at({ id: "pipe" }, g => {
    const P = G.pipe;
    // outline, pipe wall, then empty inside
    g.line(P.pts, { w: P.w + 12, color: C.line });
    g.line(P.pts, { w: P.w, color: C.pipe });
    g.line(P.pts, { w: P.w - 12, color: C.inside });
  });
}

function drawTop(g, t) {
  const C = S.col;
  g.text("tank", 700, 590, { size: 56, color: C.text, plate: C.plate });
  g.text("bowl", 470, 1270, { size: 56, color: C.text, plate: C.plate });
  g.text("pipe", 960, 1150, { size: 56, color: C.text, plate: C.plate });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;
  const tank = G.tank;
  const bowl = G.bowl;
  const P = G.pipe;
  const flush = G.flush;

  // ---- TANK WATER ----
  g.at({ id: "tankwater" }, g => {
    level(g, [[tank.x0 + tank.wall, tank.y0 + tank.wall], [tank.x1 - tank.wall, tank.y0 + tank.wall], [tank.x1 - tank.wall, tank.y1 - tank.wall], [tank.x0 + tank.wall, tank.y1 - tank.wall]], { k: S.tankK(t), color: S.col.water });
  });

  // ---- BOWL WATER ----
  g.at({ id: "bowlwater" }, g => {
    level(g, bowl.pts, { k: S.bowlK(t), color: S.col.water });
    // rushing water in the flush channel while flap is up and tank is draining
    const draining = S.flapUp(t) > 0.5 && t > 5.0 && t < 13.9 && S.tankK(t) > tank.lowK + 0.01;
    if (draining) {
      const k = S.flapUp(t);
      g.line(flush.pts, { w: flush.w, color: S.col.water, soft: true, draw: k });
    }
  });

  // ---- PIPE WATER ----
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    pipe(g, P.pts, { w: P.w, full: k, moved: 0, color: S.col.water });
  });

  // ---- TAP STREAM ----
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t < 19.9) {
      const sx = G.tap.spout[0];
      const topY = G.tap.spout[1];
      const botY = S.floatY(t);
      const k = S.tapOpen(t);
      if (k > 0.01) {
        g.line([[sx, topY], [sx, botY]], { w: 14, color: S.col.water, soft: true, draw: k });
      }
    }
  });
}

function drawTop(g, t) {}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo, C = S.col;
  const rad = d => d * Math.PI / 180;

  // handle: knob goes down and armEnd goes up when pushed
  const hp = G.handle.pivot;
  const a = rad(S.handleTurn(t) * G.handle.deg);
  const knob = [hp[0] - G.handle.out * Math.cos(a), hp[1] + G.handle.out * Math.sin(a)];
  const armEnd = [hp[0] + G.handle.in * Math.cos(a), hp[1] - G.handle.in * Math.sin(a)];

  // flap: hinge on the tank floor, tip swings up when the flap opens
  const hinge = G.flap.hinge;
  const b = rad(S.flapUp(t) * G.flap.deg);
  const tip = [hinge[0] - G.flap.len * Math.cos(b), hinge[1] - G.flap.len * Math.sin(b)];

  // chain: fixed length, hangs in a slight curve when slack
  const CHAIN_L = 250;
  const dx = tip[0] - armEnd[0], dy = tip[1] - armEnd[1];
  const d = Math.hypot(dx, dy);
  const slack = Math.max(0, CHAIN_L - d);
  const sag = Math.sqrt(3 * d * slack / 8);
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const s = i / 8;
    const x = armEnd[0] + dx * s;
    const y = armEnd[1] + dy * s + 4 * sag * s * (1 - s);
    chainPts.push([x, y]);
  }

  // float: rides on the tank water surface
  const fy = S.floatY(t);

  // tap arm: from its pivot down to the float
  const ap = G.tap.armPivot;

  // fixed invisible frame so the tap group keeps the same size all the time.
  // Frame spans the full tap extent (spout, body, knob) so its bounds never change.
  const FRAME = [[740, 620], [980, 620], [980, 940], [740, 940]];

  g.at({ id: "flap" }, g => {
    g.line([hinge, tip], { w: G.flap.thick, color: C.flap, soft: false });
    g.circle(hinge[0], hinge[1], 8, { fill: C.metal });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 7, color: C.chain, soft: false });
  });

  g.at({ id: "float" }, g => {
    g.circle(G.float.x, fy, G.float.r, { fill: C.float, line: 0 });
  });

  g.at({ id: "tap" }, g => {
    g.shape(FRAME, { fill: null, line: 0 });
    g.line([ap, [G.float.x, fy]], { w: 10, color: C.metal, soft: false });
    g.line([[960, 655], [G.tap.wallX, G.tap.y], G.tap.spout], { w: 16, color: C.metal, soft: true });
    g.circle(966, 655, 14, { fill: C.metal, line: 0 });
  });

  g.at({ id: "handle" }, g => {
    g.line([knob, hp, armEnd], { w: 16, color: C.metal, soft: true });
    g.circle(hp[0], hp[1], 12, { fill: C.metal, line: 0 });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const x = 270 - 60 * (1 - ease(t, 0.3, 2.6));
  man(g, {
    id: "person",
    x: x,
    y: 1320,
    h: 720,
    shirt: "#5aa36f",
    hair: "#4a3326",
    skin: "#f1c29b",
    face: { mood: ["calm", "happy", ease(t, 14.0, 16.0)] },
    do: [push(S.handleTurn(t), t)]
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
