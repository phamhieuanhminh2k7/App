globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Cut-open side view. Wall side LEFT, person RIGHT. y is DOWN. All numbers are the picture's own coordinates.
S.geo = {
  groundY: 1330,  // floor; the person's feet and the drain stand on it
  // Tank: open-topped box, inner water space. Wall 12 px, drawn OUTSIDE these numbers.
  tank: { x0: 100, y0: 620, x1: 560, y1: 930 },
  tankPts: [[100, 620], [560, 620], [560, 930], [100, 930]],  // use these for level()
  outlet: { x0: 335, x1: 440, y: 930 },  // hole in the tank floor, covered by the closed flap
  // Short flush duct from outlet to bowl. room draws it empty; water draws its falling water inside group bowlwater while the flap is up.
  duct: { pts: [[388, 930], [388, 990], [430, 1045]], w: 64 },
  bowl: [[300, 1040], [640, 1040], [620, 1120], [560, 1190], [420, 1200], [340, 1180], [305, 1140]],  // open top: no line from point 0 to 1
  // Trap, centre line from the bowl (first point) over the crest (150,1050) to the drain.
  pipe: { pts: [[325, 1160], [260, 1180], [210, 1140], [185, 1070], [150, 1050], [115, 1075], [105, 1150], [105, 1330]], w: 60, crestK: 0.45 },  // draw with soft: true; water inside w - 12
  // Levels. tank and bowl k are level()'s k. pipe k is the fraction of the centre line filled from the bowl end.
  tankFull: 0.70, tankLow: 0.20,
  bowlRest: 0.65, bowlHigh: 0.92, bowlEmpty: 0.10,
  pipeRest: 0.20,
  // Handle: turns about pivot by +25*handleTurn degrees (canvas clockwise): outer end goes down, inner end goes up.
  handle: {
    pivot: [560, 660],
    outer: [632, 660],  // the person's hand presses here
    inner: [390, 660],  // at rest; the chain's top end, rotated with the handle
    deg: 25
  },
  // Flap: a plate from hinge, turned by -deg*flapUp degrees (free end goes up).
  flap: { hinge: [330, 926], len: 114, thick: 16, deg: 70, chainAt: 95 },  // chain's bottom end: chainAt px from hinge along the flap
  // chain: straight line from the rotated handle inner end to the rotated flap chainAt point
  float: { x: 232, r: 40 },  // ball centre = (x, S.floatY(t))
  floatArm: [146, 642],  // the arm goes from here to the ball centre
  tap: { x: 100, y: 642, mouth: [128, 668] },  // on the left tank wall, inside; water falls straight down from mouth to the tank surface
  person: { x: 850, y: 1330, h: 820, turn: -1 },  // faces left; hand reaches handle.outer (moving down with it)
  // Free space for labels: above y 580, and x 660..1040 only above y 500 (person below).
};
S.col = {
  sky: "#f3ead8", ground: "#b9926b", wall: "#e4d6bd",
  china: "#ffffff", chinaLine: "#3c4a5c", inside: "#e9f1f5",  // tank, bowl, pipe, duct
  water: "#3f9fe0",  // ALL water, tapflow too
  metal: "#9aa6b2", metalDark: "#56616d", chain: "#4d4d55",
  flap: "#d9534a", float: "#f2a33a",
  shirt: "#5aa66a", hair: "#4a2f22", skin: "#f1c29b",
  ink: "#26303d", plate: "#ffffff"
};
// Draw order, far to near: room background and empty tank/bowl/pipe, water, mechanism, person, labels (drawTop).

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// Stage timing for the flush. Every function takes a second t and returns a value on the sheet's scale.
// Motion uses ease() so each change starts and ends softly inside its narrator line.

S.tankK = t => {
  const D = S.geo.tankFull - S.geo.tankLow;
  // Tank drains during line 3 (6.0-8.4) and refills during line 7 (17.2-19.6).
  return S.geo.tankFull - D * ease(t, 6.0, 8.4) + D * ease(t, 17.2, 19.6);
};

