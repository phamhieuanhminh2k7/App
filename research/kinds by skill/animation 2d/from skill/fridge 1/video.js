// "Why your fridge does not make cold". Dot, one drop in the pipe, carries the heat out. Every move hangs on a word.
const W_ = (n, w, k) => at(n + ":" + w, k);
const COPPER = "#c9793f", LIQ = "#3d9be9", GAS = "#d8eeff", RED = "#ff5a3c", MINT = "#dcefe8";

// ---------- the things that come back ----------
function heatBall(g, x, y, r, o = {}) {                                     // heat: always this orange ball
  if (r < 2) return;
  g.at({ x, y, id: o.id, sx: 1 + wave(g.t, .5, .03), sy: 1 - wave(g.t, .5, .03) }, () => { g.glow(0, 0, r * 2, "#ffb03a", .6); flame(g, 0, -r * .55, r * 1.1); g.circle(0, 0, r, { fill: "#ff9a2e", shade: true }); g.circle(0, r * .08, r * .55, { fill: "#ffd04d", line: 0 }); });
}
/** Dot. x, y = the ground under him (or under his body). gas 0..1: drop -> cloud; hot 0..1: red */
function dot(g, t, o) {
  const gas = o.gas ?? 0, hot = o.hot ?? 0, r = o.r ?? 150, cloud = gas >= .5, fill = tint(cloud ? GAS : LIQ, RED, hot);
  const w = cloud ? r * 2.9 : r * 1.9, h = cloud ? r * 1.8 : r * 2.3, legs = o.legs ?? r * .55, pop_ = 1 + .18 * Math.sin(Math.PI * clamp(gas));
  alive(g, { id: o.id || "dot", x: o.x, y: o.y, w, h, legs, s: pop_, a: o.a ?? 1, arm: cloud ? r * .8 : r * 1.1, limb: tint(cloud ? "#9fc8ee" : "#2f7fd0", "#c43a2a", hot), faceAt: cloud ? [0, r * .12] : [0, r * .38], faceSize: r * 1.25, armsAt: cloud ? .14 : .2, face: { mood: o.mood || "happy", look: o.look, talk: o.talk }, do: o.do || [] },
    g => { if (cloud) g.cloud(0, 0, r * 3, { fill }); else g.drop(0, -r * .05, r, { fill }); });
}
function milk(g, t, x, y, h, o = {}) {                                      // the milk: a carton with a face
  const w = h * .56, cold = o.cold ?? 0;
  g.at({ x: x + (o.shiver ? wave(t, .13, 6) : 0), y, id: o.id || "milk" }, () => {
    g.shadow(0, 0, w * 1.3);
    g.shape([[-w / 2, -h * .76], [-w * .3, -h], [w * .3, -h], [w / 2, -h * .76]], { fill: "#e8eef6" });
    g.rect(0, -h * .38, w, h * .76, { fill: tint("#ffffff", "#cfe6ff", cold), round: 16, shade: true });
    g.rect(0, -h * .99, w * .62, h * .06, { fill: "#d9534a", round: 6 });
    g.rect(0, -h * .13, w - 8, h * .18, { fill: "#4f8fd6", line: 0 });
    g.drop(0, -h * .14, h * .05, { fill: "#ffffff", line: 0 });
    g.face(0, -h * .5, w * .86, { mood: o.mood || "calm", look: o.look });
    if (o.scarf) { g.rect(0, -h * .31, w + 24, h * .085, { fill: "#d9534a", round: 20 }); g.rect(w * .3, -h * .23, h * .09, h * .17, { fill: "#d9534a", round: 14 }); }
  });
}
function frost(g, x, y, w, h, k, seed) { for (let i = 0; i < 9; i++) g.flake(x + (rnd(i + seed) - .5) * w, y + (rnd(i + seed + 20) - .5) * h, (18 + 26 * rnd(i + seed + 40)) * k, { color: "#ffffff" }); }
function thermo(g, x, y, h, k) { g.thermo(x, y, h, k); }

