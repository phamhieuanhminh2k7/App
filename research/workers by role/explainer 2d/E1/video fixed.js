globalThis.ROLE_ERRORS = {};
const S = {};
const __d = {}, __top = {};
try {
// Frame order, back to front: shell, tankwater, bowlwater, pipewater, flap, chain, float/tap/tapflow, handle, person, labels.
// All coordinates are picture coordinates; draw named groups without x,y offsets (or convert). Narrator line times are the scene times.
S.geo = {
  groundY: 1320,
  // tank = INNER water space; shell draws walls (16 thick) outside it, open hole in floor under the flap
  tank: { x0: 420, y0: 500, x1: 880, y1: 820 },
  tankPts: [[420, 500], [880, 500], [880, 820], [420, 820]],  // use for level()
  hole: { x0: 560, x1: 620, y: 820 },
  // short duct from the tank hole into the bowl (shell draws it; bowlwater draws the water falling in it during line 3, inside bowlwater group)
  duct: { pts: [[590, 828], [590, 875], [500, 900], [485, 945]], w: 44 },
  // inner bowl shape, open at top; use for level()
  bowl: [[440, 920], [740, 920], [732, 1030], [695, 1100], [630, 1135], [530, 1125], [470, 1055]],
  // trap centre line, starts inside the bowl's lower right, goes over the bend, down to the floor; behind the bowl
  pipe: { pts: [[670, 1095], [755, 1112], [805, 1070], [835, 1000], [880, 970], [925, 1000], [940, 1070], [940, 1320]], w: 64 },
  handle: { pivot: [420, 560], knobLen: 75, armLen: 140, maxDeg: 22 },  // lever through the left tank wall
  flap: { hinge: [545, 814], len: 95, h: 14, maxDeg: 65 },  // closed: lies flat to the right of the hinge, over the hole
  float: { x: 770, r: 36 },  // float arm: straight rod from tap.armPivot to [x, S.floatY(t)]
  tap: { x: 880, y: 515, armPivot: [855, 515], mouth: [835, 530] },  // body on right wall; stream falls straight from mouth to tank surface
  person: { x: 210, y: 1320, h: 760 },  // faces right; hand on S.knob(t) in line 2
  labelZones: [[60, 200, 1020, 450], [380, 1180, 860, 1300]]  // free areas [x0,y0,x1,y1]
};
S.col = {
  bg: ["#fdf1dc", "#f7e2bd"], ground: "#c9a27a",
  water: "#4aa8ea",  // ALL water, including stream and duct
  china: "#ffffff", inside: "#e6eef2", outline: "#3b3f4a",
  handle: "#c3c9d1", chain: "#7d838f", flap: "#e8604c",
  float: "#ffb52e", arm: "#8a8f99", tap: "#9aa3ad",
  shirt: "#5bb37a", skin: "#f0bd91", hair: "#5a3a28",
  label: "#2d2f38", plate: "#ffffff"
};
(() => {
  // piecewise smooth values: [second, value] stops
  const k = (t, st) => {
    if (t <= st[0][0]) return st[0][1];
    for (let i = 1; i < st.length; i++) {
      const [a, p] = st[i - 1], [b, q] = st[i];
      if (t <= b) { const u = (t - a) / (b - a); return p + (q - p) * u * u * (3 - 2 * u); }
    }
    return st[st.length - 1][1];
  };
  S.tankK = t => k(t, [[6.1, .5], [8.4, .15], [14.8, .15], [17.2, .22], [19.2, .5]]);
  S.bowlK = t => k(t, [[6.3, .45], [8.4, .85], [11.9, .85], [13.7, .06], [14.5, .06], [19.3, .45]]);
  // pipe water is drawn along pipe.pts from fraction S.pipeTail(t) to fraction S.pipeK(t); nothing if front <= tail
  S.pipeK = t => t < 13.95 ? k(t, [[8.9, .2], [11.2, 1]]) : k(t, [[14.5, 0], [16.5, .2]]);
  S.pipeTail = t => t < 13.95 ? k(t, [[12.4, 0], [13.9, 1]]) : 0;
  S.handleTurn = t => k(t, [[3.4, 0], [4.1, 1], [5.6, 1], [6.3, 0]]);
  S.flapUp = t => k(t, [[3.8, 0], [4.8, 1], [8.4, 1], [9.1, 0]]);
  S.tapOpen = t => k(t, [[14.5, 0], [15.0, 1], [18.8, 1], [19.4, 0]]);
  // level() surface formula with top 500, bottom 820
  S.surfaceY = t => { const g = S.geo.tank; return g.y1 + 14 - S.tankK(t) * (g.y1 - g.y0 + 28); };
  S.floatY = t => S.surfaceY(t);
  const rad = d => d * Math.PI / 180;
  // handle: rotate by -maxDeg*turn about pivot: knob (left) goes down, inner arm end (right) goes up
  S.knob = t => { const h = S.geo.handle, a = rad(h.maxDeg * S.handleTurn(t)); return [h.pivot[0] - h.knobLen * Math.cos(a), h.pivot[1] + h.knobLen * Math.sin(a)]; };
  S.armEnd = t => { const h = S.geo.handle, a = rad(h.maxDeg * S.handleTurn(t)); return [h.pivot[0] + h.armLen * Math.cos(a), h.pivot[1] - h.armLen * Math.sin(a)]; };
  // chain runs from S.armEnd(t) to S.flapTip(t); flap drawn from hinge to this tip
  S.flapTip = t => { const f = S.geo.flap, a = rad(f.maxDeg * S.flapUp(t)); return [f.hinge[0] + f.len * Math.cos(a), f.hinge[1] - f.len * Math.sin(a)]; };
})();

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(g, t) {
  // ground and sky first
  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  // bent pipe (trap), behind the bowl
  g.at({ id: "pipe" }, g => {
    const p = S.geo.pipe.pts;
    g.line(p, { w: 76, color: S.col.china, soft: true });
    g.line(p, { w: 52, color: S.col.inside, soft: true });
  });

  // tank shell: empty inner space, walls, floor with the hole; ends at its floor y 821
  g.at({ id: "tank" }, g => {
    // empty inner space of the tank
    g.rect(650, 660, 460, 320, { fill: S.col.inside, line: 0 });
    // side walls, 16 thick, from y 500 down to the floor at y 821
    g.rect(412, 660.5, 16, 321, { fill: S.col.china });
    g.rect(888, 660.5, 16, 321, { fill: S.col.china });
    // floor on each side of the hole (hole x 560 to 620), y 805 to 821
    g.rect(482, 813, 156, 16, { fill: S.col.china });
    g.rect(758, 813, 276, 16, { fill: S.col.china });
  });

  // bowl shell: connector from the tank floor down into the bowl, then the inner bowl with its china wall
  g.at({ id: "bowl" }, g => {
    // connector between the tank floor (y 821) and the bowl (y 899)
    g.line([[590, 821], [590, 899]], { w: 52, color: S.col.china, soft: true });
    const b = S.geo.bowl;
    g.shape(b, { fill: S.col.inside, line: 0 });
    g.line([...b, b[0]], { w: 26, color: S.col.china, soft: true });
  });
}

if (typeof draw === 'function') __d["shell"] = draw; if (typeof drawTop === 'function') __top["shell"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["shell"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: S.col.water });
  });
}

