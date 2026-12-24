// Why popcorn pops. gold = shell, blue = water, ice-blue ghost = steam, cream = starch, orange = heat, white cloud = popped corn.
const INK = "#22304a", GOLD = "#f2b02c", CREAM = "#ffe9ad", STEAM = "#d8eeff", WHITE = "#fffaf0", BLUE = "#4aa8ea";

// ---------- my own drawings ----------
const OUTLINE = [[0, -440], [225, -405], [385, -255], [415, -20], [330, 215], [170, 370], [0, 480], [-170, 370], [-330, 215], [-415, -20], [-385, -255], [-225, -405]];
const pts = (s, bulge = 0, wob = 0, t = 0) => OUTLINE.map(([x, y], i) => [x * s * (1 + bulge * (i % 2 ? .6 : 1)) + wave(t, .09, wob, rnd(i)), y * s * (1 + bulge * .35) + wave(t, .11, wob, rnd(i + 4))]);

function shellShape(g, s, bulge = 0, wob = 0) {                               // a whole kernel round 0, 0; about 830 x 920 at s = 1
  g.shape(pts(s, bulge, wob, g.t), { soft: true, fill: GOLD, shade: "#d98a17", line: Math.max(7, 12 * s) });
  g.shape([[-170 * s, -385 * s], [0, -300 * s], [170 * s, -385 * s], [0, -430 * s]], { soft: true, fill: "#fff0b8", line: 0 });
  g.oval(-250 * s, -200 * s, 60 * s, 150 * s, { fill: "rgba(255,255,255,.55)", line: 0 });
}
function fuse(g, x, y, k, lit) {                                             // the little fuse of the bomb; k = how much of it has burnt
  const P = [[x, y], [x + 15, y - 70], [x + 75, y - 110], [x + 140, y - 90]], q = [];
  for (let i = 0; i <= 12; i++) q.push(along(P, (i / 12) * (1 - .55 * k)));
  g.line(q, { w: 22, color: INK }); g.line(q, { w: 10, color: "#c9b08a" });
  const e = q[q.length - 1];
  if (lit) { g.glow(e[0], e[1], 90, "#ffb32e", .9); g.at({ x: e[0], y: e[1], r: g.t * 300 }, () => { for (let i = 0; i < 8; i++) g.at({ r: i * 45 }, () => g.line([[0, -14], [0, -34 - 24 * rnd(i + Math.floor(g.t * 12))]], { w: 8, color: i % 2 ? "#ffd84d" : "#ff6a2a" })); }); g.circle(e[0], e[1], 14, { fill: "#fff6c0", line: 0 }); }
}
function kernel(g, x, y, h, o = {}) {                                        // the hero: middle x, y
  const s = h / 920;
  g.at({ x, y, id: o.id, r: o.r || 0, sx: o.sx || 1, sy: o.sy || 1 }, () => {
    shellShape(g, s, o.bulge || 0, o.wob || 0);
    if (o.face) g.face(0, 20 * s, 560 * s, { cheeks: true, ...o.face });
    if (o.fuse !== undefined) fuse(g, 0, -430 * s, o.fuse, o.lit);
  });
}
function drop(g, x, y, r, face, sq = 1) { g.at({ x, y, sx: sq, sy: 1 / sq, id: "water" }, () => { g.drop(0, 0, r); if (face) g.face(0, r * .25, r * 1.35, face); }); }
function ghost(g, x, y, r, face, o = {}) {                                   // steam: a round head and a curling tail
  g.at({ x: x + wave(g.t, 1.3, 8, o.seed || 0), y: y + wave(g.t, 1.1, 10, o.seed || 0), r: o.r || 0, a: o.a ?? 1, id: o.id }, () => {
    const w = wave(g.t, .8, r * .12, o.seed || 0);
    g.shape([[-r, 0], [-r * .87, -r * .65], [0, -r], [r * .87, -r * .65], [r, 0], [r * .7, r * .65], [r * .25 + w, r * .95], [w * 2, r * 1.55], [-r * .25 + w, r * .95], [-r * .75, r * .65]], { soft: true, fill: STEAM, shade: "#b4d6f5", line: 8 });
    g.oval(-r * .4, -r * .55, r * .35, r * .22, { fill: "#ffffff", line: 0 });
    if (face) g.face(0, r * .02, r * 1.4, face);
  });
}
const LOBES = [[-.95, -.25, .7], [-.3, -.85, .72], [.6, -.72, .7], [1, .05, .66], [.55, .68, .65], [-.45, .7, .68], [-1, .35, .5], [0, 0, 1]];
function popcorn(g, r, k = 1, fill = WHITE) {                                // popped corn round 0, 0; k = how far the lobes are out
  const t = g.t;
  for (const line of [true, false]) LOBES.forEach(([x, y, z], i) => g.circle(x * r * k + wave(t, .5, (1 - k) * 12, rnd(i)), y * r * k, z * r * (.6 + .4 * k), { fill: line ? INK : fill, line: line ? 16 : 0 }));
  LOBES.slice(0, 6).forEach(([x, y, z], i) => g.line([[x * r * k - z * r * .4, y * r * k + z * r * .2], [x * r * k, y * r * k + z * r * .42], [x * r * k + z * r * .4, y * r * k + z * r * .2]], { w: 6, color: "#e8d3a4", soft: true }));
}
function husk(g, x, y, s, turn) { g.at({ x, y, r: turn }, () => g.shape([[-130 * s, -20 * s], [-40 * s, -90 * s], [20 * s, -35 * s], [90 * s, -85 * s], [140 * s, -10 * s], [70 * s, 80 * s], [-60 * s, 75 * s]], { fill: GOLD, shade: "#d98a17" })); }