// ---------- places ----------
function wall(g, dk = 0) {                                                  // the kitchen
  g.rect(540, 600, 1400, 1300, { fill: [tint("#fbe6b8", "#2c3566", dk), tint("#f4d79a", "#38427a", dk)], line: 0 });
  for (let r = 0; r < 5; r++) for (let i = 0; i < 9; i++) g.rect(i * 132 + (r % 2) * 66, 880 + r * 76, 124, 68, { fill: tint((i * 7 + r * 3) % 5 ? "#eef4ee" : "#cbe3df", "#4a568c", dk), line: 0, round: 8 });
  g.rect(540, 1600, 1400, 720, { fill: tint("#d9b48a", "#3f3f66", dk), line: 0 });
  for (let r = 0; r < 7; r++) for (let i = -6; i < 6; i++) if ((i + r) % 2) g.rect(540 + i * 170 + 85, 1310 + r * 110, 170, 110, { fill: tint("#b9835f", "#2e2f55", dk), line: 0 });
  g.line([[-200, 1272], [1280, 1272]], { w: 12, color: LOOK.ink });
}
function windowAt(g, x, y, night = 0) {
  g.rect(x, y, 280, 330, { fill: [tint("#8cc6ea", "#1d2550", night), tint("#e6f5fa", "#3a4580", night)], round: 14 });
  if (night < .5) g.sun(x + 40, y - 60 + night * 400, 46); else { g.circle(x + 40, y - 70, 46, { fill: "#fff3c8" }); g.circle(x + 64, y - 86, 40, { fill: tint("#1d2550", "#262f63", night), line: 0 }); for (let i = 0; i < 6; i++) g.circle(x - 110 + 220 * rnd(i), y - 130 + 240 * rnd(i + 8), 4, { fill: "#fff", line: 0 }); }
  g.line([[x, y - 165], [x, y + 165]], { w: 10, color: "#fff4df" }); g.line([[x - 140, y], [x + 140, y]], { w: 10, color: "#fff4df" });
}
/** the fridge from the front. x = middle, y = bottom. open 0..1: the lower door */
function fridge(g, t, x, y, o = {}) {
  const w = 560, h = 960, open = o.open ?? 0;
  g.at({ x, y, s: o.s ?? 1, id: o.id || "fridge", sx: o.sx ?? 1 }, () => {
    g.shadow(0, 0, w * 1.3);
    for (const d of [-1, 1]) g.rect(d * 200, -8, 80, 34, { fill: LOOK.ink });
    g.rect(0, -h / 2 - 16, w, h, { fill: MINT, round: 40, shade: true });
    if (open > .02) { g.rect(0, -330, w - 60, 540, { fill: ["#fff8da", "#d8eefb"], round: 14 }); for (const yy of [-430, -250]) g.line([[-240, yy], [240, yy]], { w: 12, color: "#9fc0d6" }); milk(g, t, -100, -255, 160, { mood: "scared", id: "milkin", cold: 1 }); g.circle(110, -282, 46, { fill: "#e8604c" }); g.rect(40, -125, 260, 90, { fill: "#8fc05a", round: 30 }); g.glow(0, -350, 420, "#fff3b0", .4 * open); }
    g.line([[-w / 2, -620], [w / 2, -620]], { w: 12 });
    g.line([[-200, -900], [-200, -700]], { w: 34 }); g.line([[-200, -900], [-200, -700]], { w: 18, color: "#aab9c9" });
    g.at({ x: w / 2, sx: 1 - open * 1.5 }, () => { if (open > .02) { g.rect(-w / 2, -318, w, 576, { fill: open > .66 ? "#c5ded6" : MINT, round: 30, shade: true }); if (open < .66) { g.line([[-480, -520], [-480, -340]], { w: 34 }); g.line([[-480, -520], [-480, -340]], { w: 18, color: "#aab9c9" }); } } });
    if (open <= .02) { g.line([[-200, -540], [-200, -340]], { w: 34 }); g.line([[-200, -540], [-200, -340]], { w: 18, color: "#aab9c9" }); }
    if (o.face) g.face(20, -790, 300, o.face);
  });
}
const COIL = [[860, 330], [240, 330], [240, 500], [840, 500], [840, 670], [240, 670], [240, 840], [840, 840], [840, 1010], [240, 1010], [240, 1180], [900, 1180]];
/** the back of the fridge with its black coil; hotK: red gas in it */
function back(g, t, hotK = 1) {
  wall(g); panel(g, t, hotK);
}
function panel(g, t, hotK) {
  g.shadow(540, 1320, 900);
  g.rect(540, 750, 780, 1110, { fill: "#aebfc4", round: 30, shade: true });
  for (const x of [220, 860]) for (const y of [240, 1260]) g.circle(x, y, 14, { fill: "#6c7d88" });
  pipe(g, COIL, { w: 50, color: "#4a5570", liquid: tint(LIQ, "#ff6a3c", hotK), moved: t * 260, soft: false });
}
function inside(g, t, o = {}) {                                             // inside the fridge: cold, a shelf, the pipe along the back
  g.rect(540, 960, 1900, 2500, { fill: ["#a9d3ee", "#d9effa", "#b9dcf0"], line: 0 });
  for (const x of [90, 990]) g.rect(x, 900, 30, 1900, { fill: "#8fbdda", line: 0 });
  for (let i = 0; i < 12; i++) { const x = i * 100 - 10, len = (90 + 130 * rnd(i + 3)) * (o.ice ?? 1); g.shape([[x, -20], [x + 90, -20], [x + 45, len]], { fill: "#f0fbff" }); }
  pipe(g, [[-80, 520], [500, 520], [640, 640], [640, 860], [500, 960], [-80, 960]], { w: 60, color: COPPER, moved: t * 180, soft: false });
  g.rect(540, 1330, 1500, 46, { fill: "#eef8ff", round: 10 });
  g.rect(540, 1660, 1500, 620, { fill: ["#8fbdda", "#6f9fc4"], line: 0 });
  for (let i = 0; i < 14; i++) g.circle(i * 85, 1610 + 60 * rnd(i), 60 + 40 * rnd(i + 5), { fill: "#eef8ff", line: 0 });
}
function innards(g, t) {                                                    // inside the wall: foam
  g.rect(540, 960, 1900, 2500, { fill: ["#f3d8a0", "#d9b06c"], line: 0 });
  for (let i = 0; i < 90; i++) g.circle(rnd(i) * 1080, rnd(i + 200) * 1900, 10 + 24 * rnd(i + 90), { fill: "rgba(255,246,214,.55)", line: 0 });
}
const SNAKE = [[-100, 260], [820, 260], [860, 520], [250, 560], [230, 830], [830, 860], [850, 1100], [300, 1140], [260, 1300], [700, 1330], [1180, 1330]];