if (typeof draw === 'function') __d["tankwater"] = draw; if (typeof drawTop === 'function') __top["tankwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["tankwater"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
    if (t >= 6.0 && t < 8.6) {
      const k = ease(t, 6.0, 7.0);
      g.line([[492, 925], [485, 945]], { w: 44, color: S.col.water, soft: true, draw: k });
    }
  });
}

if (typeof draw === 'function') __d["bowlwater"] = draw; if (typeof drawTop === 'function') __top["bowlwater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["bowlwater"] = e.message; }
try { (() => {
function draw(g, t) {
  // Water inside the bent pipe: from the tail fraction to the front fraction along pipe.pts.
  if (t < 8.8) return;
  const a = S.pipeTail(t);
  const b = S.pipeK(t);
  if (!(b > a)) return;

  const T = track(S.geo.pipe.pts);
  const N = 24;
  const pts = [];
  for (let i = 0; i <= N; i++) {
    const f = a + (b - a) * i / N;
    pts.push(T.place(f));
  }

  g.at({ id: "pipewater" }, g => {
    // Slightly narrower than the pipe (w 64) so the water stays inside its walls.
    g.line(pts, { w: 56, color: S.col.water, line: 0 });
  });
}

if (typeof draw === 'function') __d["pipewater"] = draw; if (typeof drawTop === 'function') __top["pipewater"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["pipewater"] = e.message; }
try { (() => {
function draw(g, t) {
  const C = S.col, G = S.geo;
  const fy = S.floatY(t);

  // float with its arm: the arm runs from the tap's pivot down to the float on the water surface
  g.at({ id: "float" }, g => {
    g.line([[G.tap.armPivot[0], G.tap.armPivot[1]], [G.float.x, fy]], { w: 12, color: C.arm, soft: true });
    g.circle(G.float.x, fy, G.float.r, { fill: C.float });
  });

  // tap: body on the tank's right wall, spout reaching into the tank
  g.at({ id: "tap" }, g => {
    g.line([[862, 522], G.tap.mouth], { w: 14, color: C.tap, soft: true });
    g.rect(885, G.tap.y, 50, 34, { fill: C.tap, round: 8 });
  });

  // water from the tap: only while the tap is open (14.0 to 19.9)
  if (t >= 14.0 && t <= 19.9) {
    const k = S.tapOpen(t);
    if (k > 0) {
      g.at({ id: "tapflow" }, g => {
        g.line([G.tap.mouth, [G.tap.mouth[0], S.surfaceY(t)]], { w: 12, color: C.water, soft: true, draw: k });
      });
    }
  }
}

function drawTop(g, t) {
  g.label("the float", t => [S.geo.float.x, S.floatY(t)], [-150, -110], { at: at("6:float") });
}

if (typeof draw === 'function') __d["float"] = draw; if (typeof drawTop === 'function') __top["float"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["float"] = e.message; }
try { (() => {
function draw(g, t) {
  const f = S.geo.flap;
  const u = S.flapUp(t);
  const a = f.maxDeg * u * Math.PI / 180;
  const hx = f.hinge[0], hy = f.hinge[1];
  const h2 = f.h / 2;
  // tip of the flap: lies flat when closed (a = 0), rises when opened
  const tx = hx + f.len * Math.cos(a), ty = hy - f.len * Math.sin(a);
  // half-thickness offset, perpendicular to the flap direction
  const nx = Math.sin(a) * h2, ny = Math.cos(a) * h2;
  g.at({ id: "flap" }, g => {
    g.shape([
      [hx + nx, hy + ny],
      [tx + nx, ty + ny],
      [tx - nx, ty - ny],
      [hx - nx, hy - ny]
    ], { fill: S.col.flap, line: 0 });
    g.circle(hx, hy, h2, { fill: S.col.flap, line: 0 });
    g.circle(tx, ty, h2, { fill: S.col.flap, line: 0 });
  });
}

if (typeof draw === 'function') __d["flap"] = draw; if (typeof drawTop === 'function') __top["flap"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["flap"] = e.message; }
try { (() => {
function draw(g, t) {
  const h = S.geo.handle, P = h.pivot;
  // the handle's own timing comes from S.handleTurn, the shared sheet's function
  const turn = S.handleTurn(t);
  const a = h.maxDeg * turn * Math.PI / 180;
  const K = [P[0] - h.knobLen * Math.cos(a), P[1] + h.knobLen * Math.sin(a)];   // outer knob, left of the tank wall
  const A = [P[0] + h.armLen * Math.cos(a), P[1] - h.armLen * Math.sin(a)];     // inner end of the handle arm, inside the tank
  const B = S.flapTip(t);                                                       // free tip of the flap, over the hole

  // chain first (frame order: chain before handle)
  g.at({ id: "chain" }, g => {
    g.line([A, B], { w: 7, color: S.col.chain, soft: true });
    const n = 9;
    for (let i = 0; i <= n; i++) {
      const u = i / n;
      g.circle(A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, 8, { fill: S.col.chain, line: 0 });
    }
  });

  // handle lever: knob outside the wall, pivot on the wall, arm inside the tank
  g.at({ id: "handle" }, g => {
    g.line([K, P, A], { w: 16, color: S.col.handle, soft: true });
    g.circle(P[0], P[1], 14, { fill: S.col.handle, line: 0 });
    g.circle(K[0], K[1], 16, { fill: S.col.handle, line: 0 });
  });
}

if (typeof draw === 'function') __d["chain"] = draw; if (typeof drawTop === 'function') __top["chain"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["chain"] = e.message; }
try { (() => {
function draw(g, t) {
  g.at({ id: "person" }, g => {
    const thinkK = ease(t, 0.3, 1.0) - ease(t, 2.4, 2.8);
    const reachK = ease(t, 2.7, 3.3) - ease(t, 5.6, 6.2);
    const mood = ["calm", "happy", ease(t, 11.8, 13.9)];
    man(g, {
      id: "person",
      x: 210,
      y: 1320,
      h: 760,
      turn: 1,
      shirt: S.col.shirt,
      skin: S.col.skin,
      hair: S.col.hair,
      style: "long",
      face: { mood: mood },
      do: [
        leanBy(bump(t, 0.3, 2.3), 6),
        think(thinkK, t),
        point(reachK, S.knob(t))
      ]
    });
  });
}

if (typeof draw === 'function') __d["person"] = draw; if (typeof drawTop === 'function') __top["person"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["person"] = e.message; }
try { (() => {
function draw(g, t) {}

function drawTop(g, t) {
  const LABELS = [
    { s: 3.0,  e: 5.6,  txt: "Handle",     x: 330, y: 430 },
    { s: 6.0,  e: 8.4,  txt: "Tank water", x: 600, y: 680 },
    { s: 8.8,  e: 11.4, txt: "Trap pipe",  x: 720, y: 1230 },
    { s: 14.3, e: 16.8, txt: "Float",      x: 960, y: 760 },
    { s: 17.2, e: 19.6, txt: "Tap closes", x: 600, y: 300 }
  ];

  for (const L of LABELS) {
    const k = ease(t, L.s, L.s + 0.3) * (1 - ease(t, L.e, L.e + 0.3));
    if (k <= 0) continue;
    g.at({ a: k }, g => {
      g.text(L.txt, L.x, L.y, {
        size: 52,
        color: S.col.label,
        plate: S.col.plate
      });
    });
  }
}

if (typeof draw === 'function') __d["labels"] = draw; if (typeof drawTop === 'function') __top["labels"] = drawTop;
})(); } catch (e) { ROLE_ERRORS["labels"] = e.message; }
scene(0, 20, (g, t) => { for (const [set, list] of [[__d, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]], [__top, ["shell", "tankwater", "bowlwater", "pipewater", "float", "flap", "chain", "person", "labels"]]]) for (const n of list) if (set[n]) { g.c.save(); try { set[n](g, t); } catch (e) { ROLE_ERRORS[n] = e.message; } finally { g.c.restore(); } } });