// the cooker: always the same one, drawn over the kitchen
function stove(g, fire) {
  g.rect(540, 1620, 1300, 640, { fill: ["#8d97ad", "#626c87"], line: 0 });
  g.rect(540, 1325, 1300, 70, { fill: "#3b4258", line: 7 });
  for (let i = 0; i < 4; i++) g.circle(170 + i * 245, 1640, 62, { fill: "#2c3248", shade: true });
  g.rect(540, 1810, 860, 140, { fill: "#4a536d", round: 30 });
  g.oval(540, 1322, 640, 56, { fill: "#20263a", line: 7 });
  if (fire > 0) { g.glow(540, 1300, 520, "#ff7a2a", .7 * fire); for (let i = 0; i < 9; i++) flame(g, 270 + i * 67, 1325, (150 + 40 * rnd(i)) * fire, { seed: i }); }
}
function pan(g, part) {                                                      // part "back" before what lies in it, "front" after
  if (part === "back") { g.oval(540, 1085, 920, 150, { fill: "#2a3046", line: 9 }); g.oval(540, 1092, 830, 112, { fill: "#414a66", line: 0 }); return; }
  g.shape([[80, 1085], [190, 1135], [360, 1158], [540, 1163], [720, 1158], [890, 1135], [1000, 1085], [930, 1245], [760, 1275], [320, 1275], [150, 1245]], { fill: ["#596282", "#333a55"], line: 9 });
  g.line([[120, 1100], [350, 1152], [540, 1160], [730, 1152], [960, 1100]], { w: 10, color: "#9aa5c6", soft: true });
  g.line([[985, 1110], [1160, 1030]], { w: 60, color: INK }); g.line([[985, 1110], [1160, 1030]], { w: 40, color: "#c47f4f" });
}
function cooker(g, fire, inPan = () => { }, above = () => { }) {             // the kitchen with the pan
  kitchen(g, { hour: 17, near: false, table: { cloth: null } }, () => { });
  stove(g, fire); pan(g, "back"); inPan(g); pan(g, "front"); above(g);
}
// cut open: thick gold wall, cream starch
function cut(g, x, y, s, inside = () => { }, o = {}) {
  const bulge = o.bulge || 0, wob = o.wob || 0;
  g.at({ x, y, id: o.id || "shell" }, () => {
    g.shape(pts(s, bulge, wob, g.t), { soft: true, fill: GOLD, shade: "#d98a17", line: 12 });
    g.shape(pts(s * .83, bulge, wob, g.t), { soft: true, fill: o.fill || CREAM, line: 8 });
    g.inside(c => c.ellipse(0, 10 * s, 335 * s * (1 + bulge), 360 * s * (1 + bulge * .3), 0, 0, 7), () => { for (let i = 0; i < 26; i++) g.circle((rnd(i) - .5) * 700 * s, (rnd(i + 30) - .5) * 760 * s, 22 * s, { fill: "rgba(232,180,70,.35)", line: 0 }); });
    inside(g);
  });
}
function lab(g, a = "#3a2b55", b = "#6a3f62") {
  g.fill([a, b]);
  for (let i = 0; i < 48; i++) g.at({ x: (i % 6) * 210 + (Math.floor(i / 6) % 2) * 100 + 10, y: Math.floor(i / 6) * 250 + 60 + wave(g.t, 3, 10, rnd(i)), r: rnd(i + 3) * 70 - 35 }, g => g.shape(pts(.15 + .05 * rnd(i)), { soft: true, fill: "rgba(255,205,90,.13)", line: 6, ink: "rgba(255,225,150,.28)" }));
  g.ground(1590, "#2c3248", { hill: 24, line: 8 });
  for (let i = 0; i < 9; i++) g.at({ x: 60 + i * 125, y: 1720 + 90 * (i % 2), r: rnd(i + 9) * 120 - 60 }, g => shellShape(g, .14));
}
function padlock(g, x, y, s) { g.at({ x, y, s }, () => { g.line([[-50, -10], [-50, -90], [0, -125], [50, -90], [50, -10]], { w: 36, color: INK, soft: true }); g.line([[-50, -10], [-50, -90], [0, -125], [50, -90], [50, -10]], { w: 18, color: "#cfd6e2", soft: true }); g.rect(0, 45, 170, 130, { fill: "#8b93ab", round: 24, shade: true }); g.circle(0, 35, 20, { fill: INK }); g.rect(0, 68, 16, 40, { fill: INK, line: 0 }); }); }
function zig(g, k, P, w = 16) { if (k > 0) { g.line(P, { w: w + 14, color: "#fff3b0", draw: k }); g.line(P, { w, color: INK, draw: k }); } }