function floor(g, a, b) {                                                   // tiles under the subtitles, never a bare colour
  g.rect(540, 1640, 1400, 700, { fill: a, line: 0 });
  for (let r = 0; r < 6; r++) for (let i = -5; i < 6; i++) if ((i + r) % 2) g.rect(540 + i * 170, 1360 + r * 110, 170, 110, { fill: b, line: 0 });
  g.line([[-200, 1292], [1280, 1292]], { w: 12, color: LOOK.ink });
}

// ---------- 1: the fridge puffs cold, and is told off ----------
function opening(g, t) {
  wall(g); windowAt(g, 180, 620);
  const no_ = W_(1, "not");
  g.cam({ x: 540, y: 900, zoom: mix(1.04, 1.1, lin(t, 0, to(1))) }, g => {
    fridge(g, t, 640, 1300, { face: { mood: ["proud", "shocked", lin(t, no_, no_ + .2)], look: [-1, t < no_ ? 0 : -.5] } });
    const fall = into(t, no_ + .1, no_ + .7);
    for (let i = 0; i < 5; i++) { const k = (t * .7 + i / 5) % 1; g.at({ x: 520 - 420 * k + 40 * Math.sin(i * 2), y: 560 - 190 * Math.sin(k * 2) + i * 26 + fall * 800, r: t * 60 + i * 30 }, g => { g.circle(0, 0, 66, { fill: "#9fd4f5", line: 6 }); g.flake(0, 0, 52); }); }
    dot(g, t, { x: 185, y: 1310, r: 120, mood: t < no_ ? "think" : "joy", look: [1, -.5], do: [point(land(t, "1:not"), [420, 660])] });
    g.cross(370, 520, 190, lin(t, no_ - .1, no_ + .3), { w: 46, color: "#e2483d" }); impact(g, 370, 520, no_ + .2, { r: 300 });
  });
}
scene(0, to(1), opening);

// ---------- 2a: there is no such thing ----------
scene(from(2), W_(2, "you"), (g, t) => {
  g.fill(["#ffe9c2", "#ffc98f"]);
  const c = W_(2, "cold");
  floor(g, "#d9b48a", "#b9835f");
  g.bubble(560, 390, 800, 560, [560, 800], pop(t, from(2)), g => {      // the machine that would make cold
    g.rect(-90, 40, 300, 280, { fill: "#8d9bb5", round: 30, shade: true }); gear(g, { x: -90, y: 40, r: 90, turn: t * 90 });
    g.shape([[50, -40], [210, -110], [210, 70], [50, 40]], { fill: "#c3cde0" });
    for (let i = 0; i < 4; i++) g.flake(240 + i * 30, -90 + i * 55 + wave(t, .8, 16, i / 4), 34, { color: "#4aa8ea" });
  }, { think: true });
  g.cross(560, 390, 260, lin(t, c - .15, c + .25), { w: 50, color: "#e2483d" });
  dot(g, t, { x: 540, y: 1330, r: 190, mood: t < c ? "think" : "calm", look: [0, t < c ? -1 : 0], do: [no(t, W_(2, "such"))], legs: 80 });
});

