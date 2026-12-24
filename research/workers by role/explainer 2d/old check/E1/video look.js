globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// LAYOUT: side view. Person at left faces right; tank upper right; bowl under it; bent pipe to the right of the bowl. Absolute coordinates.
S.geo = {
  groundY: 1320,
  tank: { x0: 440, y0: 560, x1: 900, y1: 880 },   // inner space; tank water = level(g, S.geo.tankPts, {k: S.tankK(t)})
  tankPts: [[440, 560], [900, 560], [900, 880], [440, 880]],
  wall: 16,   // shell walls are drawn OUTSIDE the inner spaces; tank top is open
  neck: { x0: 535, x1: 605, y0: 880, y1: 960 },   // channel from the flap hole to the bowl; shell draws walls, bowlwater draws the falling water (only while flapUp > 0 and tankK > .17)
  bowl: [[330, 960], [650, 960], [650, 1140], [630, 1220], [460, 1230], [370, 1160]],   // inner shape; bowl water = level() on this. Pedestal below down to groundY
  pipe: { pts: [[620, 1180], [720, 1190], [770, 1130], [800, 1050], [850, 1030], [900, 1060], [920, 1150], [920, 1320]], w: 80 },   // w = inner width; water is 80 wide on the same soft line
  handle: { pivot: [440, 640], grip: [-80, 0], inner: [130, 0], deg: -22 },   // offsets from pivot; rotate by deg * S.handleTurn(t). Grip is outside the tank (left)
  flap: { hinge: [610, 876], len: 80, thick: 16, ring: [-40, -10], deg: 60 },   // at rest lies from hinge to the LEFT on the floor; rotate by +deg * S.flapUp(t)
  float: { x: 730, r: 38, armPivot: [860, 590] },   // arm: straight line from armPivot to [x, S.floatY(t)]
  tap: { pos: [880, 590], nozzle: [830, 605] },   // tap sits on the right tank wall; stream falls straight from nozzle to the water surface (S.surfY(t))
  person: { x: 190, y: 1320, h: 820 }   // hand reaches S.gripPos(t)
};
S.col = {
  bg: ["#fdf1dc", "#f6e3c3"], ground: "#c9a77c",
  water: "#4aa8ea",   // the ONE water blue, opaque, for every water
  porcelain: "#ffffff", inside: "#e8eef2", outline: "#33404d",
  flap: "#d9534a", float: "#f29a38", arm: "#8a96a3", chain: "#5d6773", handle: "#b8c2cc", tap: "#7d8a96",
  shirt: "#6fbf73", skin: "#f0b98d", hair: "#5a3b2a", label: "#24303c", plate: "#ffffff"
};
S.sm = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.handleTurn = t => S.sm(t, 3.2, 3.8) - S.sm(t, 5.6, 6.3);
S.flapUp = t => S.sm(t, 3.7, 4.6) - S.sm(t, 12.6, 13.4);
S.tankK = t => 0.70 - 0.54 * S.sm(t, 6.0, 8.5) + 0.06 * S.sm(t, 15.0, 17.2) + 0.48 * S.sm(t, 17.2, 19.3);
S.bowlK = t => 0.52 + 0.26 * S.sm(t, 6.3, 8.4) - 0.72 * S.sm(t, 11.8, 13.7) + 0.46 * S.sm(t, 14.6, 19.3);
// pipe water fills the centre line from fraction S.pipeTail(t) to S.pipeK(t) (0 = bowl end, 1 = floor end); draw nothing if pipeK - pipeTail < .01
S.pipeK = t => t < 13.95 ? 0.22 + 0.78 * S.sm(t, 8.8, 11.2) : 0.22 * S.sm(t, 14.3, 16.0);
S.pipeTail = t => t < 13.95 ? S.sm(t, 12.0, 13.9) : 0;
S.tapOpen = t => S.sm(t, 14.6, 15.1) - S.sm(t, 19.1, 19.6);
S.surfY = t => 880 + 14 - S.tankK(t) * (880 - 560 + 28);
S.floatY = t => S.surfY(t);
S.turnPt = (o, p, deg) => { const a = deg * Math.PI / 180; return [o[0] + p[0] * Math.cos(a) - p[1] * Math.sin(a), o[1] + p[0] * Math.sin(a) + p[1] * Math.cos(a)]; };
S.gripPos = t => S.turnPt(S.geo.handle.pivot, S.geo.handle.grip, S.geo.handle.deg * S.handleTurn(t));
S.chainTop = t => S.turnPt(S.geo.handle.pivot, S.geo.handle.inner, S.geo.handle.deg * S.handleTurn(t));
S.chainBottom = t => S.turnPt(S.geo.flap.hinge, S.geo.flap.ring, S.geo.flap.deg * S.flapUp(t));
// chain: from S.chainTop(t) to S.chainBottom(t); let it sag when the ends are closer than 236.  Labels: free space is y 120..520.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  const P = S.col.porcelain, IN = S.col.inside, OL = S.col.outline;

  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  g.at({ id: "pipe" }, g => {
    const pts = S.geo.pipe.pts;
    g.line(pts, { w: S.geo.pipe.w + 32, color: P, line: 0 });
    g.line(pts, { w: S.geo.pipe.w, color: IN, line: 0 });
  });

  g.at({ id: "bowl" }, g => {
    g.shape([[470, 1230], [620, 1230], [630, 1320], [460, 1320]], { fill: P, line: 0 });
    g.shape([[314, 944], [666, 944], [666, 1148], [644, 1236], [460, 1248], [354, 1168]], { fill: P, line: 0 });
    g.shape(S.geo.bowl, { fill: IN, line: 0 });
  });

  g.at({ id: "tank" }, g => {
    g.rect(670, 720, 460, 320, { fill: IN, line: 0 });
    g.rect(570, 920, 70, 80, { fill: IN, line: 0 });
    g.rect(432, 720, 16, 320, { fill: P, line: 0 });
    g.rect(916, 720, 16, 320, { fill: P, line: 0 });
    g.rect(471.5, 888, 95, 16, { fill: P, line: 0 });
    g.rect(768.5, 888, 295, 16, { fill: P, line: 0 });
    g.rect(527, 920, 16, 80, { fill: P, line: 0 });
    g.rect(613, 920, 16, 80, { fill: P, line: 0 });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  const top = S.surfY(t);
  g.at({ id: "tankwater" }, g => {
    g.shape([[440, top], [900, top], [900, 880], [440, 880]], { fill: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  // Water colour is the one water blue, rgb(74,168,234) = #4aa8ea, same as the tank water.
  // Surface height comes from S.bowlK (the shared sheet), so the bowl matches the pipe and flap timing.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: "#4aa8ea", glass: "rgba(255,255,255,0)" });
    const falling = t >= 5.9 && S.flapUp(t) > 0 && S.tankK(t) > 0.17;
    if (falling) {
      const top = S.geo.bowl[0][1] + 6;
      const surf = 1244 - S.bowlK(t) * 298;
      if (surf > top + 4) {
        g.line([[570, top], [570, surf]], { w: 60, color: "#4aa8ea" });
      }
    }
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  const a = S.pipeTail(t), b = S.pipeK(t);
  if (b - a < .01) return;
  const T = track(S.geo.pipe.pts);
  const pts = [];
  const n = 40;
  for (let i = 0; i <= n; i++) pts.push(T.place(a + (b - a) * i / n));
  g.at({ id: "pipewater" }, g => {
    g.line(pts, { w: S.geo.pipe.w, color: S.col.water, soft: true });
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const F = S.geo.float;
  const surf = S.surfY(t);
  const cy = surf - F.r;

  // arm drawn first so it lies behind the float ball
  g.line([F.armPivot, [F.x, surf]], { w: 12, color: S.col.arm });
  g.circle(F.armPivot[0], F.armPivot[1], 12, { fill: S.col.arm });

  g.at({ id: "float" }, g => {
    g.circle(F.x, cy, F.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.line([[900, 590], [830, 605]], { w: 18, color: S.col.tap });
    g.rect(930, 590, 60, 26, { fill: S.col.tap, round: 8 });
  });

  const k = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && k > 0.01) {
    g.at({ id: "tapflow" }, g => {
      g.line([[830, 612], [830, surf]], { w: 14, color: S.col.water, soft: true });
    });
  }
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const f = S.geo.flap;
  const ang = f.deg * S.flapUp(t);
  const P = p => S.turnPt(f.hinge, p, ang);
  const floor = S.geo.tank.y1;
  const bottomOff = floor - f.hinge[1];
  g.at({ id: "flap" }, g => {
    g.shape([
      P([0, bottomOff - f.thick]),
      P([-f.len, bottomOff - f.thick]),
      P([-f.len, bottomOff]),
      P([0, bottomOff])
    ], { fill: S.col.flap, soft: false });
    const r = P(f.ring);
    g.circle(r[0], r[1], 7, { fill: S.col.outline });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const H = S.geo.handle;
  const grip = S.gripPos(t);
  const pivot = H.pivot;
  const inner = S.chainTop(t);

  g.at({ id: "handle" }, g => {
    g.line([grip, pivot, inner], { w: 18, color: S.col.handle, soft: true });
    g.circle(pivot[0], pivot[1], 12, { fill: S.col.handle });
  });

  const top = S.chainTop(t);
  const bot = S.chainBottom(t);
  const dx = bot[0] - top[0];
  const dy = bot[1] - top[1];
  const d = Math.sqrt(dx * dx + dy * dy);
  const s = d < 236 ? (236 - d) * 0.5 : 0;
  const pts = [];
  for (let i = 0; i <= 12; i++) {
    const u = i / 12;
    pts.push([
      top[0] + dx * u,
      top[1] + dy * u + 4 * s * u * (1 - u)
    ]);
  }

  g.at({ id: "chain" }, g => {
    g.line(pts, { w: 10, color: S.col.chain, soft: true });
    for (let i = 0; i < pts.length; i += 2) {
      g.circle(pts[i][0], pts[i][1], 7, { fill: S.col.chain });
    }
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  const reach = S.sm(t, 2.9, 3.5) - S.sm(t, 5.8, 6.4);
  const go = path(t, 720, [0, S.geo.person.x], [2.6, S.geo.person.x]);
  const happy = t > 6.3;
  g.at({ id: "person" }, g => {
    man(g, {
      go: go,
      y: 1320,
      h: 820,
      shirt: S.col.shirt,
      hair: S.col.hair,
      skin: S.col.skin,
      style: "short",
      face: { mood: happy ? "happy" : "calm" },
      do: [point(reach, S.gripPos(t))]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const L = (n, text, thing, off) => {
    if (t >= line(n).s && t < line(n).e) g.label(text, thing, off, { at: line(n).s });
  };
  L(1, "Tank", [670, 720], [0, -260]);
  L(2, "Lever", [440, 640], [-150, -170]);
  L(2, "Seal", [610, 876], [-90, -410]);
  L(4, "Trap", [850, 1030], [130, -70]);
  L(5, "Tap", [880, 590], [80, -110]);
  L(6, "Ball", t => [730, S.floatY(t)], [0, -360]);
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