// ---------- 1: the kernel on the stove is a bomb ----------
const boom = () => at("1:bomb");
function opening(g, t) {
  const hop = bump(t, at("1:popcorn"), .5);
  drift(g, t, 0, boom(), { by: .09, y: 900 }, g => cooker(g, .3, g => {
    kernel(g, 540, 840 - 70 * hop, 640, { id: "hero", fuse: lin(t, 0, boom()) * .4, lit: true, face: { mood: ["calm", "worried", lin(t, at("1:tiny") - .3, at("1:tiny"))], look: [.7, -.8] } });
  }));
}
scene(0, boom() - .05, opening);
scene(boom() - .05, from(2), (g, t) => {
  lab(g, "#ff8a3c", "#c0392b");
  g.at({ x: 540, y: 820, r: wave(t, 1.4, 1.5) }, () => { for (let i = 0; i < 14; i++) g.at({ r: i * 360 / 14 + t * 12 }, () => g.shape([[-50, -520], [50, -520], [0, -1400]], { fill: "rgba(255,220,90,.45)", line: 0 })); });
  const k = pop(t, boom() - .05, .35);
  g.ground(1560, "#2c3248", { hill: 20, line: 9 }); for (let i = 0; i < 8; i++) g.at({ x: 70 + i * 140, y: 1680 + 100 * (i % 2), r: rnd(i) * 80 - 40 }, g => kernel(g, 0, 0, 190, { face: { mood: "scared", look: [0, -1] } }));
  kernel(g, 540, 870, 860 * (.8 + .2 * k), { id: "hero", fuse: .4 + .5 * lin(t, boom(), from(2)), lit: true, wob: 3, face: { mood: "shocked", look: [.5, -1], blink: false } });
  impact(g, 700, 340, boom(), { r: 260, color: "#fff6c0", w: 20 });
});

// ---------- 2: sealed, hard, water trapped ----------
function hammer(g, x, y, r) { g.at({ x, y, r }, () => { g.line([[0, 0], [0, -270]], { w: 52, color: INK }); g.line([[0, 0], [0, -270]], { w: 32, color: "#c47f4f" }); g.rect(0, -290, 210, 120, { fill: "#9aa5c6", round: 24, shade: true }); }); }
scene(from(2), at("2:little"), (g, t) => {
  lab(g);
  const seal = ease(t, at("2:sealed") - .25, at("2:sealed") + .35), hit = at("2:hard");
  drift(g, t, from(2), at("2:little"), { by: .05, y: 850 }, g => {
    cut(g, 540, 850, 1, () => { }, {});
    const P = pts(1.06); if (seal > 0 && seal < 1) g.line([...P, P[0]], { w: 34, color: "#fff3b0", soft: true, draw: seal });
    if (seal >= 1) for (let i = 0; i < 12; i++) { const q = pts(.915)[i]; g.circle(540 + q[0], 850 + q[1], 24 * pop(t, at("2:sealed") + .3 + i * .02), { fill: "#8a5a1c" }); }
  });
  const swing = t < hit ? mix(10, -75, into(t, hit - .3, hit)) : mix(-75, -20, out(t, hit, hit + .35));
  if (t > hit - .6) hammer(g, 1105, 720, swing);
  impact(g, 920, 640, hit, { r: 190, color: "#fff3b0", w: 18 });
});
scene(at("2:little"), till("2:there") - .1, (g, t) => {
  lab(g, "#23345f", "#3d5a8a");
  const w = at("2:water"), tr = at("2:trapped"), push = wave(t - tr + .1, .45, 1) * lin(t, tr - .1, tr + .25);
  g.cam({ x: 540, y: 860, zoom: mix(1, 1.13, ease(t, at("2:little"), w + .3)) }, g => {
    cut(g, 540, 850, 1, g => {
      const k = pop(t, w - .15);
      if (k > 0) g.at({ x: push * 120, y: 40, s: k }, () => drop(g, 0, 0, 170, { mood: ["calm", "worried", lin(t, tr - .1, tr + .1)], look: [push, -.4] }, 1 + .08 * Math.abs(push)));
    }, {});
  });
  const k = land(t, "2:trapped"); if (k > 0) padlock(g, 540, mix(-100, 420, into(t, tr - .3, tr)), 1.3);
  impact(g, 540, 440, tr, { r: 260, color: "#fff3b0", w: 16 });
});