// ---------- 2b: heat can only be carried ----------
scene(W_(2, "you"), to(2), (g, t) => {
  const c = W_(2, "carry"), a = W_(2, "away"), lift = land(t, "2:carry", "spring", .5), go = ease(t, a - .2, to(2));
  g.fill(["#bfe2f6", "#e8f6fd"]); g.ground(1290, "#f4fbff", { hill: 30 });
  for (let i = 0; i < 12; i++) g.oval(i * 100 + 20, 1570 + 260 * rnd(i + 2), 190 + 90 * rnd(i), 70, { fill: i % 2 ? "#cfe9f8" : "#dff1fb", line: 0 });
  fridge(g, t, 180, 1300, { s: .68, face: { mood: ["worried", "happy", pop(t, a)], look: [1, -.5] } }); frost(g, 230, 960, 420, 620, pop(t, a), 3);
  const x = 420 + 440 * go, y = 1320;
  dot(g, t, { x, y, r: 160, gas: 0, mood: t < c ? "think" : "proud", look: [1, 0], do: [carry(lift)], legs: 130 });
  heatBall(g, mix(800, x, ease(t, c - .35, c + .1)), mix(1130, y - 700 + wave(t, .4, 12), ease(t, c - .35, c + .1)), 180, { id: "heat" });
  impact(g, x, y - 560, c + .1, { r: 260 });
});

// ---------- 3a: behind the wall ----------
scene(from(3), W_(3, "liquid"), (g, t) => {
  const b = W_(3, "behind"), k = ease(t, b - .1, b + .5);
  inside(g, t, { ice: .6 });
  g.rect(540, 760, 760, 900, { fill: "#8c5a34", round: 26 });
  g.inside(c => c.rect(180, 330, 720, 860), () => { innards(g, t); pipe(g, [[100, 420], [800, 440], [780, 640], [300, 660], [300, 880], [790, 900], [760, 1100], [100, 1120]], { w: 66, color: COPPER, moved: t * 220 }); });
  g.at({ x: k * 760 }, g => { g.rect(540, 760, 720, 860, { fill: "#eef8ff", round: 16, shade: true }); for (let i = 0; i < 4; i++) g.line([[220, 470 + i * 200], [860, 470 + i * 200]], { w: 8, color: "#c4dcea" }); g.circle(240, 760, 30, { fill: "#8fbdda" }); });
  milk(g, t, 190, 1320, 330, { mood: t < b ? "calm" : "shocked", look: [1, -1] });
  dot(g, t, { x: 850 - 0, y: 1320, r: 90, mood: "happy", look: [-1, -1], do: [wavePose(land(t, "3:hidden"), t)] });
});

// ---------- 3b: a long thin pipe ----------
scene(W_(3, "liquid"), to(3), (g, t) => {
  innards(g, t);
  const r = W_(3, "runs"), T = track(SNAKE, true);
  pipe(g, SNAKE, { w: 130, color: COPPER, moved: gone(t, [0, 120], [r, 520]) });
  const k = keys(t, [W_(3, "liquid"), .12], [r, .2], [to(3), .76]), [x, y] = T.place(k);
  g.at({ x, y: y + wave(t, .4, 8), id: "rider" }, g => { g.drop(0, 0, 125, { fill: "#8fd0ff" }); g.face(0, 38, 175, { mood: t < r ? "happy" : "joy" }); });
});

// ---------- 4a: it boils ----------
scene(from(4), W_(4, "even"), (g, t) => {
  const b = W_(4, "boils"), gas = ease(t, b - .1, b + .3);
  inside(g, t);
  for (let i = 0; i < 16; i++) { const k = (t * 1.3 + rnd(i)) % 1; if (t > b) g.circle(230 + 620 * rnd(i + 4), 1290 - k * 620, 14 + 34 * rnd(i + 8), { fill: "rgba(255,255,255,.85)", line: 5 }); }
  dot(g, t, { x: 500, y: 1305 - 60 * bump(t, b, .5), r: 190, gas, mood: t < b - .1 ? "calm" : "joy", do: t < b ? [shiver(.5 * (1 - gas), t)] : [cheer(lin(t, b, b + .2), t)] });
  impact(g, 500, 940, b, { r: 420, w: 18 });
});

