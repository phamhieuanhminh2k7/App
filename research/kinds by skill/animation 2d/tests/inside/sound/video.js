// a wave touches a drum, the drum shakes a nerve, the nerve lights the brain; then a level that rises in a body
const HAIR = "#3a2540", SKIN = "#e9b08a", TOP = "#3a9d8f";
const go = t => gone(t, [0, 430]), HIT = () => at("hits");
function meadow(g, t) {
  wide(g, ["#8fd3ee", "#fdf0cf"]); g.cloud(260 + t * 8, 300, 330, { line: 0 }); g.cloud(850 + t * 5, 480, 240, { line: 0 }); g.ground(1130, "#a9d98a", { hill: 70, seed: 5 }); g.ground(1280, "#74bd62", { hill: 24, seed: 2 }); for (let i = 0; i < 26; i++) { const x = rnd(i) * W, y = 1400 + rnd(i + 50) * 480; g.line([[x - 10, y - 26], [x, y], [x + 12, y - 30]], { w: 8, color: "#4f9a48", soft: true }); }
  const s = lin(t, at("shout") - .1, at("shout") + .1), loud = s * (.7 + .3 * Math.sin(t * 17)); air(g, -30, 800, 1140, 640, { moved: t * 520, long: 180, size: 28, start: 320, front: 330 + 520 * (t - at("shout")), step: 42 }); bows(g, 300, 850, { n: 3, r: 470, open: 62, since: at("shout"), speed: 1.1 });
  g.shadow(190, 1335, 300); g.shadow(890, 1335, 300); g.person({ id: "boy", x: 180, y: 1335, h: 640, shirt: "#e8604c", turn: 1, lean: 9 * s, handR: s ? [.38, .62] : null, handL: s ? [-.26, .56] : null, face: { mood: "joy", talk: loud * 1.6, look: [1, 0] } });
  g.person({ id: "girl", x: 880, y: 1335, h: 640, shirt: TOP, hair: HAIR, skin: SKIN, long: true, turn: -1, face: { mood: ["calm", "shocked", ease(t, at("wave") - .2, at("wave") + .1)], look: [-1, 0] } }); ear(g, 775, 850, 50);
}
function ear(g, x, y, r) { g.oval(x, y, r * 1.1, r * 1.6, { fill: SKIN }); g.line([[x + r * .2, y - r * .4], [x - r * .25, y - r * .1], [x + r * .1, y + r * .35]], { w: 6, soft: true, color: dark(SKIN, .4) }); }
const NERVE = track([[880, 860], [960, 660], [900, 420], [980, 160], [940, -200]]);
function inEar(g, t) {
  wide(g, ["#f0a58f", "#d9776e"]); for (let i = 0; i < 60; i++) g.oval(-500 + rnd(i) * 2100, -100 + rnd(i + 8) * 2100, 60 + 60 * rnd(i + 4), 40, { fill: "rgba(150,40,60,.13)", line: 0 });
  g.cam({ x: 680, y: 975, zoom: 1.35 }, () => inEar2(g, t)); }