// ---------- 3: turn on the heat ----------
const fireOn = () => at("3:heat");
scene(till("2:there") - .1, fireOn() - .08, (g, t) => {                                    // the knob, huge
  g.fill(["#8d97ad", "#626c87"]); g.rect(540, 1700, 1300, 500, { fill: "#4a536d" });
  const k = ease(t, at("3:turn") - .1, fireOn() - .1);
  g.circle(540, 860, 430, { fill: "#cfd6e2", shade: true, line: 10 });
  for (let i = 0; i < 9; i++) { const a = (-200 + i * 27) * Math.PI / 180; g.line([[540 + Math.cos(a) * 455, 860 + Math.sin(a) * 455], [540 + Math.cos(a) * 520, 860 + Math.sin(a) * 520]], { w: 22, color: tint("#ffd84d", "#ff3b1f", i / 8) }); }
  g.at({ x: 540, y: 860, r: mix(-105, 105, k), id: "knob" }, () => { g.circle(0, 0, 320, { fill: "#2c3248", shade: true, line: 10 }); g.rect(0, -10, 130, 600, { fill: "#414a66", round: 65, shade: true }); g.rect(0, -215, 46, 130, { fill: "#ff6a2a", round: 23 }); });
  flame(g, 910, 1330, 260 * lin(t, fireOn() - .35, fireOn() - .1));
  kernel(g, 250, 250, 420, { id: "hero", r: 18, face: { mood: "worried", look: [.5, 1] } });
});
scene(fireOn() - .08, at("4:wants") - .12, (g, t) => {
  const f = pop(t, fireOn() - .1, .3);
  cooker(g, .25 + 1.05 * f, g => {
    const j = bump(t, fireOn(), .4);
    kernel(g, 540, 860 - 90 * j, 560, { id: "hero", face: { mood: ["worried", "scared", lin(t, fireOn() - .1, fireOn())], look: [0, 1] } });
  }, g => { heat(g, 180, 1060, 220, 420, { k: f }); heat(g, 900, 1060, 220, 420, { k: f }); });
  g.rect(540, 960, 2000, 2400, { fill: `rgba(255,80,20,${.16 * f})`, line: 0 });
});

// ---------- 4: water becomes steam, steam needs room ----------
const poof = () => at("4:steam");
function fireBelow(g, y, k) { g.glow(540, y, 700, "#ff7a2a", .8 * k); for (let i = 0; i < 10; i++) flame(g, 60 + i * 108, y + 30, (200 + 80 * rnd(i)) * k, { seed: i }); }
scene(at("4:wants") - .12, at("4:steam", 2) - .15, (g, t) => {
  lab(g, "#52233f", "#a8432f"); fireBelow(g, 1350, 1);
  const k = lin(t, poof() - .1, poof() + .1), boil = lin(t, at("4:wants"), poof());
  cut(g, 540, 800, 1.04, g => {
    for (let i = 0; i < 10; i++) { const p = (t * .9 + rnd(i)) % 1; g.circle((rnd(i + 3) - .5) * 360, 270 - p * 380, (10 + 18 * rnd(i)) * boil, { fill: "#cfeaff", line: 4 }); }
    const gone = lin(t, poof() - .1, poof() + .25); if (gone < 1) g.at({ a: 1 - gone }, () => drop(g, wave(t, .12, 10 * boil), 40, 190 * (1 + .06 * boil) * (1 - .5 * gone), { mood: ["think", "joy", boil], look: [0, -1] }));
    if (k > 0) g.at({ y: -10, s: pop(t, poof() - .1) }, () => ghost(g, 0, 0, 215, { mood: "joy", blink: false }, { id: "steam1" }));
    impact(g, 0, 0, poof(), { r: 330, w: 22 });
  });
});
scene(at("4:steam", 2) - .15, from(5), (g, t) => {                            // compare: drop and steam
  const grow = ease(t, at("4:far") - .15, at("4:room") + .1);
  lab(g, "#2d4a7c", "#3f6aa5");
  g.rect(540, 320, 440, 420, { fill: "#ffffff", round: 30, line: 10 }); drop(g, 540, 335, 125, { mood: "calm", look: [0, 1] });
  g.line([[60, 580], [1020, 580]], { w: 10, color: "rgba(255,255,255,.5)", dash: [40, 30] });
  const r = mix(150, 370, grow);
  ghost(g, mix(540, 540, grow), mix(900, 940, grow), r, { mood: ["happy", "proud", grow], look: [-.3, -1] }, { id: "steam1" });
  if (grow > .25) for (const d of [-1, 1]) g.arrow([540 + d * (r + 25), 940], [540 + d * (r + 25 + 110 * grow), 940], { draw: grow, color: "#ffd84d", w: 26, head: 60 });
});