// ---------- 4b: in the freezing cold ----------
scene(W_(4, "even"), to(4), (g, t) => {
  const f = W_(4, "freezing"), k = land(t, "4:freezing", "ease", .5);
  inside(g, t, { ice: .5 + 1.4 * k });
  for (let i = 0; i < 26; i++) g.flake(rnd(i) * 1080, (rnd(i + 30) * 1300 + t * 220) % 1350, (10 + 18 * rnd(i + 9)) * (.4 + .6 * k), { color: "#ffffff" });
  milk(g, t, 250, 1310, 540, { mood: "cold", scarf: true, shiver: true, cold: k, look: [1, 0] });
  g.thermo(985, 1180, 420, mix(.4, .08, k));
  dot(g, t, { x: 690, y: 1310, r: 135, gas: 1, mood: "joy", do: [cheer(1, t)] });
  for (let i = 0; i < 9; i++) { const p = (t * 1.5 + rnd(i)) % 1; g.circle(540 + 300 * rnd(i + 4), 1290 - p * 260, 10 + 16 * rnd(i + 8), { fill: "rgba(255,255,255,.85)", line: 4 }); }
});

// ---------- 5a: boiling needs heat ----------
scene(from(5), W_(5, "so"), (g, t) => {
  const h = W_(5, "heat");
  g.fill(["#cbe7f8", "#8fc0e4"]); frost(g, 540, 900, 1000, 1500, 1, 11);
  g.cam({ x: 540, y: 960, zoom: mix(1, 1.07, lin(t, from(5), W_(5, "so"))) }, g => {
    g.bubble(700, 380, 500, 420, [540, 790], pop(t, h - .25), g => heatBall(g, 0, 30, 100), { think: true });
    dot(g, t, { x: 540, y: 1280, r: 260, gas: 1, legs: 40, mood: t < h - .2 ? "think" : "joy", look: t < h - .2 ? [0, 0] : [.6, -1] });
  });
});

// ---------- 5b: it steals the warmth from the milk ----------
scene(W_(5, "so"), to(5), (g, t) => {
  const s = W_(5, "steals"), m = W_(5, "milk"), k = ease(t, s - .05, s + .45), cold = ease(t, s + .2, m + .1);
  inside(g, t, { ice: .7 });
  milk(g, t, 790, 1310, 660, { mood: t < s ? "happy" : t < m ? "shocked" : "joy", cold, look: [-1, 0] });
  frost(g, 790, 900, 380, 600, pop(t, m), 7);
  const reach = ease(t, s - .4, s);
  dot(g, t, { x: 280, y: 1310, r: 150, gas: 1, mood: t < s ? "think" : "joy", look: [1, 0], do: [point(reach * (1 - ease(t, s + .3, s + .7)), [780, 1000]), carry(ease(t, s + .4, s + .7))] });
  const p = arc([790, 1140], [290, 660], k, 300);
  heatBall(g, p[0], p[1], mix(100, 130, k), { id: "heat" });
  impact(g, 790, 1140, s, { r: 200 });
});

// ---------- 6a: full of stolen heat ----------
scene(from(6), W_(6, "and"), (g, t) => {
  const f = W_(6, "full"), k = land(t, "6:full", "spring", .6);
  innards(g, t);
  pipe(g, [[-200, 900], [1300, 900]], { w: 800, wall: 60, color: COPPER, liquid: "#8a4f36", moved: t * 200 });
  const x = mix(330, 620, ease(t, from(6), W_(6, "and"))), R = 190 + 60 * k;
  dot(g, t, { x, y: 1210, r: R, gas: 1, legs: 60, mood: t < f ? "happy" : "proud", do: [] });
  [[-.95, -1.55], [1.0, -1.45], [0, -2.25]].forEach(([a, b], i) => heatBall(g, x + a * R, 1210 + b * R + wave(t, .7, 14, i / 3), 68 * pop(t, f - .25 + i * .12), { id: "h" + i }));
});

