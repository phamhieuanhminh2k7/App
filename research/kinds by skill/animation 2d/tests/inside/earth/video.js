// one cause after the other: heat -> water -> steam -> wheel -> magnet -> current -> lamp. A globe cut open, then one wide world the camera travels through
const R0 = 390, GX = 430, GY = 800, A0 = -62 * Math.PI / 180, A1 = 38 * Math.PI / 180;
const sector = p => { p.moveTo(GX, GY); p.arc(GX, GY, R0, A0, A1); p.closePath(); };
function globe(g) { g.circle(GX, GY, R0, { fill: "#3f97dd", shade: true }); g.inside(c => c.arc(GX, GY, R0 - 3, 0, 7), g => { g.shape([[80, 560], [230, 440], [400, 470], [430, 590], [330, 640], [300, 760], [200, 800], [120, 700]], { soft: true, fill: "#64b85a", line: 6 }); g.shape([[230, 900], [340, 860], [400, 960], [360, 1120], [290, 1180], [240, 1050]], { soft: true, fill: "#64b85a", line: 6 }); g.shape([[560, 480], [760, 520], [840, 700], [720, 800], [640, 700], [540, 640]], { soft: true, fill: "#64b85a", line: 6 }); g.shape([[560, 1040], [690, 990], [740, 1090], [620, 1160]], { soft: true, fill: "#64b85a", line: 6 }); }); }
function space(g, t) {
  wide(g, ["#141c44", "#2a2f6b"]); for (let i = 0; i < 90; i++) g.circle(rnd(i) * W, rnd(i + 200) * H, 3 + 4 * rnd(i + 3) + wave(t, 2, 1.2, rnd(i)), { fill: "#fff6d8", line: 0 });
  const k = ease(t, at("cut") + .1, at("open") + .5), hot = ease(t, at("glows") - .2, at("glows") + .3); g.at({ y: wave(t, 5, 8), id: "globe" }, () => {
    g.glow(GX, GY, 640, "#7fc4ff", .35); globe(g);
    cutaway(g, { hole: sector, box: [GX, GY - R0, GX + R0, GY + R0 * .65], k, how: "slide", to: [380, -520], turn: 34, front: globe, deep: 26,
      inside: g => { g.circle(GX, GY, R0, { fill: "#8a5a3c", line: 0 }); [[.93, "#c2452d"], [.8, "#e2572f"], [.62, "#f0792f"], [.44, "#ffa62b"], [.24, "#ffe07a"]].forEach(([u, f], i) => g.circle(GX, GY, R0 * u + (i > 1 ? wave(t, 2, 4, i / 4) : 0), { fill: f, line: i === 0 || i > 2 ? 6 : 0 })); for (let i = 0; i < 9; i++) { const a = mix(A0, A1, (i + .5) / 9), d = R0 * (.5 + .28 * ((t * .25 + rnd(i)) % 1)); g.circle(GX + Math.cos(a) * d, GY + Math.sin(a) * d, 9 + 8 * rnd(i + 5), { fill: "#ffc35a", line: 0 }); } } });
    if (hot) g.glow(GX + 60, GY, 420 + wave(t, 1.4, 30), "#ffd36b", .75 * hot); [["crust", .965, -.62], ["mantle", .72, -.08], ["core", .2, .1]].forEach(([n, u, a]) => pin(g, n, GX + Math.cos(a) * R0 * u, GY + Math.sin(a) * R0 * u)); g.face(GX - 200, GY + 30, 230, { mood: k > .3 ? ["shocked", "happy", hot] : "calm", look: [k, 0], cheeks: true });
  });
}
// ---------- the world: ground at y 1250, the cave at y 2550, the house at x 2400 ----------
const CAVE = [[250, 2480], [330, 2390], [520, 2400], [700, 2360], [840, 2440], [860, 2600], [760, 2740], [560, 2720], [380, 2770], [240, 2660]];
const DOWN = track([[890, 1150], [890, 1500], [870, 2100], [800, 2300], [760, 2440]]), UP = track([[330, 2440], [280, 2300], [205, 2050], [190, 1600], [190, 1130]]), LINE = track([[1034, 780], [1130, 670], [1380, 610], [1740, 660], [2080, 600], [2330, 640], [2400, 760]]);
const spin = t => gone(t, [0, 0], [at("hits") + .15, 0], [at("wheel") + .4, 170], [99, 170]);
function machine(g, t) {
  g.rect(540, 905, 940, 620, { fill: ["#40508a", "#5b6cab"], line: 0 }); for (let i = 0; i < 6; i++) g.line([[70, 650 + i * 100], [1010, 650 + i * 100]], { w: 4, color: "rgba(20,24,60,.2)" });
  const s = spin(t), A = { x: 390, y: 890, r: 87, teeth: 12, turn: s, fill: "#e8604c" }, B = { x: 390 + 87 + 145, y: 890, r: 145, teeth: 20, fill: "#f0a63a", arms: 4 }; B.turn = driven(A, B); const live = lin(t, at("magnet") - .2, at("magnet") + .3);
  g.at({ x: A.x, y: A.y, r: s }, () => { for (let i = 0; i < 10; i++) g.at({ r: i * 36 }, () => g.shape([[60, -16], [195, -34], [212, 0], [196, 26], [60, 16]], { soft: true, fill: "#cfd9ea", shade: false })); g.circle(0, 0, 100, { fill: "#a9b6d0" }); });
  g.rect(190, 1165, 92, 130, { fill: "#8793ad", shade: true }); puffs(g, [[190, 1110], [190, 900], [250, 720], [420, 650], [640, 690]], { n: 18, r: 40, moved: gone(t, [0, 520]), upTo: ease(t, at("steam", 2) - .3, at("hits") + .3) });
  g.rect(870, 890, 170, 400, { fill: "#7a88b8", round: 22 }); for (let i = 0; i < 8; i++) g.rect(870, 730 + i * 46, 196, 32, { fill: tint("#c9743a", "#ffd84d", live * (.55 + .45 * Math.sin(t * 12 - i))), round: 16 }); g.line([[A.x, A.y], [A.x, 1205]], { w: 0.01 }); gear(g, A); gear(g, B); 
  g.at({ x: B.x, y: B.y, r: B.turn }, () => { g.rect(-58, 0, 116, 62, { fill: "#e34b4b" }); g.rect(58, 0, 116, 62, { fill: "#4d84e0" }); g.text("N", -66, 0, { size: 46, color: "#fff", quiet: true }); g.text("S", 66, 0, { size: 46, color: "#fff", quiet: true }); }); pin(g, "magnet", B.x, B.y - 10); pin(g, "coil", 870, 1080); impact(g, 215, 960, at("hits"), { r: 230, n: 10, w: 20, long: .5 }); if (live > 0) for (const d of [-1, 1]) bolt(g, [766, 890 + d * 40], [812, 890 + d * 110], { w: 7 * live, seed: d + 2, n: 5 });
  g.line([[960, 760], [990, 740], [1016, 780]], { w: 30, soft: true }); g.line([[960, 760], [990, 740], [1016, 780]], { w: 16, soft: true, color: tint("#5a4a50", "#ffd84d", live) });
  g.rect(540, 1208, 940, 30, { fill: "#38426b", line: 0 });
}
function plantFront(g) { g.rect(540, 905, 980, 640, { fill: "#d9785a", line: 0 }); for (let y = 0; y < 11; y++) for (let x = 0; x < 9; x++) if (rnd(y * 13 + x) > .45) g.rect(100 + x * 118 + (y % 2) * 50, 630 + y * 56, 84, 26, { fill: "#c4644a", round: 6, line: 0 }); g.circle(540, 840, 120, { fill: "#fbe9c8" }); g.at({ x: 540, y: 905 }, () => flame(g, 0, 0, 140)); g.rect(540, 1130, 190, 170, { fill: "#6b3f3a", round: 16 }); }
function world(g, t) {
  const cam = keys(t, [at("pump") + .1, [540, 960]], [at("there") + .1, [540, 2500]], [at("comes") + .1, [540, 2550]], [till("steam") + .1, [540, 1000]], [at("current") - .1, [540, 960]], [at("lamp") - .1, [2380, 960]]);
  wide(g, ["#33407c", "#e8956c"]); g.at({ x: mix(860, 640, lin(cam[0], 540, 2380)), y: 300 - (cam[1] - 960) * .9 }, () => { g.glow(0, 0, 220, "#fff3c4", .5); g.circle(0, 0, 84, { fill: "#fff3c4", shade: "#f0d99a" }); g.circle(-24, -20, 14, { fill: "#ecd694", line: 0 }); g.circle(16, 26, 20, { fill: "#ecd694", line: 0 }); }); g.cam({ x: cam[0], y: cam[1], zoom: 1 }, () => {
    for (let i = 0; i < 40; i++) g.circle(rnd(i) * 3900 - 600, rnd(i + 90) * 700, 4, { fill: "#ffeec4", line: 0 }); for (let i = 0; i < 6; i++) g.shape([[-700 + i * 650, 1260], [-380 + i * 650, 900 + 120 * rnd(i)], [0 + i * 650, 1260]], { soft: false, fill: "#7a5f94", line: 0 });
    g.rect(1200, 2500, 4200, 2500, { fill: ["#6a8f4e", "#7d5a43", "#6d4038", "#8d3b2c", "#d6502b"], line: 0 }); g.rect(1200, 1262, 4200, 40, { fill: "#8fbf5c", line: 0 }); g.line([[-900, 1244], [3300, 1244]], { w: 7 });
    for (let i = 0; i < 110; i++) { const y = 1330 + rnd(i + 60) * 1700, x = -300 + rnd(i) * (y < 1950 ? 3400 : 1700); g.oval(x, y, 40 + 60 * rnd(i + 7), 26 + 30 * rnd(i + 8), { fill: "rgba(35,18,30,.20)", line: 0 }); }
    if (cam[1] > 1500) { heat(g, 540, 3240, 1050, 420, { n: 9, w: 18, wide: 24, color: "#ffc04a" }); }
    const k = lin(t, at("water"), at("there") + .15), fill = ease(t, at("there"), at("comes") - .05), b = ease(t, at("comes") - .3, at("comes") + .25), up = lin(t, at("comes") + .1, till("steam") + .1);
    pipe(g, DOWN, { w: 70, wall: 13, color: "#9aa7bd", full: k, moved: t * 520, empty: "#3a3650" }); pipe(g, UP, { w: 70, wall: 13, color: "#c9775a", full: 0, empty: "#5b3440" });
    if (cam[1] > 1100) { level(g, CAVE, { soft: true, k: .68 * fill - .12 * b, boil: b, glass: "#4a2226", color: tint("#3d9be9", "#9fd4f5", b * .5) }); g.glow(540, 2800, 420, "#ff7a30", .5); if (b > 0) for (const x of [700, 560, 430]) puffs(g, [[x, 2540], [mix(x, 330, .6), 2465], [330, 2420]], { n: 7, r: 32, moved: t * 190 + x, a: .9 * b }); }
    if (up > 0) puffs(g, UP, { n: 34, r: 27, start: .9, moved: t * 900, upTo: up }); pin(g, "hot", 930, 2700);
    // the plant
    g.shape([[20, 600], [90, 470], [990, 470], [1060, 600]], { fill: "#4a4f7d" }); g.rect(540, 905, 980, 640, { fill: "#d9785a", shade: true }); g.rect(890, 1215, 130, 80, { fill: "#9aa7bd", round: 14 });
    cutaway(g, { hole: p => p.rect(70, 595, 940, 620), box: [70, 595, 1010, 1215], k: ease(t, at("steam", 2) - .35, at("steam", 2) + .3), how: "doors", back: "#b7614a", front: plantFront, inside: g => machine(g, t) });
    // the house, open like a doll's house
    const lit = t >= at("lights") ? .75 + .25 * spring(t, at("lights"), .7) : 0, on = lin(t, at("pushes"), at("lights") - .02); for (const x of [1380, 2080]) { g.rect(x, 940, 34, 640, { fill: "#7a5238" }); g.rect(x, 650, 190, 24, { fill: "#7a5238" }); }
    g.shape([[1980, 640], [2400, 330], [2820, 640]], { fill: "#5a4a86" }); g.rect(2400, 940, 720, 610, { fill: tint("#3a3f6e", "#ffe2a0", lit) }); g.rect(2590, 850, 170, 190, { fill: "#33407c", round: 10 }); g.rect(2400, 1210, 720, 70, { fill: tint("#4b3f63", "#b9763f", lit) });
    g.person({ id: "bob", x: 2230, y: 1200, h: 430, shirt: tint("#4d9a7c", "#22304a", .4 * (1 - lit)), skin: tint("#f2c39b", "#33406e", .4 * (1 - lit)), handR: lit ? [.3, .85] : null, handL: lit ? [-.3, .85] : null, face: { mood: lit ? "joy" : "sad", look: [.6, -.7] } });
    g.person({ id: "cat", x: 2600, y: 1200, h: 330, shirt: tint("#e8604c", "#22304a", .4 * (1 - lit)), skin: tint("#d99a6c", "#33406e", .4 * (1 - lit)), hair: "#2b2530", face: { mood: lit ? "happy" : "sleepy", look: [-.7, -.7] } });
    wire(g, LINE, { w: 16, on, color: "#5a4a50", moved: t * 900 }); if (lit) g.glow(2400, 840, 560 * lit, "#fff0a0", .5); g.circle(2400, 830, 58, { fill: tint("#8d93b5", "#fff3a0", lit) }); g.rect(2400, 772, 50, 40, { fill: "#4a4f7d", round: 8 }); if (lit) impact(g, 2400, 830, at("lights"), { r: 230, n: 12, w: 18, color: "#fff3a0", long: .5 });
  });
}
const E1 = () => [from(2) - .35, from(2) + .45];
scene(0, E1()[1], (g, t) => { const k = ease(t, ...E1()); dive(g, { k, x: GX + Math.cos(-.95) * R0, y: GY + Math.sin(-.95) * R0, r: 56, ring: pop(t, E1()[0] - .35, .3), outer: g => space(g, t), inner: g => world(g, t) }); const a = i => lin(t, at("open") + .2 + i * .22, at("open") + .6 + i * .22) * (1 - lin(t, E1()[0] - .22, E1()[0])); if (k <= 0) [["crust", [880, 440]], ["mantle", [900, 650]], ["core", [900, 1080]]].forEach(([n, p], i) => tag(g, n, n, { at: p, k: a(i) })); });
scene(E1()[1], TIMES.length, (g, t) => { world(g, t); if (t < at("comes") + .5) tag(g, "hot rock", "hot", { at: [850, 1300], k: lin(t, at("there") - .1, at("there") + .3) * (1 - lin(t, at("comes") + .3, at("comes") + .5)) }); if (t > at("magnet") - .2 && t < at("current") - .1) { tag(g, "magnet", "magnet", { at: [600, 540], k: lin(t, at("magnet") - .1, at("magnet") + .3) }); } });