// ---------- 5: the shell will not let it out ----------
scene(from(5), from(6), (g, t) => {
  lab(g, "#7a3f22", "#b96a2c");
  const no = at("5:not"), lock = at("5:out"), knock = Math.abs(wave(t, .5, 1)) * lin(t, at("5:will"), at("5:will") + .2);
  g.ground(1250, "#5a2f1c", { hill: 10 }); tableTop(g, { y: 1190 });
  alive(g, { id: "doorman", x: 540, y: 1300, w: 780, h: 860, legs: 90, limb: GOLD, arm: 330, do: [hips(land(t, "5:shell"))] }, g => {
    shellShape(g, .93);
    g.face(0, -235, 440, { mood: ["calm", "proud", lin(t, at("5:shell"), at("5:shell") + .2)], look: [0, 1] });
    g.circle(0, 160, 200, { fill: "#8a5a1c", line: 12 });
    g.inside(c => c.arc(0, 160, 176, 0, 7), () => { g.circle(0, 160, 190, { fill: "#3d2a3f", line: 0 }); ghost(g, wave(t, .5, 14) * knock, 175 - 26 * knock, 130, { mood: ["worried", "angry", lin(t, no, no + .2)], look: [0, -.5] }); });
    g.circle(0, 160, 176, { fill: null, line: 18, ink: "#cfd6e2" });
    const c = into(t, no - .35, no);
    for (const d of [-1, 1]) if (c > 0) { const P = [[d * 390, -30], [d * -390, 350]]; g.line(P, { w: 44, color: INK, draw: c }); g.line(P, { w: 26, color: "#cfd6e2", draw: c, dash: [52, 20] }); }
    if (t > lock - .3) padlock(g, 0, mix(-60, 175, into(t, lock - .3, lock)), 1.15);
    impact(g, 0, 175, lock, { r: 280, color: "#fff3b0", w: 18 });
  });
});

// ---------- 6: the steam pushes harder and harder ----------
scene(from(6), from(7), (g, t) => {
  const a = at("6:pushes"), b = at("6:harder"), c = at("6:harder", 2);
  const lvl = ease(t, a - .1, a + .15) + ease(t, b - .1, b + .15) + ease(t, c - .1, c + .15);
  lab(g, tint("#52233f", "#c0392b", lvl / 3), "#7a2f3a");
  cut(g, 540, 930, 1.02, g => {
    const P = [[0, 0, a - .5, 165], [-150, 170, b, 135], [160, -160, c, 135]];
    P.forEach(([x, y, when, r], i) => { const k = i ? pop(t, when - .1) : 1; if (k > 0) g.at({ x, y, s: k }, () => ghost(g, wave(t, .2, 6 * lvl, i), 0, r, { mood: "angry", look: [x ? Math.sign(x) : -1, -.3] }, { seed: i })); });
  }, { bulge: .045 * lvl, wob: 2.5 * lvl, fill: tint(CREAM, "#ffb98a", lvl / 3) });
  for (const [x, y, d] of [[130, 930, -1], [950, 930, 1]]) g.arrow([x + d * -30, y], [x + d * (20 + 26 * lvl), y], { color: "#fff3b0", w: 22, head: 50, draw: lin(t, a, a + .2) });
  g.circle(540, 290, 190, { fill: "#f4f8ff", line: 12 });
  for (let i = 0; i <= 8; i++) { const w = (-210 + i * 30) * Math.PI / 180; g.line([[540 + Math.cos(w) * 130, 290 + Math.sin(w) * 130], [540 + Math.cos(w) * 165, 290 + Math.sin(w) * 165]], { w: 24, color: i > 5 ? "#e8402c" : i > 3 ? "#f0a53c" : "#5aa56c" }); }
  const w = (mix(-205, 28, lvl / 3) + wave(t, .1, 2.5 * lvl)) * Math.PI / 180;
  g.line([[540, 290], [540 + Math.cos(w) * 140, 290 + Math.sin(w) * 140]], { w: 18, color: INK }); g.circle(540, 290, 26, { fill: INK });
});