// ---------- 6b: it has to get rid of it ----------
scene(W_(6, "and"), to(6), (g, t) => {
  const rid = W_(6, "rid");
  g.fill(["#ffd9a8", "#ff9f6e"]); floor(g, "#c9764f", "#a85c42");
  for (let i = 0; i < 14; i++) g.drop(rnd(i) * 1080, (rnd(i + 3) * 1100 + t * 90) % 1200 + 80, 18 + 14 * rnd(i + 5), { fill: "rgba(255,255,255,.45)", line: 0 });
  dot(g, t, { x: 540, y: 1270, r: 240, gas: 1, legs: 50, mood: t < rid ? "worried" : "scared", look: [wave(t, .9, 1), -1], do: [carry(.8)] });
  const toss = Math.abs(wave(t, .8, 1));
  heatBall(g, 540 + wave(t, 1.6, 230), 560 - 230 * toss - 90 * bump(t, rid, .5), 140, { id: "heat" });
});

// ---------- 7: the pump ----------
function pump(g, t) {
  const s = W_(7, "squeezes"), h = W_(7, "hot"), press = into(t, s - .3, s), hot = ease(t, h - .15, h + .25);
  g.fill([tint("#cfd8ea", "#ffc3a0", hot), tint("#9fabc9", "#e8835f", hot)]);
  floor(g, "#6c7391", "#565d7c");
  g.rect(470, 950, 720, 720, { fill: "#4c5578", round: 40 });
  g.rect(470, 950, 620, 660, { fill: tint("#e6ecf8", "#ffe0cc", hot), line: 6 });
  const top = mix(640, 935, press);
  g.rect(470, top - 300, 90, 560, { fill: "#8d9bb5" });
  g.rect(470, top, 614, 90, { fill: "#8d9bb5", round: 14, shade: true });
  const q = squash(t, s, .35);
  g.at({ x: 470 + (t > s ? wave(t, .11, 7) * (1 + hot) : 0), y: 1270, sx: mix(1, 1.18, press) * q.sx, sy: mix(1.06, .78, press) * q.sy }, g => dot(g, t, { x: 0, y: 0, r: 165, gas: 1, legs: 0, hot, mood: t < s - .2 ? "worried" : t < h ? "shocked" : "angry", look: [0, t < s ? -1 : 0] }));
  impact(g, 470, 1000, s, { r: 440, w: 20 });
  g.thermo(955, 1180, 620, mix(.2, .72, ease(t, h - .1, h + .4)));
  if (t > h) for (const x of [240, 700]) puffs(g, [[x, 640], [x + (x - 470) * .5, 260]], { r: 34, n: 7, k: hot, moved: t * 200 });
}
scene(from(7), to(7), (g, t) => { pump(g, t); g.label("pump", [300, 590], [-50, -240], { at: W_(7, "hard") }); });

// ---------- 8: hotter than the kitchen ----------
scene(from(8), to(8), (g, t) => {
  const h = W_(8, "hotter"), k = W_(8, "kitchen");
  g.rect(270, 960, 540, 1920, { fill: ["#ffb08a", "#e8604c"], line: 0 });
  g.rect(810, 960, 540, 1920, { fill: ["#fbe6b8", "#f4d79a"], line: 0 });
  floor(g, "#8a6a66", "#6c5058");
  windowAt(g, 810, 470);
  g.thermo(130, 1150, 800, mix(.45, .95, land(t, "8:hotter", "out", .5)));
  g.thermo(950, 1150, 800, .42);
  dot(g, t, { x: 355, y: 1300, r: 100, gas: 1, hot: 1, mood: t < h ? "angry" : "proud", do: [hips(1)] });
  const q = bump(t, k - .1, .5);
  milk(g, t, 735, 1300, 420, { mood: t < h + .2 ? "calm" : "shocked", look: [-1, -1] });
  g.line([[540, -10], [540, 1920]], { w: 16, color: "#fffaf0" });
  g.ring(950, 830, 90, 130, lin(t, k - .15, k + .3));
  heat(g, 130, 300, 200, 220, { a: land(t, "8:hotter") });
});

