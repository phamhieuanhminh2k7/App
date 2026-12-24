globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Picture px, y down. Cut-open side view: wall side LEFT, person RIGHT.
// Draw order, far to near: room, water, mechanism, actor.
S.geo = {
  groundY: 1330,
  // Tank INTERIOR, open box; floor = y1. Water is level(g, tankPts, {k: S.tankK(t)})
  tank: { x0: 100, y0: 560, x1: 520, y1: 880 },
  tankPts: [[100,560],[520,560],[520,880],[100,880]],
  wall: 16, // thickness of the tank, drawn OUTSIDE the interior
  // Short channel from the tank outlet (under the flap) down into the bowl
  chute: { points: [[265,880],[265,980]], w: 50 },
  // Bowl interior, open top. Water is level(g, bowl, {k: S.bowlK(t)}); k .45 = quiet rest (surface y 1098)
  bowl: [[230,970],[650,970],[620,1100],[530,1200],[290,1200],[250,1150]],
  // Trap centre line FROM the bowl over the bend to the drain; w = inner width.
  // pipeK = share of this line's length filled, counted from the first point (rest about .2, crest about .35, 1 = all)
  pipe: { points: [[295,1165],[240,1160],[215,1085],[180,1045],[140,1055],[125,1115],[125,1350]], w: 66 },
  // Handle: one straight lever through the pivot. a = S.handleTurn(t)*maxDeg
  // inner arm end = pivot + armLen*[-cos a, -sin a] (goes UP); outer knob = pivot + knobLen*[cos a, sin a] (goes DOWN)
  handle: { pivot: [500,620], armLen: 190, knobLen: 90, maxDeg: 20 },
  // Flap: a = S.flapUp(t)*maxDeg; free tip = hinge + len*[cos a, -sin a]. Closed it lies on the tank floor over the outlet
  flap: { hinge: [220,872], len: 90, maxDeg: 70, thick: 16 },
  // Chain: from the handle's inner arm end to the flap's free tip (both by the formulas above); sags when slack
  chain: { closedTop: [310,620], closedBottom: [310,872] },
  // Float centre = [x, S.floatY(t)] = the water surface. Surface y = y1 + 14 - k*(y1 - y0 + 28)
  // tankK: full .75 (y 633), lowest .16 (y 838)
  float: { x: 178, r: 36 },
  // Tap on the left tank wall; water leaves at mouth and falls straight to S.floatY(t). Float arm runs from pivot to float
  tap: { at: [100,585], mouth: [128,604], pivot: [112,580] },
  // Person faces left and pushes the knob (about [590,620]) down with a hand
  person: { x: 750, y: 1330, h: 800 },
  // Suggested label area: above the tank (y 150..500) and right of the bowl
};
S.col = {
  bgTop: "#f6ecd9", bgBottom: "#fbf5ea", floor: "#c9a27a",
  line: "#2b2d42",
  china: "#ffffff",        // tank, bowl, pipe walls
  inside: "#e7eef2",       // empty inside of tank, bowl, pipe, chute
  water: "#4aa8ea",        // ALL water, no other blue
  handle: "#b8c0c8", chain: "#6b7280", flap: "#e8604c", float: "#f2a93b",
  tap: "#8d99a6",          // tap and float arm
  shirt: "#5aa469", pants: "#4a4e69", hair: "#4a2f23", skin: "#f1c27d",
  labelText: "#2b2d42", labelPlate: "#ffffff"
};
// The water role also draws the fall from the outlet through the chute into the bowl, inside "bowlwater" (not "tapflow")

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// Tank: full .75 (y 633) -> lowest .16 (y 838) at 6.0-8.4, back up to full at 16.9-19.4
S.tankK = t =>
  0.75
  - 0.59 * ease(t, 6.0, 8.4)
  + 0.59 * ease(t, 16.9, 19.4);

// Bowl: rest .45, fills while the tank pours (6.0-8.4), sucked empty (11.8-13.9), refilled slowly after
S.bowlK = t =>
  0.45
  + 0.35 * ease(t, 6.0, 8.4)
  - 0.65 * ease(t, 11.8, 13.9)
  + 0.15 * ease(t, 13.9, 19.6);

// Pipe: rest .2; climbs and goes over the crest (8.8-11.4) to .55; pulled full (11.8-13.9); drains back to rest .2 (14-15)
S.pipeK = t =>
  0.2
  + 0.35 * ease(t, 8.8, 11.4)
  + 0.45 * ease(t, 11.8, 13.9)
  - 0.8 * ease(t, 14.0, 15.0);