// ---------- 7: the starch goes soft, like hot jelly ----------
scene(from(7), at("7:like") - .1, (g, t) => {
  g.fill(["#f6d27a", "#e9b04e"]); fireBelow(g, 1900, .9);
  const soft = ease(t, at("7:soft") - .4, at("7:soft") + .3);
  [[310, 370, 0], [780, 440, 1], [500, 790, 2], [300, 1150, 3], [780, 1120, 4]].forEach(([x, y, i]) => {
    g.at({ x, y: y + 60 * soft + wave(t, 1.2, 6, i * .2), sx: 1 + .14 * soft + .03 * soft * wave(t, .8, 1, i * .3), sy: 1 - .14 * soft }, () => {
      const P = [[-210, -190], [0, -200], [210, -190], [215, 0], [210, 190], [0, 200], [-210, 190], [-215, 0]].map(([a, b], n) => [a + soft * 55 * (rnd(n + i * 9) - .5), b + soft * (n % 2 ? 35 : -45) + soft * 45 * (rnd(n + i * 5) - .3)]);
      g.shape(P, { soft: soft > .35, fill: CREAM, shade: "#f0cd72", line: 10 });
      g.face(0, 0, 290, { mood: ["proud", "sleepy", soft], seed: i, look: [0, soft] });
    });
  });
});
scene(at("7:like") - .1, from(8), (g, t) => {
  g.fill(["#6a3f62", "#a8575a"]);
  tableTop(g, { y: 1100 });
  const hot = at("7:hot"), j = at("7:jelly"), wob = .13 * (1 - lin(t, j, j + .9)) * wave(t, .35, 1) * lin(t, j - .05, j);
  g.oval(540, 1230, 960, 190, { fill: "#cfd6e2", shade: true, line: 10 });
  g.at({ x: 540, y: 1230, sx: 1 + wob, sy: 1 - wob + .03 * wave(t, .9), id: "jelly" }, () => {
    g.shape([[-400, 0], [-355, -330], [-215, -600], [0, -670], [215, -600], [355, -330], [400, 0], [0, 45]], { soft: true, fill: "#ffdc85", shade: "#f2b95a", line: 11 });
    g.oval(-220, -440, 80, 180, { fill: "rgba(255,255,255,.6)", line: 0 });
    g.face(20, -300, 450, { mood: ["sleepy", "joy", lin(t, j, j + .2)], look: [0, -.4], cheeks: true });
  });
  heat(g, 540, 520, 600, 340, { k: lin(t, hot - .2, hot + .1), w: 20 });
  const s = into(t, j - .35, j), back = out(t, j + .05, j + .5);
  g.at({ x: mix(1150, 830, s) + 110 * back, y: mix(420, 720, s) - 90 * back, r: -130 }, () => { g.line([[0, -70], [0, -340]], { w: 52, color: INK }); g.line([[0, -70], [0, -340]], { w: 32, color: "#dfe5ef" }); g.oval(0, 0, 130, 190, { fill: "#dfe5ef", shade: true, line: 9 }); });
});

// ---------- 8: the shell cracks ----------
const CRACK = [[600, 500], [530, 610], [640, 690], [500, 800], [610, 870], [520, 990]];
scene(from(8), from(9), (g, t) => {
  const c = at("8:cracks"), shake = 7 * lin(t, from(8), c) * (1 - lin(t, c + .3, c + .6));
  g.cam({ x: 540 + wave(t, .09, shake), y: 900, zoom: mix(1.1, 1.22, ease(t, from(8), c)) }, g => {
    cooker(g, 1.2, g => {
      kernel(g, 540, 800, 700, { id: "hero", bulge: .05 * lin(t, from(8), c), wob: shake * .7, face: { mood: ["worried", "shocked", lin(t, c - .1, c + .05)], look: [0, -1], blink: false } });
      zig(g, lin(t, c - .15, c + .12), [[560, 480], [490, 560], [590, 620], [520, 680]], 14);
      zig(g, lin(t, c - .05, c + .25), [[520, 940], [610, 990], [530, 1050], [580, 1120]], 14);
    });
  });
  impact(g, 540, 600, c, { r: 380, color: "#fff3b0", w: 24 });
});

// ---------- 9: blink, the steam escapes, the starch blows up into foam ----------
scene(from(9), at("9:all") - .05, (g, t) => {
  lab(g, "#ff8a3c", "#c0392b");
  const b = at("9:blink"), shut = t > b - .1 && t < b + .22;
  kernel(g, 540, 870, 960, { id: "hero", wob: 4, face: shut ? { mood: "sleepy", blink: false } : { mood: "scared", blink: false } });
  if (shut) for (const d of [-1, 1]) { const x = 540 + d * 123; g.oval(x, 849, 170, 130, { fill: GOLD, line: 0 }); g.line([[x - 62, 840], [x, 875], [x + 62, 840]], { w: 18, soft: true }); }
  zig(g, 1, [[570, 450], [480, 540], [590, 620], [520, 690]], 20);
});
const esc = () => at("9:escapes");
scene(at("9:all") - .05, at("9:blows") - .25, (g, t) => {
  lab(g, "#52233f", "#a8432f");
  const go = esc() - .35, k = lin(t, go, go + .3);
  cooker(g, 1.1, g => {
    kernel(g, 540, 860, 560, { id: "hero", ...squash(t, go, .2), wob: 5 * (1 - k), face: { mood: ["scared", "shocked", k], look: [0, -1], blink: false } });
    zig(g, 1, [[560, 600], [500, 660], [590, 700], [530, 760]], 14);
  }, g => {
    [[-440, -560, 135], [430, -600, 150], [-20, -700, 165], [-470, -150, 105], [460, -180, 110]].forEach(([dx, dy, r], i) => { const q = out(t, go + i * .06, go + .7 + i * .06); if (q > 0) ghost(g, 540 + dx * q, 700 + dy * q, r * (.4 + .6 * q), { mood: "joy", look: [Math.sign(dx), -1] }, { seed: i, r: dx * .06 }); });
  });
  impact(g, 540, 640, go, { r: 460, w: 28 });
});
scene(at("9:blows") - .25, from(10), (g, t) => {
  lab(g, "#3a2b55", "#8a4a62");
  const b = at("9:blows"), k1 = ease(t, b - .1, at("9:starch") + .1), k2 = ease(t, at("9:up") - .05, at("9:foam") + .25), k = .5 * k1 + .5 * k2;
  const r = mix(160, 310, k);
  g.at({ x: 540, y: 1120 - r * 1.15, r: wave(t, .6, 3 * (1 - k)), id: "foam" }, () => {
    popcorn(g, r, .55 + .45 * k + .05 * bump(t, at("9:foam"), .4), CREAM);
    for (let i = 0; i < 16; i++) { const a = rnd(i) * 7, d = r * (.35 + .9 * rnd(i + 8)); g.circle(Math.cos(a) * d, Math.sin(a) * d * .8, (20 + 40 * rnd(i + 2)) * k, { fill: "#fff3cc", line: 5 }); }
    g.face(0, 0, r * 1.25, { mood: ["shocked", "joy", lin(t, at("9:foam") - .1, at("9:foam") + .1)], look: [0, -1], cheeks: true });
  });
  husk(g, 540 - 210 - 140 * k, 1220, 1.4, -35 - 30 * k); husk(g, 540 + 210 + 140 * k, 1220, 1.4, 35 + 30 * k); husk(g, 540, 1290, .9, 180);
  for (let i = 0; i < 3; i++) ghost(g, [130, 940, 850][i], [480 - 60 * i, 640, 260][i] - 60 * lin(t, b, from(10)), 75, { mood: "joy" }, { seed: i + 3 });
});