// ---------- 9: the heat leaks out behind the fridge ----------
scene(from(9), to(9), (g, t) => {
  const b = W_(9, "behind"), l = W_(9, "leaks"), turn = ease(t, b - .2, b + .45);
  if (turn < .5) { wall(g); fridge(g, t, 540, 1300, { sx: Math.max(.02, 1 - 2 * turn), face: { mood: "worried" } }); return; }
  wall(g);
  g.at({ x: 540, sx: clamp(2 * turn - 1, .02, 1) }, () => g.at({ x: -540 }, () => panel(g, t, 1)));
  const T = track(COIL, false), [x, y] = T.place(mix(.1, .62, lin(t, b, to(9))));
  if (turn >= 1) dot(g, t, { x, y: y + 90, a: lin(t, b + .45, b + .7), r: 92, gas: 1, hot: 1, legs: 0, mood: t < l ? "angry" : "joy", id: "coildot" });
  for (let i = 0; i < 10; i++) {
    const a = l - .1 + i * .11, k = out(t, a, a + 1.1); if (k <= 0) continue;
    const side = i % 2 ? 1 : -1, y0 = 420 + (i % 5) * 170;
    heatBall(g, 540 + side * mix(230, 450, k) + wave(t, 1, 12, i / 7), y0 - 120 * k + wave(t, 1.3, 14, i / 5), 52 * Math.min(1, k * 3), { id: "leak" + i });
  }
});

// ---------- 10a: back to liquid ----------
scene(from(10), W_(10, "and"), (g, t) => {
  const c = W_(10, "cools"), q = W_(10, "liquid"), hot = 1 - ease(t, c - .1, c + .6), gas = 1 - ease(t, q - .2, q + .2);
  g.fill([tint("#cfeaff", "#ffd2b8", hot), tint("#9fd0f2", "#ff9f7a", hot)]); floor(g, "#8fa9bd", "#7690a8");
  pipe(g, [[-200, 500], [1300, 500]], { w: 150, color: "#4a5570", liquid: tint(LIQ, "#ff6a3c", hot), moved: t * 260 });
  heat(g, 540, 400, 700, 320, { a: hot });
  dot(g, t, { x: 540, y: 1300 - 40 * bump(t, q, .4), r: 230, gas, hot, legs: 80, mood: t < c ? "angry" : t < q ? "calm" : "joy" });
  impact(g, 540, 1000, q, { r: 460 });
});

// ---------- 10b: in again for more ----------
scene(W_(10, "and"), to(10), (g, t) => {
  const goes = W_(10, "goes"), more = W_(10, "more"), k = ease(t, goes - .2, more - .1);
  inside(g, t, { ice: .7 });
  g.circle(180, 700, 190, { fill: "#3a4266", line: 18 });
  milk(g, t, 840, 1310, 500, { mood: t < goes ? "happy" : "worried", look: [-1, 0] });
  heatBall(g, 840, 690 + wave(t, .8, 14), 90 * pop(t, more - .3), { id: "newheat" });
  const p = arc([180, 830], [430, 1310], k, 260);
  dot(g, t, { x: p[0], y: p[1], r: 140, mood: "joy", look: [1, 0], do: [cheer(1 - lin(t, more - .2, more), t), point(ease(t, more - .1, more + .2), [830, 700])] });
  impact(g, 430, 1300, more - .1, { r: 220 });
});

// ---------- 11: round and round ----------
const RING = Array.from({ length: 33 }, (_, i) => { const a = i / 32 * Math.PI * 2 - Math.PI / 2; return [540 + Math.cos(a) * 370, 790 + Math.sin(a) * 430]; });
scene(from(11), to(11), (g, t) => {
  const d = W_(11, "day"), n = W_(11, "night"), night = ease(t, n - .25, n + .15);
  g.rect(540, 960, 1200, 1920, { fill: [tint("#9fd2f2", "#1d2550", night), tint("#e8f6fd", "#38427a", night)], line: 0 });
  floor(g, tint("#d9b48a", "#3f3f66", night), tint("#b9835f", "#2e2f55", night));
  if (night < .5) g.sun(540, 790 + night * 500, 130 * pop(t, d - .3)); else { g.circle(540, 790, 130, { fill: "#fff3c8" }); g.circle(605, 750, 110, { fill: tint("#1d2550", "#2b3568", .5), line: 0 }); for (let i = 0; i < 40; i++) g.circle(rnd(i) * 1080, rnd(i + 9) * 1250, 5, { fill: "#fff", line: 0 }); }
  const gone_ = 1 - lin(t, d - .5, d - .2); if (gone_ > 0) g.at({ x: 540, y: 810, s: gone_ }, () => fridge(g, t, 0, 220, { s: .46, face: { mood: "happy" }, id: "ringfridge" }));
  pipe(g, RING, { w: 80, color: COPPER, moved: t * 420 });
  const T = track(RING, true), u = gone(t, [0, .55]) % 1, [x, y] = T.place(u), right = u < .5;
  g.at({ x, y, id: "rider" }, g => { if (right) { g.cloud(0, 0, 330, { fill: "#ffb59c" }); g.face(0, 22, 180, { mood: "joy" }); } else { g.drop(0, -5, 125, { fill: LIQ }); g.face(0, 36, 170, { mood: "happy" }); } });
  const hk = Math.min(lin(u, .08, .14), 1 - lin(u, .56, .62)); if (hk > 0) heatBall(g, x + 40, y - 170, 75 * hk);
});