S.bowlK = t => {
  const up = S.geo.bowlHigh - S.geo.bowlRest;
  const down = S.geo.bowlHigh - S.geo.bowlEmpty;
  // Bowl rises during line 3 (6.0-8.4), then empties during line 5 (11.8-13.9).
  return S.geo.bowlRest + up * ease(t, 6.0, 8.4) - down * ease(t, 11.8, 13.9);
};

S.pipeK = t => {
  const rise = 1 - S.geo.pipeRest;
  // Pipe fills from the bowl end during line 4 (8.8-11.4), passing over the crest,
  // then empties as the water is sucked away during line 5 (11.8-13.9).
  return S.geo.pipeRest + rise * ease(t, 8.8, 11.4) - rise * ease(t, 12.0, 13.9);
};

S.flapUp = t => ease(t, 3.2, 3.9) - ease(t, 14.2, 15.0);

S.handleTurn = t => ease(t, 3.0, 3.6) - ease(t, 14.0, 14.8);

S.tapOpen = t => ease(t, 14.0, 14.4) - ease(t, 19.0, 19.5);

S.floatY = t => {
  const P = S.geo.tankPts;
  const top = Math.min(...P.map(p => p[1]));
  const bottom = Math.max(...P.map(p => p[1]));
  return bottom + 14 - S.tankK(t) * (bottom - top + 28);
};

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;

  // Background, wall and ground, painted first.
  g.fill([S.col.sky, S.col.wall]);
  g.ground(G.groundY, S.col.ground);

  // Tank: empty open-topped box with a floor.
  g.at({ id: "tank" }, g => {
    g.shape(G.tankPts, { fill: S.col.inside, line: 0 });
    g.line([[100, 620], [100, 930], [560, 930], [560, 620]], { w: 12, color: S.col.chinaLine });
  });

  // Bowl and short flush duct: empty, outlined, open at the top (no rim line from point 0 to 1).
  g.at({ id: "bowl" }, g => {
    g.shape(G.bowl, { fill: S.col.inside, line: 0 });
    g.line([[640, 1040], [620, 1120], [560, 1190], [420, 1200], [340, 1180], [305, 1140], [300, 1040]],
      { w: 12, color: S.col.chinaLine, soft: true });
    g.line(G.duct.pts, { w: G.duct.w + 12, color: S.col.chinaLine, soft: true });
    g.line(G.duct.pts, { w: G.duct.w, color: S.col.inside, soft: true });
  });

  // Trap (bent pipe): empty tube with an outline, water can stand inside it later.
  g.at({ id: "pipe" }, g => {
    g.line(G.pipe.pts, { w: G.pipe.w + 12, color: S.col.chinaLine, soft: true });
    g.line(G.pipe.pts, { w: G.pipe.w, color: S.col.inside, soft: true });
  });
}