// ---------- 10: the cold air freezes it ----------
function winter(g) { g.fill(["#4a86c9", "#bfe2f8"]); g.ground(1180, "#cfe6f8", { hill: 70, seed: 3 }); for (let i = 0; i < 8; i++) g.tree(40 + i * 150, 1230 + 30 * (i % 3), 330 + 180 * rnd(i), { kind: "pine", snow: 1, shadow: false }); g.ground(1330, "#eaf6ff", { hill: 40 }); for (let i = 0; i < 7; i++) g.tree(90 + i * 165, 1830 + 50 * (i % 2), 250, { kind: "pine", snow: 1 }); g.falling("snow", 80); }
scene(from(10), at("10:freezes") - .1, (g, t) => {
  winter(g);
  const hit = at("10:hits"), x = mix(1150, 800, ease(t, hit - .9, at("10:cold")));
  g.at({ x: 430 - 30 * bump(t, hit, .5), y: 950, ...squash(t, hit, .16), id: "foam" }, () => { popcorn(g, 280, 1, CREAM); g.face(0, 0, 350, { mood: ["joy", "cold", lin(t, hit, at("10:cold"))], look: [1, -.5] }); });
  g.at({ x, y: 430, id: "wind" }, () => { g.cloud(0, 0, 500, { fill: "#8fc4ee" }); g.face(-10, 25, 290, { mood: "angry", look: [-1, 1], talk: during(t, at("10:cold"), from(11)) }); });
  const b = lin(t, at("10:cold") - .2, at("10:cold") + .2);
  if (b > 0) for (let i = 0; i < 4; i++) g.line([[x - 190 + i * 40, 560 + i * 45], [x - 330 + i * 20, 660 + i * 80], [x - 470 + i * 25, 690 + i * 110]], { w: 18, color: "#ffffff", soft: true, draw: b });
  impact(g, 640, 700, hit, { r: 170 });
});
scene(at("10:freezes") - .1, from(11), (g, t) => {
  winter(g);
  const f = at("10:freezes"), k = ease(t, f, at("10:shape"));
  g.glow(540, 800, 700, "#ffffff", .8 * k);
  g.at({ x: 540, y: 850, s: 1 + .08 * bump(t, at("10:white"), .35), r: k < 1 ? wave(t, .15, 4 * (1 - k)) : 0, id: "pop" }, () => {
    popcorn(g, 310, .72 + .33 * pop(t, f), tint(CREAM, WHITE, lin(t, f - .1, f + .2)));
    g.face(0, 10, 370, { mood: ["cold", "joy", lin(t, at("10:crazy"), at("10:white"))], look: [0, 0], cheeks: true });
  });
  for (const [x, y, r] of [[140, 420, 80], [920, 470, 100], [130, 1180, 90], [940, 1200, 70], [540, 240, 85]]) g.flake(x, y, r * pop(t, f + x / 6000), { turn: t * 30, color: "#ffffff" });
  impact(g, 540, 850, f, { r: 560, w: 26 });
});

