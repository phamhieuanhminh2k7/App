// the whole tree, one of its pipes, the cells of a leaf: three full pictures, joined by dives
const BARK = "#8a5a3c", FRZ = () => at("freezes"), POPS = () => at("snaps") + .05, HOLE = [[425, 800], [655, 800], [665, 1240], [415, 1240]];
const cold = t => ease(t, FRZ() - .2, FRZ() + .8);
function treeView(g, t) {
  const w = cold(t); g.fill([tint("#7cc7f0", "#6f93c4", w), tint("#e3f4f2", "#dfe8f6", w)]); g.cloud(180, 260, 300, { line: 0 }); g.cloud(960, 480, 260, { line: 0 });
  g.ground(1130, tint("#a8d8a0", "#c9d8ea", w), { hill: 60, seed: 4 }); g.ground(1290, tint("#74bd62", "#f4f8ff", w), { hill: 26, seed: 2 }); g.shadow(540, 1345, 760);
  for (let i = 0; i < 26; i++) { const x = rnd(i) * W, y = 1400 + rnd(i + 50) * 480; g.line([[x - 10, y - 26], [x, y], [x + 12, y - 30]], { w: 8, color: tint("#4f9a48", "#c3d3e8", w), soft: true }); }
  g.at({ x: 540, y: 1340, id: "tree" }, () => {
    for (const d of [-1, 1]) g.shape([[d * 90, -640], [d * 330, -830], [d * 350, -800], [d * 130, -540]], { fill: BARK });
    g.shape([[-250, 10], [-170, -90], [-150, -640], [150, -640], [170, -90], [250, 10], [120, -14], [0, 14], [-120, -14]], { fill: BARK, shade: true });
    for (const [x, y, h] of [[-118, -430, 90], [-128, -230, 70], [128, -520, 70], [-60, -590, 40], [60, -585, 46]]) g.line([[x, y], [x + 6, y + h / 2], [x, y + h]], { w: 7, color: dark(BARK, .35), soft: true });
    const p = []; for (let i = 0; i < 13; i++) { const a = i / 13 * 6.283; for (const [q, z] of [[-.2, .93], [0, 1.05], [.2, 1.0]]) p.push([Math.cos(a + q) * 480 * z + wave(t, 5, 5, i / 5), -905 + Math.sin(a + q) * 345 * z]); } g.shape(p, { soft: true, fill: "#3e9b57", shade: true });
    for (let i = 0; i < 16; i++) g.oval((rnd(i + 4) - .55) * 780, -905 + (rnd(i + 17) - .62) * 520, 80, 42, { fill: "#5db56c", line: 0 }); if (w) g.shape([[-440, -1010], [-330, -1180], [-90, -1255], [180, -1235], [380, -1110], [440, -985], [330, -1060], [200, -1090], [60, -1130], [-90, -1095], [-250, -1080]], { soft: true, fill: `rgba(255,255,255,${w})`, line: 0 });
    const o = ease(t, at("open") - .1, at("open") + .25); g.face(0, -870, 420, { mood: w > 0 ? "cold" : ["happy", "shocked", o * (1 - ease(t, 2.4, 2.8) * .5)], look: [0, o], cheeks: true });
  });
  cutaway(g, { hole: HOLE, k: ease(t, at("cut") + .2, at("open") + .45), how: "peel", back: "#d8a56e", front: g => { g.rect(540, 1020, 300, 500, { fill: BARK, line: 0 }); for (const [x, y] of [[470, 860], [600, 900], [520, 1080], [620, 1120], [455, 1150]]) g.line([[x, y], [x + 6, y + 45], [x, y + 85]], { w: 7, color: dark(BARK, .35), soft: true }); },
    inside: g => { g.rect(540, 1020, 300, 500, { fill: "#d8a56e", line: 0 }); for (let i = 0; i < 6; i++) { const x = 446 + i * 38; pipe(g, [[x, 1260], [x, 780]], { w: 20, wall: 4, line: 3, color: "#a56a3c", moved: t * 190 + i * 33, liquid: tint("#3d9be9", "#a9d4ef", w) }); } } });
  if (w) g.falling("snow", 50);
}
function pipeView(g, t) {
  const w = cold(t), mv = gone(t, [0, 300], [FRZ(), 300], [FRZ() + .7, 0]), sn = POPS(), blue = tint("#3d9be9", "#86bfe8", w), big = keys(t, [at("bubbles") - .1, 0], [at("grow") + .1, .62], [sn, .95]), s = out(t, sn, sn + .5), fly = s;
  g.fill([tint("#c58a55", "#a88f8c", w), tint("#a96f40", "#8d7b85", w)]); for (let i = 0; i < 70; i++) { const x = 232 + rnd(i) * 616, y = rnd(i + 7) * H; if (Math.abs(x - 540) > 250) g.oval(x, y, 16, 60, { fill: "rgba(70,36,20,.22)", line: 0 }); }
  for (const x of [66, 1014]) pipe(g, [[x, H + 40], [x, -40]], { w: 230, wall: 26, color: "#8f5a33", liquid: blue, moved: mv * .8 + x });
  const T = pipe(g, [[540, H + 40], [540, -40]], { w: 430, wall: 34, color: "#8f5a33", liquid: blue, moved: mv }); pin(g, "wall", 325 - 17, 560); const way = track([[540, 2140], [505, 1700], [575, 1250], [505, 800], [575, 350], [540, -220]]);
  stream(g, [[540, H], [540, 0]], { n: 16, spread: 190, moved: mv * 1.2, size: 11, color: "rgba(255,255,255,.6)" });
  const at0 = .545, mood = t < FRZ() ? "happy" : t < at("bubbles") ? "cold" : "scared"; chain(g, way, { n: 9, moved: mv * .8 + 40, at: at0, snap: fly, gap: 330, strain: big, w: 34, draw: (g, i, k, side) => molecule(g, side * wave(t * (1 + s), .5, 4) * w, 0, 84, { r: wave(t, 2.4, 7, i / 9) + side * s * 26 * (rnd(i) + .4), face: { mood: s > 0 ? "shocked" : mood, look: [0, t < FRZ() ? -1 : -side], seed: i } }) });
  if (big > 0) { const p = way.place(at0), shake = t < sn ? wave(t, .11, 5) * big : 0; bubble(g, p[0] * .3 + 540 * .7 + shake, p[1], 205 * big + 20 * bump(t, sn, .3)); pin(g, "air", 540 + 60, p[1] + 40); impact(g, 540, p[1], sn, { r: 460, n: 13, w: 22, color: "#ffe14d" }); }
  if (w) { for (const [x, y, d, q] of [[-10, 330, 10, 3], [1090, 1180, 185, 5], [-10, 1650, -15, 8], [1090, 240, 160, 9]]) crystal(g, x, y, { k: w, r: 250, dir: d, spread: 130, n: 6, seed: q }); }
}
const ICE = [[-20, 420, 14, 640, 1], [1100, 900, 187, 720, 2], [420, 1960, -82, 560, 3]];
const needles = (t) => { const a = at("needles") - .1, b = at("stab") + .5; return ICE.map(([x, y, dir, r, seed], i) => ({ x, y, dir, r, seed, n: 6, spread: 62, fat: .11, k: .42 * out(t, a + i * .1, a + .5 + i * .1) + .58 * ease(t, at("stab") - .15 + i * .12, b + i * .12) })); };
function cellView(g, t) {
  const N = needles(t), lines = N.flatMap(n => tipsOf(n).map(p => [[n.x, n.y], p]));
  const F = { 13: 1, 25: 2, 31: 3, 38: 4, 45: 5, 50: 6 }; cells(g, { size: 250, seed: 4, state: (i, x, y) => { const h = hurtBy(lines, x, y, 105); return { hurt: h, push: h ? [wave(t, .16, 5) * h * (1 - h), 0] : null, face: F[i] ? { mood: h > .5 ? "sad" : t > at("needles") ? "scared" : "happy", look: x < 540 ? [-1, 0] : [1, 0], seed: i } : null }; } });
  for (const n of N) crystal(g, n.x, n.y, n); lines.forEach(([a, p], i) => { const s = at("stab") + .2 + rnd(i) * .3; impact(g, ...p, s, { r: 80, n: 7, w: 9 }); for (let j = 0; j < 3; j++) { const k = lin(t, s + j * .12, s + .9 + j * .12); if (k > 0 && k < 1) g.at({ x: p[0] + (rnd(i * 3 + j) - .5) * 150 * k, y: p[1] - 90 * k + 300 * k * k, a: 1 - k }, () => g.drop(0, 0, 15)); } }); pin(g, "ice", N[0].x + 150, N[0].y + 45);
}
const D1 = () => [at("tiny"), till("pipes") + .3], D2 = () => [at("4:in") - .55, at("4:in") + .35], D3 = () => [at("leaves") + .1, at("leaves") + 1];
scene(0, from(2) + .3, (g, t) => { const [a, b] = D1(); dive(g, { k: ease(t, a, b), x: 522, y: 1010, r: 52, ring: pop(t, at("thousands")), outer: g => treeView(g, t), inner: g => pipeView(g, t) }); });
scene(from(2) + .3, D2()[0], (g, t) => { pipeView(g, t); if (t < at("freezes")) tag(g, "xylem", "wall", { at: [190, 330], k: during(t, at("water"), at("freezes") - .1, .4) }); else if (t > at("bubbles")) tag(g, "air", "air", { at: [890, 1130], k: lin(t, at("grow"), at("grow") + .4) }); });
scene(D2()[0], to(4), (g, t) => { const k = ease(t, ...D2()), j = ease(t, ...D3()); if (k < 1) dive(g, { k: 1 - k, x: 522, y: 1010, r: 52, outer: g => treeView(g, t), inner: g => pipeView(g, t) }); else { dive(g, { k: j, x: 800, y: 330, r: 60, ring: pop(t, D3()[0] - .3, .3), outer: g => treeView(g, t), inner: g => cellView(g, t) }); if (j >= 1) tag(g, "ice", "ice", { at: [330, 190], k: lin(t, at("ice"), at("ice") + .4) }); } });