function inEar2(g, t) {
  const hit = HIT(), sh = lin(t, at("shakes") - .15, at("shakes") + .1), amp = (t < hit ? 0 : 26 * Math.exp(-(t - hit) * 2.2) + 12) + 34 * sh * (1 - .5 * lin(t, at("sparks"), at("sparks") + 1)), d = amp * Math.sin((t - hit) * 34);
  const canal = [[-700, 640], [-200, 700], [150, 760], [420, 770], [600, 730], [600, 1130], [400, 1090], [150, 1110], [-200, 1200], [-700, 1300]]; g.shape(canal, { fill: ["#8d3f4e", "#b05a5f"] }); g.shape([[610, 740], [760, 680], [930, 720], [1000, 880], [940, 1060], [780, 1140], [610, 1120]], { soft: true, fill: "#7a3448" });
  g.inside(c => trace(c, canal), g => air(g, -600, 935, 1230, 480, { moved: t * 520, long: 230, size: 34, step: 46, dot: 10, color: "#ffd9b8", tight: "#ffb03a", front: 1230 + (t - hit) * 900 }));
  for (let i = 0; i < 7; i++) g.line([[60 + i * 70, 757], [70 + i * 70 + wave(t, 1.4, 5, i / 7), 800]], { w: 8, color: "#5a2a35", soft: true });
  g.line([[600 + d, 930], [700 + d * .8, 860], [760 + d * .6, 900]], { w: 48, color: LOOK.ink }); g.line([[600 + d, 930], [700 + d * .8, 860], [760 + d * .6, 900]], { w: 34, color: "#fff1dc" });
  g.shape([[600, 735], [592 + d * .7, 830], [586 + d * 1.25, 930], [592 + d * .7, 1030], [600, 1125], [622, 1125], [614 + d * .7, 1030], [608 + d * 1.25, 930], [614 + d * .7, 830], [622, 735]], { soft: true, fill: "#ffd34f" }); pin(g, "drum", 604 + d * .3, 1050); if (sh) for (const s of [-1, 1]) for (const y of [820, 1040]) g.at({ a: sh * .9 }, () => g.line([[604 + s * 60, y - 40], [604 + s * 78, y], [604 + s * 60, y + 40]], { w: 10, color: "#fff3c4", soft: true }));
  const on = lin(t, at("sparks") - .15, at("sparks") + .3); wire(g, NERVE, { w: 40, color: "#f7c9a0", on, moved: t * 1100, n: 9 }); const q = []; for (let i = 0; i <= 60; i++) { const a = i / 60 * Math.PI * 4.6 + 3, r = 128 * (1 - i / 66); q.push([860 + Math.cos(a) * r + d * .3, 900 + Math.sin(a) * r]); } g.line(q, { w: 66, color: LOOK.ink }); g.line(q, { w: 52, color: tint("#e2b7f0", "#ffe14d", on * .6) }); g.line(q, { w: 8, color: "#b57fd0" });
  impact(g, 590, 930, hit, { r: 260, n: 11, w: 20 }); if (on > 0 && on < 1) impact(g, 880, 800, at("sparks") - .1, { r: 230, n: 9, w: 16, color: "#ffe14d" });
}
const HX = 560, HY = 860, HR = 390;
function brain(g, t, lit) { const p = []; for (let i = 0; i < 11; i++) { const a = i / 11 * 6.283; for (const [q, z] of [[-.19, .94], [0, 1.06], [.19, 1]]) p.push([HX + Math.cos(a + q) * 285 * z, 700 + Math.sin(a + q) * 180 * z]); } g.shape(p, { soft: true, fill: tint("#ee8fa6", "#ffd84d", lit * .75), shade: true }); const F = [[[330, 640], [420, 600], [430, 700], [350, 730]], [[470, 560], [500, 650], [440, 760], [520, 830]], [[560, 530], [575, 640], [550, 750], [565, 870]], [[640, 560], [700, 640], [630, 700], [690, 800]], [[750, 600], [770, 690], [720, 740], [790, 770]]]; for (const f of F) g.line(f, { w: 12, soft: true, color: tint("#b8506e", "#c77a1a", lit) }); }
function head(g, t) {
  wide(g, ["#5d6fc0", "#a9b8ee"]); for (let i = 0; i < 5; i++) g.circle(HX, HY, 520 + i * 190 + wave(t, 4, 14, i / 5), { fill: null, line: 40, ink: "rgba(255,255,255,.07)" });
  const lit = lin(t, at("brain"), at("brain") + .25), k = ease(t, at("race") - .35, at("up") + .15); g.oval(HX, HY + 230, HR * 2.35, HR * 2.6, { fill: HAIR }); g.shape([[HX - 130, 1180], [HX + 130, 1180], [HX + 150, 1420], [HX + 420, 1500], [HX + 520, 2150], [HX - 560, 2150], [HX - 440, 1500], [HX - 150, 1420]], { fill: TOP, soft: true }); g.shape([[HX - 120, 1150], [HX + 120, 1150], [HX + 135, 1400], [HX, 1450], [HX - 135, 1400]], { soft: true, fill: SKIN }); ear(g, HX - HR + 8, 940, 95); g.circle(HX, HY, HR, { fill: SKIN, shade: true });
  const skull = p => { p.moveTo(HX - 345, 815); p.bezierCurveTo(HX - 330, 400, HX + 330, 400, HX + 345, 815); p.quadraticCurveTo(HX, 935, HX - 345, 815); }, hair = g => { g.circle(HX, HY, HR, { fill: HAIR, line: 0 }); g.line([[HX - 200, 640], [HX - 60, 560], [HX + 120, 560]], { w: 16, soft: true, color: light(HAIR, .2) }); };
  cutaway(g, { hole: skull, box: [HX - 345, 480, HX + 345, 900], k, how: "slide", to: [330, -470], turn: 38, front: hair, inside: g => { g.circle(HX, HY, HR, { fill: "#5a2f52", line: 0 }); brain(g, t, lit); } }); if (lit) g.glow(HX, 700, 430 + wave(t, .5, 30), "#ffe14d", .55 * lit);
  const on = ease(t, at("race") + .1, at("brain")); if (k > .3) g.at({ a: lin(k, .3, .6) }, () => wire(g, [[HX - HR + 20, 930], [HX - 300, 850], [HX - 250, 800], [HX - 130, 740], [HX - 20, 700]], { w: 24, color: "#f7c9a0", on, moved: t * 900, n: 6 })); if (lit) impact(g, HX - 20, 700, at("brain"), { r: 360, n: 13, w: 22, color: "#ffffff", long: .5 }); pin(g, "brain", HX + 170, 690);
  g.face(HX, 1040, 400, { mood: ["calm", "joy", lit], look: [0, -1], cheeks: true });
}
const HALF = [[0, 250], [110, 285], [160, 400], [135, 510], [92, 565], [96, 600], [190, 630], [250, 740], [312, 930], [326, 1010], [268, 1042], [222, 940], [178, 800], [165, 950], [178, 1100], [170, 1330], [60, 1335], [38, 1160]], BODY = [...HALF, [0, 1080], ...HALF.slice(1).reverse().map(([x, y]) => [-x, y])].map(([x, y]) => [540 + x * 1.12, 40 + y * .97]);
function body(g, t) {
  g.fill(["#ffe9b8", "#ffc98a"]); g.ground(1330, "#e79a5c", { hill: 0 }); g.shadow(540, 1345, 620); for (let i = 0; i < 16; i++) g.oval(rnd(i) * W, 1560 + rnd(i + 4) * 320, 120, 26, { fill: "rgba(160,80,40,.18)", line: 0 });
  const k = ease(t, at("4:rest") + .1, at("water") + .15) * .62; const Y = level(g, BODY, { soft: true, k, glass: "#fff8ea", boil: .3, rough: 12 }); g.face(540, 430, 260, { mood: ["calm", "shocked", lin(k, .3, .55)], look: [0, 1], cheeks: true });
  const a = lin(t, at("rest"), at("rest") + .3); g.line([[912, 1330], [912, 285]], { w: 9, draw: a }); for (let i = 0; i <= 10; i++) if (a > i / 10) g.line([[912, 1330 - i * 104.5], [i % 5 ? 890 : 872, 1330 - i * 104.5]], { w: 9 }); g.shape([[930, Y], [968, Y - 26], [968, Y + 26]], { fill: "#e8604c" }); if (k > .2) g.text(Math.round(k * 100) + "%", 540, Math.max(700, Y + 130), { size: 120, color: "#ffffff", edge: LOOK.ink, edgeW: 24 });
}
const S1 = () => [from(2) - .2, from(2) + .55], S2 = () => [at("sparks") + .3, at("race") + .4];
scene(0, S1()[1], (g, t) => dive(g, { k: ease(t, ...S1()), x: 775, y: 850, r: 62, ring: pop(t, S1()[0] - .4, .3), outer: g => meadow(g, t), inner: g => inEar(g, t) }));
scene(S1()[1], S2()[0], (g, t) => { inEar(g, t); if (t < at("sparks") - .1) tag(g, "eardrum", "drum", { at: [430, 1290], k: lin(t, at("drum") - .1, at("drum") + .3) }); });
scene(S2()[0], from(4), (g, t) => dive(g, { k: 1 - ease(t, ...S2()), x: HX - HR + 8, y: 940, r: 80, ring: 1 - lin(t, S2()[1], S2()[1] + .2), outer: g => head(g, t), inner: g => inEar(g, t) }));
scene(from(4), TIMES.length, body);