S.tapOpen = t => ease(t, 14.0, 14.4) - ease(t, 18.6, 19.0);

S.flapUp = t => ease(t, 3.4, 4.4) - ease(t, 13.8, 14.8);

S.handleTurn = t => ease(t, 3.0, 3.8) - ease(t, 4.6, 5.4);

// Float centre rides on the tank water surface, same formula as level()
S.floatY = t =>
  S.geo.tank.y1 + 14 - S.tankK(t) * (S.geo.tank.y1 - S.geo.tank.y0 + 28);

if (typeof draw === 'function') __d["state"] = draw; if (typeof drawTop === 'function') __top["state"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["state"] = e.message; }
try { (() => {
// ROOM: ground, empty tank, bowl and pipe (no water), and all labels.
function draw(g, t) {
  g.fill([S.col.bgTop, S.col.bgBottom]);
  g.ground(S.geo.groundY, S.col.floor, { hill: 0 });

  // Tank: open box with a floor. Walls and floor are china, outside the interior.
  g.at({ id: "tank" }, g => {
    g.shape([[84, 560], [100, 560], [100, 880], [520, 880], [520, 560], [536, 560], [536, 896], [84, 896]], {
      fill: S.col.china
    });
    g.shape(S.geo.tankPts, { fill: S.col.inside, line: 0 });
  });

  // Bowl: empty, open top, outlined so water can stand in it.
  g.at({ id: "bowl" }, g => {
    g.shape([[240, 880], [290, 880], [290, 990], [240, 990]], { fill: S.col.china, line: 0 });
    g.line([[265, 880], [265, 980]], { w: S.geo.chute.w + 16, color: S.col.china });
    g.line([[265, 880], [265, 980]], { w: S.geo.chute.w, color: S.col.inside });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([...S.geo.bowl, S.geo.bowl[0]], { w: 10, color: S.col.line });
  });

  // Pipe (trap): empty bent tube starting at the bowl, outlined.
  // The drain end is kept above the subtitle band (y 1385): the last point is moved up to y 1300,
  // so the tube's outer edge (half width 33) stays at or above y 1333.
  const pipePts = S.geo.pipe.points.slice(0, -1).concat([[125, 1300]]);
  g.at({ id: "pipe" }, g => {
    g.line(pipePts, { w: S.geo.pipe.w + 16, color: S.col.china });
    g.line(pipePts, { w: S.geo.pipe.w, color: S.col.inside });
  });
}

// Labels lie over everything; each is one word, placed clear of the subtitles.
function drawTop(g, t) {
  g.label("handle", [500, 620], [140, -240], { at: at("handle") });
  g.label("tank", [400, 560], [0, -70], { at: at("tank") });
  g.label("bowl", [440, 1200], [0, 60], { at: at("bowl") });
  g.label("pipe", [180, 1045], [-40, -90], { at: at("pipe") });
  g.label("float", t => [178, S.floatY(t)], [90, -120], { at: at("float") });
}

if (typeof draw === 'function') __d["room"] = draw; if (typeof drawTop === 'function') __top["room"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["room"] = e.message; }
try { (() => {
function draw(g, t) {
  const W = S.col.water;
  // Same blue as the tank water as seen on screen (the glassy light tint), used for every stream and fall.
  const WL = tint(W, "#ffffff", 0.4);

  // Tank water: the level falls from 6.0 to 14.0 and rises again from 14.3.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the fall down the chute from the tank outlet while the tank drains.
  const bowlK = S.bowlK(t);
  const bowlTop = 970, bowlBot = 1200;
  const surfY = bowlBot + 14 - bowlK * (bowlBot - bowlTop + 28);
  const fall = ease(t, 5.9, 6.2) - ease(t, 13.7, 14.1);
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: bowlK, color: W });
    if (fall > 0.001) {
      const chuteTop = 880;
      const h = surfY - chuteTop;
      if (h > 0) g.rect(265, chuteTop + h / 2, 40, h, { fill: WL, line: 0, shade: false });
    }
  });

  // Pipe water: fills the trap, rises over its crest, and is pulled away.
  // The centre line is cut at y 1300 so the water (half width 33) stays above the subtitles at y 1385.
  const pipePts = [[295,1165],[240,1160],[215,1085],[180,1045],[140,1055],[125,1115],[125,1300]];
  g.at({ id: "pipewater" }, g => {
    pipe(g, pipePts, { w: S.geo.pipe.w, full: S.pipeK(t), color: W });
  });

  // Tap stream: only while the tap is open, from the tap mouth down to the float's water surface.
  if (t >= 14.0 && t <= 19.6 && S.tapOpen(t) > 0) {
    g.at({ id: "tapflow" }, g => {
      const mouthY = S.geo.tap.mouth[1];
      const len = Math.max(S.floatY(t) - mouthY, 0);
      g.rect(S.geo.tap.mouth[0], mouthY + len / 2, 14, len, { fill: WL, line: 0, shade: false });
    });
  }
}

if (typeof draw === 'function') __d["water"] = draw; if (typeof drawTop === 'function') __top["water"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["water"] = e.message; }
try { (() => {
function draw(g, t) {
  const pi = Math.PI / 180;
  const H = S.geo.handle, F = S.geo.flap, C = S.geo.chain, FL = S.geo.float, TP = S.geo.tap, TK = S.geo.tank;

  // Handle: inner arm end (goes up) and outer knob (goes down)
  const ha = S.handleTurn(t) * H.maxDeg * pi;
  const piv = H.pivot;
  const inner = [piv[0] - H.armLen * Math.cos(ha), piv[1] - H.armLen * Math.sin(ha)];
  const knob = [piv[0] + H.knobLen * Math.cos(ha), piv[1] + H.knobLen * Math.sin(ha)];

  // Flap: free tip from hinge
  const fa = S.flapUp(t) * F.maxDeg * pi;
  const tip = [F.hinge[0] + F.len * Math.cos(fa), F.hinge[1] - F.len * Math.sin(fa)];

  // Chain: from handle inner arm end to flap tip, sagging when slack
  const L = Math.hypot(C.closedBottom[0] - C.closedTop[0], C.closedBottom[1] - C.closedTop[1]);
  const d = Math.hypot(tip[0] - inner[0], tip[1] - inner[1]);
  const slack = Math.max(0, L - d);
  const sag = slack > 0 ? Math.sqrt(3 * d * slack / 8) : 0;
  const chainPts = [];
  for (let i = 0; i <= 8; i++) {
    const s = i / 8;
    chainPts.push([
      inner[0] + (tip[0] - inner[0]) * s,
      inner[1] + (tip[1] - inner[1]) * s + 4 * sag * s * (1 - s)
    ]);
  }

  // Float: centre sits on the water surface (sheet formula)
  const fy = S.floatY(t);
  const fc = [FL.x, fy];

  g.at({ id: "handle" }, g => {
    g.line([inner, piv, knob], { w: 22, color: S.col.handle });
    g.circle(piv[0], piv[1], 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line(chainPts, { w: 8, color: S.col.chain });
  });

  g.at({ id: "flap" }, g => {
    g.line([F.hinge, tip], { w: F.thick, color: S.col.flap });
  });

  // Tap body stays fixed in size: only the fixed metal spout and mount
  g.at({ id: "tap" }, g => {
    g.rect(TP.at[0] - 6, TP.at[1], 28, 24, { fill: S.col.tap, round: 6 });
    g.line([TP.at, TP.mouth], { w: 12, color: S.col.tap });
  });

  // Float with its arm: kept inside the tank interior so it never lies over the tank walls
  g.inside(c => c.rect(TK.x0, TK.y0, TK.x1 - TK.x0, TK.y1 - TK.y0), g => {
    g.at({ id: "float" }, g => {
      g.line([TP.pivot, fc], { w: 8, color: S.col.tap });
      g.circle(fc[0], fc[1], FL.r, { fill: S.col.float });
    });
  });
}

if (typeof draw === 'function') __d["mechanism"] = draw; if (typeof drawTop === 'function') __top["mechanism"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["mechanism"] = e.message; }
try { (() => {
function draw(g, t) {
  const px = mix(860, 750, ease(t, 0.3, 2.6));
  const pushK = ease(t, 2.8, 3.4) - ease(t, 4.8, 5.6);
  const mood = t < 6 ? "calm" : t < 14 ? "worried" : "happy";
  g.at({ id: "person" }, g => {
    man(g, {
      x: px,
      y: 1330,
      h: 800,
      turn: -1,
      shirt: "#5aa469",
      hair: "#4a2f23",
      skin: "#f1c27d",
      style: "long",
      face: { mood: mood },
      do: [push(pushK, t)]
    });
  });
}

if (typeof draw === 'function') __d["actor"] = draw; if (typeof drawTop === 'function') __top["actor"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["actor"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["room", "water", "mechanism", "actor"]], [__top, ["room", "water", "mechanism", "actor"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