// ---------- 12: the warm back, and somebody who knows it ----------
scene(from(12), to(12), (g, t) => {
  const w = W_(12, "warm"), k = land(t, "12:warm", "ease", .5);
  wall(g);
  g.rect(190, 700, 560, 1200, { fill: "#aebfc4", round: 30, shade: true });
  pipe(g, [[-100, 320], [350, 320], [350, 500], [80, 500], [80, 680], [350, 680], [350, 860], [80, 860], [80, 1040], [350, 1040], [350, 1200], [-100, 1200]], { w: 40, color: "#4a5570", liquid: "#ff6a3c", moved: t * 220, soft: false });
  heat(g, 500, 1180, 220, 700, { a: .5 + .5 * k, w: 18 });
  g.glow(470, 1100, 500, "#ffb03a", .5 * k);
  const x = mix(600, 530, k);
  beast(g, { kind: "cat", id: "cat", x, y: 1310, h: 600, turn: 1, sit: 1, face: { mood: t < w ? "calm" : "joy" }, wag: .2 + .5 * k });
  dot(g, t, { x: 990, y: 1315, r: 75, mood: t < w ? "happy" : "joy", look: [-1, 0] });
});

// ---------- 13a: the fridge left open ----------
scene(from(13), W_(13, "can"), (g, t) => {
  const o = W_(13, "open"), k = land(t, "13:open", "out", .4);
  wall(g); windowAt(g, 170, 540);
  fridge(g, t, 500, 1300, { open: .9 * k, face: { mood: ["calm", "worried", k], look: [0, 1] } });
  puffs(g, [[500, 1000], [150, 1200]], { r: 60, n: 9, a: k, moved: t * 260, color: "#dff3ff" });
  puffs(g, [[500, 1000], [950, 1250]], { r: 60, n: 9, a: k, moved: t * 260, color: "#dff3ff" });
  dot(g, t, { x: 920, y: 1315, r: 100, mood: t < o ? "happy" : "shocked", look: [-1, 0], do: [startle(t, o)] });
  impact(g, 500, 960, o, { r: 420 });
});

// ---------- 13b: it can never cool the kitchen ----------
scene(W_(13, "can"), TIMES.length, (g, t) => {
  const n = W_(13, "never"), c = W_(13, "cool"), k = W_(13, "kitchen"), warmK = ease(t, W_(13, "can"), k + .4);
  wall(g); g.rect(540, 960, 1080, 1920, { fill: `rgba(255,110,60,${.28 * warmK})`, line: 0 });
  fridge(g, t, 400, 1300, { s: .84, open: .9, face: { mood: "worried" } });
  const loopPath = [[330, 940], [560, 720], [760, 420], [930, 640], [880, 980], [600, 1090], [330, 940]];
  stream(g, loopPath, { n: 7, moved: t * 420, ends: false, draw: (g, i) => heatBall(g, 0, 0, 40, { id: "round" + i }) });
  g.arrow([700, 300], [950, 420], { bend: -90, w: 20, color: "#c43a2a", draw: lin(t, n, n + .4) });
  g.thermo(975, 560, 400, mix(.35, .95, warmK));
  dot(g, t, { x: 790, y: 1315, r: 130, mood: "sad", look: [-1, -.5], do: [tired(1, t)] });
  for (let i = 0; i < 3; i++) { const p = (t * 1.2 + i / 3) % 1; g.drop(930 + i * 25, 1010 + p * 130, 17 * (1 - p * .5), { fill: "#8fd0ff" }); }
  g.at({ x: 230, y: 300, s: pop(t, n - .2), id: "nocold" }, g => { g.circle(0, 0, 130, { fill: "#dff3ff" }); g.flake(0, 0, 100, { color: "#4aa8ea" }); });
  g.cross(230, 300, 130, lin(t, c - .1, c + .25), { w: 34, color: "#e2483d" }); impact(g, 230, 300, c + .2, { r: 220 });
});