function drawTop(g, t) {
  const a = ease(t, 0.5, 1.2);
  g.at({ a }, g => {
    g.text("water tank", 330, 560, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("handle", 620, 560, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("bowl", 470, 1262, { size: 60, color: S.col.ink, plate: S.col.plate });
    g.text("trap pipe", 240, 1275, { size: 60, color: S.col.ink, plate: S.col.plate });
  });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const W = S.col.water;

  // Tank water: rises and falls with the tank level state.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the falling stream in the flush duct while the tank pours.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: W });
    const a = ease(t, 5.6, 6.2) - ease(t, 8.2, 8.8);
    if (a > 0.01) {
      stream(g, S.geo.duct.pts, {
        n: 9,
        moved: t * 200,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: W, line: 0 })
      });
    }
  });

  // Pipe water: fills over the crest, then is pulled away.
  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.pts, { w: 48, full: S.pipeK(t), color: W });
  });

  // Tap stream: drawn only while the tap is open. Filled with the same level()
  // routine as the tank water, so it has exactly the same blue.
  if (S.tapOpen(t) > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const surf = 944 - S.tankK(t) * 338;
      level(g, [[123, 668], [133, 668], [133, surf], [123, surf]], { k: 1, color: W });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const G = S.geo;
  const C = S.col;
  const hT = S.handleTurn(t);
  const fU = S.flapUp(t);
  const deg2rad = d => d * Math.PI / 180;

  // Handle geometry: rotate outer/inner ends about pivot by +25*hT degrees
  const rot = (p, deg) => {
    const a = deg2rad(deg);
    const dx = p[0] - G.handle.pivot[0];
    const dy = p[1] - G.handle.pivot[1];
    return [
      G.handle.pivot[0] + dx * Math.cos(a) - dy * Math.sin(a),
      G.handle.pivot[1] + dx * Math.sin(a) + dy * Math.cos(a)
    ];
  };
  const handleDeg = G.handle.deg * hT;
  const innerNow = rot(G.handle.inner, handleDeg);
  const outerNow = rot(G.handle.outer, handleDeg);

  // Flap geometry: plate from hinge, turned by -deg*flapUp degrees (free end goes up)
  const fa = deg2rad(-G.flap.deg * fU);
  const hx = G.flap.hinge[0], hy = G.flap.hinge[1];
  const flapEnd = [hx + G.flap.len * Math.cos(fa), hy + G.flap.len * Math.sin(fa)];
  const chainPt = [hx + G.flap.chainAt * Math.cos(fa), hy + G.flap.chainAt * Math.sin(fa)];

  // Chain: straight line from handle inner end to flap chain point
  const chainPts = [innerNow, chainPt];

  // Float: ball centre rides on tank water surface
  const fx = G.float.x;
  const fy = S.floatY(t);

  // Tap open/closed
  const tapO = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([G.handle.pivot, outerNow], { w: 22, color: C.metalDark, soft: true });
    g.line([G.handle.pivot, innerNow], { w: 14, color: C.metal, soft: true });
    g.circle(G.handle.pivot[0], G.handle.pivot[1], 16, { fill: C.metalDark });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 8, color: C.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.shape([
      [hx, hy - G.flap.thick / 2],
      [flapEnd[0], flapEnd[1] - G.flap.thick / 2],
      [flapEnd[0], flapEnd[1] + G.flap.thick / 2],
      [hx, hy + G.flap.thick / 2]
    ], { fill: C.flap, soft: true });
  });

  g.at({ id: "float" }, g => {
    const arm = G.floatArm;
    g.line([arm, [fx, fy]], { w: 10, color: C.metalDark, soft: true });
    g.circle(fx, fy, G.float.r, { fill: C.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(G.tap.x - 10, G.tap.y - 14, 28, 28, { fill: C.metal, round: 6 });
    g.line([[G.tap.x + 18, G.tap.y], G.tap.mouth], { w: 12, color: C.metalDark, soft: true });
  });

  if (tapO > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const top = G.tank.y0 + 0;
      const surf = fy - G.float.r;
      const x = G.tap.mouth[0];
      const y0 = G.tap.mouth[1];
      const y1 = S.tankK ? (G.tank.y1 - (G.tank.y1 - G.tank.y0) * 0.0) : y0;
      g.line([[x, y0], [x, Math.max(y0 + 10, G.tank.y0 + 40)]], { w: 10 * tapO, color: C.water, soft: true, draw: tapO });
    });
  }
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.geo.person;
  const hk = S.handleTurn(t);
  const lean = ease(t, 0.3, 2.6);
  let mood = "calm";
  if (t >= 6.0 && t < 14.0) mood = "happy";
  if (t >= 14.0) mood = "proud";

  man(g, {
    id: "person",
    x: P.x,
    y: P.y,
    h: P.h,
    turn: P.turn,
    shirt: S.col.shirt,
    hair: S.col.hair,
    skin: S.col.skin,
    style: "long",
    face: { mood },
    do: [leanBy(lean, 6), push(hk, t)]
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