// ---------- 11: the kick: out of the pan ----------
function hero2(g, x, y, o = {}) {                                             // the popped hero, with legs; y = under its feet
  alive(g, { id: "pop", x, y, w: o.w || 360, h: o.w || 360, legs: o.legs ?? 90, limb: "#f2b02c", do: o.do || [], face: o.face || { mood: "joy" }, faceSize: (o.w || 360) * .66 }, g => popcorn(g, (o.w || 360) * .42));
}
scene(from(11), from(12), (g, t) => {
  const kick = at("11:kick"), j = at("11:jumps"), k = lin(t, j - .15, from(12) - .05), p = arc([420, 1150], [860, 830], k, 190);
  cooker(g, 1, g => {
    for (const [x, y, s] of [[210, 1090, .8], [700, 1100, .9]]) kernel(g, x, y, 200 * s, { face: { mood: "shocked", look: [0, -1] } });
    husk(g, 420, 1110, .9, 10);
  }, g => {
    g.at({ r: 0 }, () => hero2(g, p[0], p[1], { w: 400, do: [crouch(ease(t, from(11), kick) * (1 - lin(t, kick, kick + .15))), cheer(lin(t, j, j + .2), t)] }));
    impact(g, 420, 1150, kick, { r: 280, color: "#fff3b0", w: 22 });
    if (t > j - .1) g.line([[420, 940], [p[0] - 160, p[1] - 110], [p[0] - 120, p[1] - 130]], { w: 14, color: "#ffffff", dash: [30, 26], soft: true });
  });
});

// ---------- 12: the ones that never pop ----------
function duds(g, t, main) {
  g.fill(["#2a3046", "#414a66"]); g.oval(540, 1000, 1500, 1300, { fill: "#4b5576", line: 0 }); g.oval(540, 1060, 1200, 950, { fill: "#414a66", line: 0 });
  for (const [x, y, s, r] of [[170, 520, 1, -30], [900, 420, .8, 40], [950, 1220, 1.1, 70], [130, 1240, .9, -70]]) kernel(g, x, y, 260 * s, { r, face: { mood: "sad", look: [x < 540 ? 1 : -1, .2] } });
  husk(g, 850, 690, .8, 40); husk(g, 180, 850, .7, -130);
  main();
}
scene(from(12), from(13), (g, t) => {
  const z = mix(1, 1.18, ease(t, from(12), at("12:pop")));
  g.cam({ x: 540, y: 880, zoom: z }, g => duds(g, t, () => kernel(g, 540, 930, 560, { id: "dud", face: { mood: ["sleepy", "sad", lin(t, at("12:never") - .2, at("12:never"))], look: [0, -.6] } })));
  const q = pop(t, at("12:pop") - .3); if (q > .2) g.text("?", 540, 390, { size: 330 * q, color: "#ffd84d", edge: INK, over: true });
});

// ---------- 13: a tiny crack, and the steam left in silence ----------
const TINY = [[620, 480], [590, 540], [635, 585], [600, 650]];
scene(from(13), at("13:and") - .1, (g, t) => {
  const c = at("13:crack");
  duds(g, t, () => {
    kernel(g, 540, 870, 820, { id: "dud", face: { mood: "worried", look: [.4, -1] } });
    g.line(TINY, { w: 8, color: INK });
  });
  const k = pop(t, c - .35);
  if (k > 0) { g.line([[880, 780], [1010, 940]], { w: 60, color: INK }); g.line([[880, 780], [1010, 940]], { w: 38, color: "#c47f4f" });
    g.lens(800, 650, 210 * Math.min(1.1, k), g => { g.circle(0, 0, 240, { fill: GOLD, line: 0 }); zig(g, 1, [[20, -170], [-45, -70], [40, 10], [-30, 90], [10, 170]], 18); }, { to: [615, 560], ink: "#cfd6e2", w: 30 }); }
});
scene(at("13:and") - .1, TIMES.length, (g, t) => {
  const l = at("13:lost"), sh = at("13:silence"), k = ease(t, l - .15, sh), empty = lin(t, l, sh);
  duds(g, t, () => {
    kernel(g, 410, 950, 620, { id: "dud", sx: 1 - .06 * empty, sy: 1 - .1 * empty, face: { mood: ["worried", "sleepy", empty], look: [.3, -.5] } });
    g.line([[480, 670], [458, 712], [492, 745], [466, 792]], { w: 9, color: INK });
    if (t > l - .2) { const x = mix(485, 800, k), y = mix(680, 370, k);
      g.line([[480, 690], [mix(480, x, .5) - 70, mix(690, y, .5)], [x - 20, y + 180]], { w: 14, color: "rgba(216,238,255,.7)", soft: true, draw: lin(t, l - .2, l + .3) });
      ghost(g, x, y, 20 + 110 * out(t, l - .2, l + .4), { mood: "happy", look: [-1, .5] }, { id: "steam1", a: lin(t, l - .2, l + .15) });
      if (k > .5) { g.circle(x + 5, y + 82, 24, { fill: STEAM, line: 7 }); g.line([[x + 5, y + 82], [x + 5, y + 18]], { w: 40, color: INK }); g.line([[x + 5, y + 82], [x + 5, y + 18]], { w: 25, color: STEAM }); } }
  });
  const peek = out(t, at("13:their") - .1, at("13:their") + .4);
  g.at({ x: mix(1300, 910, peek), y: 1170, r: -14 }, () => { popcorn(g, 130); g.face(0, 10, 180, { mood: ["calm", "sad", lin(t, sh - .3, sh)], look: [-1, -.2], cheeks: true }); });
});

change(from(2), through(540, 870, 70));
