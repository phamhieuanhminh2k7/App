const L = (n, w, nth) => at(`${n}:${w}`, nth);
// ---------- 1: the hand closes ----------
const FOOT = [540, 1290], TALL = 930;
function grove(g, t, o) {        // the same place at the beginning and at the end
  const q = shake(t, o.hit ?? 99, 18); g.at(q, g => {
    night(g, t, { dawn: o.dawn, sun: o.sun });
    g.c.save(); g.c.transform(1, 0, o.skew ?? -.32, -.62, FOOT[0], FOOT[1]); tree(g, 0, 0, TALL, { leaf: o.leaf, only: rgba("#152050", .5) }); g.c.restore();      // the long shadow comes towards us
    hand(g, t, o.grip, { front: false, lift: o.lift, red: o.red });
    if (o.back) o.back(g);
    tree(g, ...FOOT, TALL * (o.small ?? 1), { id: "tree", ...o.tree });
    hand(g, t, o.grip, { front: true, lift: o.lift, red: o.red });
    g.falling("snow", 46, { color: rgba(C.snow, .9 * (1 - (o.dawn || 0))) }); if (o.red) wash(g, C.danger, .2 * o.red); vignette(g, .6 * (1 - .6 * (o.dawn || 0)));
  });
}
scene(from(1), to(1), (g, t) => {
  const k = land(t, "kill", "into", .75), z = at("kill");
  drift(g, t, 0, to(1), { by: .06, y: 900 }, g => grove(g, t, { grip: mix(-.12, 1, k), hit: z, red: ease(t, z - .2, z + .1), leaf: 1, tree: { leaf: 1, small: 1, sx: 1 - .05 * ease(t, z - .1, z + .1), lean: wave(t, 2, .8), face: { mood: ["worried", "scared", ease(t, z - .5, z - .1)], look: [0, -1], blink: false } } }));
});

// ---------- 2: it cannot walk away, no coat, full of water ----------
const coatAt = L(2, "it", 2), wetAt = L(2, "and");
scene(from(2), coatAt - .07, (g, t) => {
  const a = L(2, "walk"), b = L(2, "away"), pull = ease(t, a - .45, a + .12) * (1 - out(t, b - .02, b + .16)), back = t > b ? Math.exp(-(t - b) * 5) * Math.sin((t - b) * 22) * -5 : 0, Y = 960;
  night(g, t, { ground: Y - 20, near: false, moon: [170, 300, 210] }); earth(g, Y);
  tree(g, 450, Y + 6, 830, { id: "tree", roots: true, leaf: 1, lean: 11 * pull + back, armR: [mix(.3, .42, pull), mix(-.6, -.47, pull)], armL: [mix(-.33, -.2, pull), mix(-.6, -.62, pull)], face: { mood: pull > .4 ? "angry" : t > b ? "sad" : "worried", look: [1, .1] } });
  for (const d of [-150, 150]) if (pull > .1) for (let i = 0; i < 4; i++) g.circle(450 + d * (.7 + .2 * i), Y - 20 - 60 * pull * rnd(i + d), 14 * pull, { fill: C.snow });
  const h = lin(t, from(2), b + .1) * 3.2, n = Math.floor(h), f = h - n, X = 640 + 190 * (n + ease(f, 0, 1)); hare(g, X, Y - 20 - 120 * Math.sin(Math.PI * f), 1.05, Math.sin(Math.PI * 2 * f) * .8); for (let i = 0; i < n; i++) g.oval(640 + 190 * i, Y - 8, 46, 14, { fill: "#7f9ce4" });
  vignette(g, .5);
});
function coat(g, h) { const w = h * .1, f = C.life; form(g, [[-w * .9, -h * .205], [w * .9, -h * .205], [w * 1.35, -h * .02], [w * .1, -h * .03], [0, -h * .05], [-w * .1, -h * .03], [-w * 1.35, -h * .02]], { fill: run(g, [-w, 0], [w, 0], ["#ffc55e", f, "#e2871a"]), lit: "#ffe2a6", side: [6, 3] });
  for (const d of [-1, 1]) { g.shape([[d * w * .7, -h * .2], [d * w * 1.75, -h * .13], [d * w * 1.95, -h * .085], [d * w * 1.5, -h * .07], [d * w * .8, -h * .13]], { fill: d < 0 ? "#ffc55e" : "#e2871a" }); g.shape([[0, -h * .165], [d * w * .95, -h * .215], [d * w * .55, -h * .135]], { fill: "#ffe2a6" }); } g.line([[0, -h * .165], [0, -h * .05]], { w: 5, color: "#b9620f" }); for (const y of [.13, .1, .07]) g.circle(w * .22, -h * y, h * .0085, { fill: "#b9620f" }); }
scene(coatAt - .07, wetAt - .07, (g, t) => {
  const n = L(2, "no"), on = land(t, n - .22, "into", .4), off = into(t, n + .02, n + .42), cold = ease(t, n + .1, n + .35), h = 1430, x = 520, y = 1330;
  night(g, t, { ground: 1190, moon: [930, 250, 300] });
  tree(g, x, y, h, { leaf: 1, id: "tree", lean: cold * wave(t, .13, .7) - 4 * bump(t, n, .6), armL: mix([-.3, -.5], [-.03, -.3], cold), armR: mix([.3, -.5], [.05, -.2], cold), face: { mood: cold > .5 ? "cold" : ["worried", "happy", on], look: mix([0, -1], [1, -.3], cold), blink: false } });
  if (off < 1) g.at({ x: x + off * 1100, y: y - (1 - on) * 1250 - 500 * off, r: 70 * off - 14 * (1 - on), sx: 1 + .1 * bump(t, n - .22, .2) }, g => coat(g, h));
  wind(g, t, 14, .25 + .6 * cold, C.snow, 300, 1300); g.falling("snow", 40); vignette(g, .6);
});
scene(wetAt - .07, to(2), (g, t) => {
  const k = mix(.05, 1, land(t, L(2, "water"), "ease", 1.3)), h = 1120;
  g.fill([C.night, "#0e1540", C.deep]); g.glow(540, 1250 - 900 * k, 760, "#1f7fe0", .55 * k + .1); for (let i = 0; i < 40; i++) g.circle(rnd(i) * W, rnd(i + 5) * 1200, 2 + 2 * rnd(i), { fill: rgba(C.snow, .3) });
  g.c.fillStyle = run(g, [0, 1240], [0, 1950], ["#5f7ed2", C.blue, C.deep]); g.c.fillRect(-W, 1260, 3 * W, 1200); g.oval(540, 1290, 900 * k + 100, 100 * k, { fill: rgba(C.water, .25 * k) });
  g.inside(c => c.rect(-W, 1290, 3 * W, 900), g => g.at({ x: 540, y: 1290, sy: -.62, a: .3 }, g => tree(g, 0, 0, h, { water: k, leaf: 1, lit: "#bfe9ff" }))); for (let i = 0; i < 7; i++) g.oval(540 + wave(t, 3, 30, i * .3), 1370 + i * 76, 260 + 90 * i, 7, { fill: rgba(C.water, .22 * k) });
  tree(g, 540, 1290, h, { id: "tree", water: k, leaf: 1, lit: "#bfe9ff", side: [h * .007, h * .004], face: { mood: ["shocked", "worried", ease(t, L(2, "water"), L(2, "water") + .3)], look: [0, mix(1, -1, k)], color: k > .33 ? C.night : C.snow, ink: k > .33 ? C.snow : C.night, blink: false } });
  for (let i = 0; i < 14; i++) { const p = (t * .5 + rnd(i)) % 1; g.at({ a: Math.sin(p * Math.PI) }, g => g.circle(540 + (rnd(i + 9) - .5) * 130, 1290 - p * 500 * k, 5 + 6 * rnd(i + 3), { fill: "rgba(255,255,255,.7)" })); }
  vignette(g, .5);
});

// ---------- 3: thousands of pipes, then with one drop from the root to the leaf ----------
const ridAt = L(3, "from") - .07;
function pipes(g, t) {
  const k = ease(t, at("climbs") - .2, at("thousands") + .25), z = Math.exp(mix(Math.log(1.25), Math.log(.08), k)), N = Math.ceil(W / z / 400) + 2; g.fill(C.night);
  g.at({ x: 540, y: 800, s: z }, g => { for (let i = -Math.min(N, 26); i <= Math.min(N, 26); i++) { const w = 230 + 90 * rnd(i + 40), x = i * 400, y1 = 900 / z + 200, sh = Math.min(1, Math.abs(i * 400 * z) / 620); tube(g, x, w, { y0: -y1, y1: 1200 / z }); const n = Math.min(16, Math.ceil(2.2 / z ** .6)), span = (y1 + 1200 / z); for (let j = 0; j < n; j++) { const q = ((j / n + rnd(i * 3 + j) * .5 / n) * span - t * 900 * (.8 + .5 * rnd(i + 90))) % span, y = (q + span) % span - y1; g.line([[x + (rnd(i + j * 9) - .5) * w * .6, y], [x + (rnd(i + j * 9) - .5) * w * .6, y + 150 / z ** .55]], { w: 18 / z ** .25, color: rgba("#ffffff", .75) }); } } });
  const c = g.c; c.fillStyle = run(g, [0, 0], [W, 0], [rgba(C.night, .95), rgba(C.night, .1), rgba(C.night, 0), rgba(C.night, .1), rgba(C.night, .95)]); c.globalAlpha = .35 + .65 * k; c.fillRect(0, 0, W, H); c.globalAlpha = 1;
  const e = mix(-260, 60, k); for (const d of [0, 1]) { const X = v => d ? W - v : v, p = []; for (let y = -100; y <= 2020; y += 106) p.push([X(e + 34 * (rnd(y + d) - .5)), y]); p.push([X(-400), 2100], [X(-400), -200]); g.shape(p, { fill: "#0a0f30" }); g.shape(p.slice(0, 21).concat(p.slice(0, 21).reverse().map(v => [v[0] + (d ? 16 : -16), v[1]])), { fill: d ? "#3d59b4" : C.haze }); }
  vignette(g, .5);
}
scene(from(3), ridAt, pipes);
scene(ridAt, to(3), (g, t) => {
  const r = L(3, "roots"), l = L(3, "leaves"), h = 1500, X = 540, Y = 1300, P = [[.4, .4], [.3, .17], [.17, .06], [.02, -.04], [0, -.25], [.02, -.45], [.1, -.7], [.22, -.92]].map(p => [X + p[0] * h, Y + p[1] * h]), k = glide(t, [ridAt - .2, .02], [r + .1, .24], [l + .05, 1]), p = along(P, k), zoom = 1.25, cy = clamp(p[1] + 60, -200, 2000), cx = mix(540, p[0], .55), lit = ease(t, l - .1, l + .25);
  g.cam({ x: cx, y: cy + 100, zoom }, g => {
    night(g, t, { ground: Y - 20, near: false, moon: [250, 150, 260] }); earth(g, Y - 10);
    tree(g, X, Y, h, { roots: true, leaf: i => ({ k: 1 + .25 * lit * Math.max(0, Math.sin(t * 9 - i * .02)) }), leafColor: undefined, fill: "#0c1238" });
    const T = curve(P); g.line(T, { w: 40, color: rgba(C.water, .25), draw: k }); g.line(T, { w: 18, color: C.water, draw: k });
    g.at({ x: P[7][0], y: P[7][1], s: 1 + .5 * lit, r: 35 }, g => { if (lit) g.glow(0, 0, 300 * lit, C.life, .9); leaf(g, 100, [tint("#c8681f", "#ffd98a", lit), C.life], { vein: "#c8681f" }); });
    if (lit < 1) drop(g, p[0], p[1] - 10, 54 * (1 - lit), C.water, { id: "drop", face: { mood: t > r + .2 ? "joy" : "calm", look: [0, -1], blink: false } });
  }); vignette(g, .55);
});

// ---------- 4 and 5: one pipe, ice, bubbles, the tear ----------
const PX = 580, PW = 600, NB = 13, seed = i => [PX + ((i * .382 + .16) % 1 - .5) * PW * .76, 330 + (i + .3 * rnd(i)) / NB * 980, 20 + 26 * rnd(i + 21)];
function pipeWorld(g, t) {
  const fr = L(4, "freeze"), b1 = L(4, "bubbles"), melt = L(5, "melts"), big = L(5, "big"), bub = L(5, "bubble"), snap = L(5, "snap");
  const q = shake(t, snap, 26, .6), front = keys(t, [from(4), 2050], [at("hold"), 1290], [L(4, "when"), 1130], [fr, -220]), thaw = ease(t, L(5, "ice") - .2, melt + .15), top = mix(-300, 2150, thaw), BY = 800;      // ice from `front` down; it melts from above
  const grow = land(t, bub, "ease", .8), torn = out(t, snap, snap + .5), R = mix(mix(60, 235, grow), 294, out(t, snap - .05, snap + .12));
  g.at(q, g => { wood(g); for (const x of [-95, 1200]) { tube(g, x, 300); g.inside(c => c.rect(x - 150, Math.max(front + 160, top), 300, 3000), g => facets(g, x - 150, -50, 300, 2100, 4)); }
    tube(g, PX, PW);
    const strain = ease(t, bub, snap); for (let i = 0; i < 7; i++) { const x = PX + (i - 3) * 78, y = v => v; if (thaw > .4) for (const d of [-1, 1]) { const e = BY + d * (R + 10) * Math.sqrt(Math.max(.05, 1 - ((x - PX) / (R + 60)) ** 2)), off = (150 + 60 * (i % 3)) * torn, p = []; for (let j = 0; j <= 10; j++) { const yy = mix(e + d * off, BY + d * 1300, j / 10); p.push([x + torn * (1 - torn * .5) * 40 * Math.sin(j * 1.9 + t * 20) + (x - PX) * .0, yy]); } g.line(p, { w: 14, color: rgba("#ffffff", (thaw - .4) * (.35 + .5 * strain)), soft: true }); } }
    for (let i = 0; i < NB; i++) { let [x, y, r] = seed(i); y += wave(t, 2.6, 14, rnd(i)); x += wave(t, 3.3, 12, rnd(i + 7));       // air: pale and small; the ice pushes it before it; then it is caught
      const pushed = Math.min(y, front - 40 - 50 * rnd(i + 2)), caught = pushed < 120 ? 1 : 0, a = 1 - ease(t, fr - .2, fr); if (a > 0) g.circle(x, Math.max(pushed, 70 + 60 * rnd(i)), 13 + 8 * rnd(i + 4), { fill: rgba("#ffffff", .92 * a) }); }
    g.inside(c => c.rect(PX - PW / 2, 0, PW, 2000), g => { if (front < 2000 && top < 2000) { const edge = []; for (let i = 0; i <= 8; i++) edge.push([PX - PW / 2 + i * PW / 8, front + (i % 2 ? -75 : 45) + 40 * rnd(i)]); g.inside(c => { trace(c, [...edge, [PX + PW / 2, 2200], [PX - PW / 2, 2200]]); }, g => g.inside(c => { trace(c, [[-100, top], [PX - 200, top + 60], [PX, top - 30], [PX + 200, top + 70], [1300, top], [1300, 2300], [-100, 2300]], true); }, g => facets(g, PX - PW / 2, -80, PW, 2100, 6))); if (front > -100) g.line(edge, { w: 12, color: "#ffffff" }); } });
    if (t > b1 - .4) { const join = ease(t, big - .45, bub - .05); for (let i = 0; i < NB; i++) { const [x, y, r] = seed(i), k = pop(t, b1 - .1 + i * .055), px = mix(x, PX, join), py = mix(y, BY, join); if (join < .98) bad(g, px, py, r * 1.25 * k * (1 - .4 * join)); } if (grow > .02) bad(g, PX, BY, R * Math.min(1, grow * 1.2) * (1 + .03 * strain * Math.sin(t * 40))); }
    if (torn > 0) { for (const d of [-1, 1]) { const y = BY + d * (330 + 230 * torn), p = []; for (let i = 0; i <= 10; i++) p.push([PX - PW / 2 + i * PW / 10, y + d * (i % 2 ? 60 : -10) * (1 - torn * .5) + wave(t + i, .5, 8)]); g.inside(c => c.rect(PX - PW / 2, d < 0 ? y - 60 : BY, PW, d < 0 ? BY - y + 60 : y - BY + 60), g => { const f = [...p, [PX + PW / 2, BY], [PX - PW / 2, BY]]; g.shape(f, { fill: "#0a0f33" }); g.glow(PX, BY, 520, C.danger, .5); }); g.line(p, { w: 14, color: "#bff0ff" }); } bad(g, PX, BY, R * (1 + .02 * Math.sin(t * 9)));
      for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283 + .4 * rnd(i), v = 330 + 260 * rnd(i + 8), z = t - snap; g.circle(PX + Math.cos(a) * v * out(z, 0, .8) * .7, BY + Math.sin(a) * v * out(z, 0, .8) + 700 * z * z, (14 + 16 * rnd(i + 2)) * (1 - lin(z, .4, 1.3)), { fill: C.water }); } }
    g.c.fillStyle = run(g, [PX - PW / 2, 0], [PX + PW / 2, 0], [rgba(C.night, .5), rgba(C.night, 0), rgba(C.night, 0), rgba(C.night, 0), rgba(C.night, .5)]); g.c.fillRect(PX - PW / 2, -60, PW, H + 120); g.rect(PX - PW * .33, 900, 26, 2400, { fill: rgba("#ffffff", .1) });
    const hurt = ease(t, snap, snap + .3); wash(g, C.danger, .22 * bump(t, snap - .05, .5)); vignette(g, .5, 580, 800);
    g.line([[190, 290], [PX - PW / 2 - 10, 520]], { w: 8, color: C.snow, dash: [4, 20] }); where(g, t, 180, 250, 140, { k: land(t, from(4) + .5), leaf: i => ({ k: 1, y: hurt * 260 * lin(t, snap + rnd(i) * .4, snap + 1.6), r: hurt * 90 }), ring: hurt > .3 ? C.danger : C.snow, face: { mood: hurt > .5 ? "scared" : front < 1000 && thaw < .5 ? "cold" : "worried", look: [1, .4], blink: false } });
  });
}
scene(from(4), to(4), pipeWorld); scene(from(5), to(5), pipeWorld);

// ---------- 6: ice outside sucks the cell dry ----------
scene(from(6), to(6), (g, t) => {
  const i0 = L(6, "ice"), s = L(6, "suck"), d = L(6, "dry"), dry = ease(t, s - .1, d + .08), k = .55 * land(t, L(6, "outside"), "ease", .8) + .45 * dry, X = 540, Y = 790, R = 335;
  g.fill([C.deep, "#1b3183", C.deep]); for (let i = 0; i < 9; i++) g.oval(rnd(i) * W, 200 * i, 500, 60, { fill: rgba(C.water, .07) });
  drift(g, t, from(6), to(6), { by: .07, x: X, y: Y }, g => {
    for (const [x, y, r, n] of [[-60, 330, 300, 1], [1130, 260, 290, 2], [-90, 1290, 330, 3], [1160, 1330, 330, 4], [540, 1790, 330, 5], [540, -150, 250, 6]]) cell(g, x, y, r, { seed: n, sweet: .55, dry: dry * .55 });
    const S = [[150, 640, 185, 20], [935, 610, -5, 60], [215, 1190, 130, 35], [860, 1180, 45, 80], [330, 250, -110, 10], [770, 245, -70, 50]]; for (const [x, y, dir, n] of S) { g.glow(x, y, 260 * k, C.danger, .5 * dry); spikes(g, x, y, 215, k, { dir: dir + 180, open: 200, n: 8, seed: n }); spikes(g, x, y, 170, k, { dir, open: 170, n: 6, seed: n + 4 }); }
    if (dry > .05) { const p = []; for (let i = 0; i < 40; i++) { const a = i / 40 * 6.283, q = R * (1 + .035 * Math.sin(3 * a)) / Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))) ** .35; p.push([X + Math.cos(a) * q, Y + Math.sin(a) * q]); } g.at({ a: ease(dry, .1, .5) * .7 }, g => g.line(p.concat([p[0]]), { w: 7, color: C.life, dash: [8, 24] })); }
    cell(g, X + (dry > .02 && dry < .98 ? wave(t, .09, 5) : 0), Y, R, { id: "cell", dry, sweet: 1, face: { mood: dry > .75 ? "sad" : ["worried", "scared", lin(t, i0, i0 + .5)], look: [Math.sin(t * 5) * .8 * (1 - dry), dry * .6], blink: false, shut: 0 } });
    if (dry > .01 && dry < 1) S.forEach(([x, y], j) => { for (let i = 0; i < 5; i++) { const q = (lin(t, s - .15, d + .2) * 2.6 + i / 5 + j * .07) % 1, a = Math.atan2(y - Y, x - X), z = R * (1 - .4 * dry); g.at({ a: Math.min(1, q * 6, (1 - q) * 6) }, g => g.drop(mix(X + Math.cos(a) * z * .85, x, q), mix(Y + Math.sin(a) * z * .85, y, q), 26 * (1 - .4 * q), { fill: C.water, shade: false })); } });
  }); vignette(g, .55);
});

// ---------- 7: the plan ----------
scene(from(7), to(7), (g, t) => {
  const p = land(t, L(7, "plan"), "ease", .6), sw = wave(t, 3.4, 5), s = t - from(7), on = lin(t, from(7) + .12, from(7) + .2);
  g.fill([C.night, "#0d1440", "#18245f"]); g.shape([[-200, 1240], [1300, 1210], [1300, 2100], [-200, 2100]], { fill: ["#24378c", "#111a4c"] });
  g.oval(560, 1440, 1240, 380, { fill: rgba(C.life, .3 * on) }); g.oval(560, 1420, 860, 240, { fill: rgba("#ffd98a", .3 * on) });
  g.c.save(); g.c.transform(1, 0, .55, -.55, 205, 1330); tree(g, 0, 0, 1040, { leaf: 1, only: rgba(C.night, .55 * on) }); g.c.restore();
  g.at({ x: 650, y: -30, r: sw }, g => { g.line([[0, -50], [0, 190]], { w: 9, color: C.night }); if (on) cone(g, 0, 200, 0, 33, 1500, C.life, .5); });
  const y0 = 330, long = mix(70, 800, p); g.at({ x: 765, y: y0, r: wave(t, 3, .5) }, g => { g.rect(16, long / 2 + 16, 590, long, { fill: rgba(C.night, .5) }); g.rect(0, long / 2, 590, long, { fill: ["#eaf3ff", "#c5d7fb"] }); g.inside(c => c.rect(-295, 0, 590, long), g => { [[150, g => { leaf(g, 88, C.life, { vein: "#b9620f" }); g.arrow([105, -60], [105, 80], { w: 14, color: C.blue }); }], [400, g => { cube(g, -34, 26, 52); cube(g, 48, -14, 52); }], [650, g => g.at({ r: 20 }, g => { g.line([[0, 60], [0, 120]], { w: 24, color: C.deep }); g.shape([[0, -100], [58, -10], [44, 66], [-44, 66], [-58, -10]], { soft: true, fill: C.deep }); g.shape([[0, -70], [28, -5], [20, 50], [-20, 50], [-28, -5]], { soft: true, fill: C.life }); })]].forEach(([y, d], i) => { g.circle(205, y, 42, { fill: C.blue }); g.text(String(i + 1), 205, y - 3, { size: 62, color: C.snow, quiet: true }); g.at({ x: -35, y }, d); }); }); g.rect(0, long, 640, 44, { fill: "#8faaf0", round: 22 }); g.rect(0, 0, 640, 40, { fill: C.night, round: 20 }); });
  tree(g, 205, 1330, 1040, { id: "tree", leaf: 1, lit: "#ffd07a", armR: mix([.17, -.42], [.33, -.36 + .012 * Math.sin(t * 9)], ease(t, L(7, "tree"), L(7, "has"))), armL: [-.12, -.17], bend: 1, face: { mood: ["think", "proud", ease(t, L(7, "has"), L(7, "plan"))], look: [mix(.2, 1, on), -.4] } });
  g.at({ x: 650, y: -30, r: sw }, g => { g.shape([[-46, 165], [46, 165], [130, 260], [-130, 260]], { fill: C.night }); g.oval(0, 260, 210, 36, { fill: tint(C.deep, "#fff0c4", on) }); if (on) g.glow(0, 275, 230, C.life, .8); }); if (on < 1) wash(g, C.night, .5 * (1 - on)); vignette(g, .6);
});

// ---------- 8: leaves go; no thank you ----------
const soAt = L(8, "so") - .07;
scene(from(8), soAt, (g, t) => {
  const a = L(8, "lets"), o = ease(t, a - .15, a + .3), h = 1130;
  night(g, t, { moon: [860, 330, 280] });
  const F = i => { const s = a + .05 + .95 * rnd(i + 70), k = Math.max(0, t - s); if (k > 2) return null; const f = Math.min(1100, 520 * k * k + 260 * k); return { k: 1, y: f, x: 90 * Math.sin(k * 5 + i) * Math.min(1, k * 2), r: 220 * k * (rnd(i) - .5) }; };
  g.oval(540, 1335, 900 * lin(t, a + .5, soAt), 90 * lin(t, a + .5, soAt), { fill: "#d9822a" });
  tree(g, 540, 1320, h, { id: "tree", leaf: F, lean: wave(t, .28, 1.6) * bump(t, a, 1), armL: mix([-.2, -.6], [-.36, -.45], o), armR: mix([.2, -.6], [.37, -.46], o), bend: -1, face: { mood: ["think", "calm", o], shut: 1 - ease(t, from(8) + .2, a - .1) * (1 - ease(t, a, a + .2)) } });
  for (let i = 0; i < 60; i++) { const s = a + .7 + .9 * rnd(i + 7), k = lin(t, s, s + .15); if (k) g.at({ x: 540 + (rnd(i) - .5) * 960, y: 1330 + (rnd(i + 3) - .5) * 90, r: rnd(i + 5) * 360, s: k }, g => leaf(g, 34, ["#ffb02b", "#f08f1f", "#c8681f", "#ffc65e"][i % 4])); }
  for (const [i, x, s, d] of [[0, 170, 210, .15], [1, 900, 270, .5], [2, 420, 180, .85], [3, 1010, 200, 1.05]]) { const k = lin(t, a + d, a + d + 1.05); if (k > 0 && k < 1) g.at({ x: x + 110 * Math.sin(k * 6), y: mix(-350, 2250, k), r: 40 + 200 * k * (i % 2 ? 1 : -1) }, g => leaf(g, s, i % 2 ? C.life : "#e07c1c", { vein: "#a84e2a" })); }
  vignette(g, .55);
});
scene(soAt, to(8), (g, t) => {
  const inn = land(t, soAt + .42, "ease", .5), push = ease(t, L(8, "hardly") + .05, L(8, "needs") + .15), gx = mix(-420, 285, inn) - 170 * push, X = 760;
  night(g, t, { moon: [250, 280, 230] }); g.oval(620, 1345, 900, 70, { fill: "#d9822a" }); for (let i = 0; i < 26; i++) g.at({ x: 260 + rnd(i) * 800, y: 1345 + (rnd(i + 3) - .5) * 60, r: rnd(i + 5) * 360 }, g => leaf(g, 32, ["#ffb02b", "#f08f1f", "#c8681f"][i % 3]));
  tree(g, X, 1325, 1080, { id: "tree", lit: "#9fb7f5", lean: -4 * push + 3 * bump(t, soAt + .3, .4), armL: mix([-.2, -.62], [mix(-.22, -.3, push), -.4], ease(t, L(8, "it", 2) - .1, L(8, "hardly") + .02)), bend: -1, armR: [.13, -.3], face: { mood: ["shocked", "proud", ease(t, L(8, "hardly") - .1, L(8, "hardly") + .2)], look: mix([-1, 0], [1, -.2], ease(t, L(8, "a"), L(8, "drink"))) } });
  const dk = L(8, "drink"), dy = lin(t, dk - .4, dk); if (t > dk - .75) { const s = pop(t, dk - .75, .3), hit = squash(t, dk, .35, .4); g.at({ x: 918, y: mix(560, 972, dy * dy) }, g => { g.glow(0, 0, 110 * s, C.water, .7); g.at({ s, ...hit }, g => g.drop(0, -34, 32, { fill: C.water, shade: false })); }); }
  g.at({ x: gx, y: 1390, r: -5 * push * (1 - push) * 4 }, g => { const w = 190, sl = wave(t, .5, 26 * bump(t, soAt + .3, .9) + 20 * bump(t, L(8, "hardly"), .9) + 3); g.oval(10, 0, 460, 70, { fill: rgba(C.night, .4) }); g.line([[70, -60], [120, -900], [230, -990]], { w: 34, color: C.life }); g.shape([[-w - 10, -600 + sl], [w + 10, -600 - sl], [w - 26, -20], [-w + 26, -20]], { fill: ["#a6ecff", C.water, "#1f7fe0"] }); g.shape([[-w - 40, -740], [-w - 14, -740], [-w + 30, 0], [w - 30, 0], [w + 14, -740], [w + 40, -740], [w - 6, 24], [-w + 6, 24]], { fill: rgba("#dcecff", .75) }); g.shape([[-w + 10, -700], [-w + 60, -700], [-w + 84, -60], [-w + 56, -60]], { fill: "rgba(255,255,255,.4)" }); });
  vignette(g, .55);
});

// ---------- 9: sugar into the cells; the same cold for two drops ----------
const swAt = L(9, "because") - .07;
scene(from(9), swAt, (g, t) => {
  const f = L(9, "fills"), s = L(9, "sugar"); g.fill([C.deep, "#20368c", C.deep]);
  const N = [[330, 430, 300], [860, 860, 330], [235, 1140, 300], [1010, 170, 250], [760, 1560, 330], [120, 1790, 270], [-120, 740, 170]];
  drift(g, t, from(9), swAt, { by: .06, y: 850 }, g => {
    N.forEach(([x, y, r], i) => { const a = f - .1 + i * .16, k = ease(t, a + .1, Math.max(a + .4, s - .1 + i * .02)); cell(g, x, y, r, { id: "cell" + i, seed: i, sweet: mix(.12, 1.0, k), draw: g => { for (let j = 0; j < 5; j++) { const q = lin(t, a + j * .13, a + j * .13 + .42), e = [(-.52 + .25 * j) * r, (.6 + .08 * (j % 2)) * r]; if (q > 0) cube(g, mix(e[0] * 1.3, e[0], q), mix(-900 - 100 * j, e[1], q * q) + wave(t, 2, 6, j * .3), r * .115, 40 * j + 200 * (1 - q), 1); } }, face: i < 3 ? { mood: ["sad", "joy", k], look: [0, mix(-1, 0, k)], seed: i } : undefined }); });
  }); vignette(g, .5);
});
scene(swAt, to(9), (g, t) => {
  const sw = L(9, "sweet"), hd = L(9, "harder"), fz = L(9, "freeze"), cold = ease(t, swAt + .1, hd), ice = ease(t, sw + .1, hd + .2), A = [350, 520], B = [715, 1020], pb = land(t, sw, "pop");
  g.fill([C.night, C.deep, "#21388f"]); for (let i = 0; i < 6; i++) spikes(g, 40 + i * 200, 2000, 330 + 90 * rnd(i), cold, { dir: -90 + 20 * (rnd(i + 3) - .5), open: 80, n: 5, seed: i }); for (let i = 0; i < 12; i++) g.flake(rnd(i) * W, (rnd(i + 5) * 1900 + t * 90) % 1950, 24 + 36 * rnd(i + 8), { color: rgba(C.snow, .3 * cold), turn: t * 20 + i * 30 });
  spikes(g, A[0], A[1] + 40, 385, ice, { open: 360, n: 14, seed: 3 });
  drop(g, A[0], A[1], 215, tint(C.water, "#b9cdf6", ice), { id: "plain", within: g => { if (ice > .05) g.at({ a: ice }, g => facets(g, -230, -280, 460, 560, 5)); }, r: ice < 1 && ice > 0 ? wave(t, .09, 2) : 0, face: { mood: ["cold", "shocked", ice], blink: false, color: C.night, ink: C.snow } });
  if (pb > .02) g.at({ x: B[0], y: B[1], s: pb }, g => { for (let i = 0; i < 9; i++) { const a = i / 9 * 6.283 + .2; spikes(g, Math.cos(a) * 430, Math.sin(a) * 440, 150, ice * (.8 + .1 * Math.sin(t * 9 + i)), { dir: a * 180 / Math.PI + 180, open: 70, n: 3, seed: i }); }
    drop(g, 0, 0, 262, C.life, { id: "sweet", within: g => { for (let i = 0; i < 6; i++) cube(g, (rnd(i) - .5) * 330, 150 + (rnd(i + 4) - .5) * 130 + wave(t, 2, 8, i * .2), 34, i * 50, .9); }, face: { mood: ["cold", "proud", ease(t, hd, fz)], look: [-.8, -.7] } }); });
  vignette(g, .5);
});

// ---------- 10: the pine ----------
const thinAt = L(10, "thinner") - .07, waxAt = L(10, "and") - .07;
scene(from(10), thinAt, (g, t) => {
  const k = L(10, "keeps"); night(g, t, { moon: [170, 300, 210] }); g.oval(690, 1330, 900, 90, { fill: rgba(C.night, .4) });
  pine(g, 680, 1330, 1290, { id: "pine", snow: i => 1 - into(t, k - .15 + i * .09, k + .3 + i * .09), lean: wave(t, .2, 1.3) * bump(t, k - .2, .7), face: { mood: ["calm", "proud", ease(t, k, k + .3)], look: [-1, .5] } });
  for (let i = 0; i < 26; i++) { const s = k + .05 + .5 * rnd(i), q = lin(t, s, s + .55); if (q > 0 && q < 1) g.circle(680 + (rnd(i + 3) - .5) * 860, mix(500 + 500 * rnd(i + 8), 1330, q * q), 14 + 22 * rnd(i + 6), { fill: C.snow }); }
  tree(g, 150, 1370, 470, { id: "tree", snow: true, lean: 3, face: { mood: "shocked", look: [1, -1] } }); g.falling("snow", 30); vignette(g, .5);
});
scene(thinAt, waxAt, (g, t) => {
  const th = L(10, "thinner"), sm = L(10, "smaller"), bb = L(10, "bubbles"), k = land(t, th + .12, "out", .35), up = v => ((v % 1) + 1) % 1; wood(g);
  tube(g, 270, 400); for (let i = 0; i < 6; i++) { const y = 2000 - up(t * .25 + i / 6) * 900; if (y > 1030) g.line([[130 + i * 52, y], [130 + i * 52, y + 90]], { w: 12, color: "rgba(255,255,255,.6)" }); } g.c.fillStyle = run(g, [70, 0], [470, 0], ["#0d1a55", C.night, "#0d1a55"]); g.c.fillRect(70, 0, 400, 830); g.glow(270, 830, 420, C.danger, .35); bad(g, 270, 830, 192 + 5 * Math.sin(t * 5));
  g.at({}, g => { g.rect(790, 960, 620, 2200, { fill: "#0b1138" }); for (let j = 0; j < 4; j++) { const x = 595 + j * 130; tube(g, x, Math.max(3, 74 * k), { y0: -200, y1: 2100 }); for (let i = 0; i < 6; i++) { const y = 2000 - up(t * .55 + i / 6 + j * .23) * 2100; g.line([[x - 12, y], [x - 12, y + 110]], { w: Math.max(.5, 9 * k), color: "rgba(255,255,255,.75)" }); } } });
  for (let j = 0; j < 4; j++) for (let i = 0; i < 2; i++) { const s = pop(t, sm - .1 + (j * 2 + i) * .06), y = 1780 - up(t * .35 + i * .5 + j * .19) * 1900; bad(g, 607 + j * 130, y, 20 * s); }
  g.rect(520, 960, 16, 2200, { fill: "#8faaf0" });
  where(g, t, 270, 250, 150, { mark: false, leaf: 0, snow: true, face: { mood: "sad", look: [0, 1] } }); g.at({ x: 790, y: 250, s: k }, g => { g.circle(0, 0, 159, { fill: C.life }); g.inside(c => c.arc(0, 0, 150, 0, 7), g => { g.fill(C.blue); g.rect(0, 160, 500, 100, { fill: "#c9daff" }); pine(g, 0, 125, 250, { snow: () => 0, face: { mood: "happy" } }); }); });
  vignette(g, .5);
});
scene(waxAt, to(10), (g, t) => {
  const w = L(10, "wax"), k = land(t, w + .12, "ease", .55), inn = L(10, "water"); g.fill([C.deep, C.blue, "#4a66bd"]); g.circle(910, 260, 300, { fill: rgba(C.snow, .14) }); g.circle(910, 260, 220, { fill: "#c9daff" });
  wind(g, t, 12, .7, C.snow, 100, 1350);
  g.at({ x: 560, y: 860, r: 27 + wave(t, 2.6, 1) }, g => { const N = z => { const p = []; for (let i = 0; i <= 30; i++) { const y = mix(1300, -760, i / 30), v = (150 + z) * Math.sin(Math.PI / 2 * clamp((y + 760 + z) / 900)) ** .7; p.push([-v, y]); } return [...p, [0, -760 - z * 1.6], ...p.slice().reverse().map(v => [-v[0], v[1]])]; };
    g.glow(0, 0, 900, C.night, .4); if (k > 0) g.inside(c => c.rect(-400, mix(1400, -1000, k), 800, 2600), g => { g.shape(N(46), { soft: true, fill: [C.life, "#ffd98a", C.life] }); g.shape(N(30), { soft: true, fill: "#fff0c9" }); });
    form(g, N(0), { soft: true, fill: run(g, [-150, 0], [150, 0], ["#16266b", "#2b459b", "#16266b"]), lit: C.haze, side: [10, 4] }); g.line([[0, 1300], [0, -560]], { w: 34, color: rgba(C.water, .35) });
    for (let i = 0; i < 9; i++) { const s = i % 2 ? 1 : -1, y0 = 640 - i * 135, per = .9, q = ((t + rnd(i)) / per) % 1, tri = 1 - Math.abs(2 * q - 1), free = t < w && k < .6, x = free ? s * mix(20, 330, q) : s * mix(10, 100, tri), y = y0 - 26 * Math.sin(q * 6.28); g.at({ x, y, a: free ? 1 - q ** 3 : 1, sx: free ? 1 : 1 - .28 * clamp((tri - .8) * 5) }, g => { g.drop(0, 0, 54, { fill: C.water, shade: false }); if (i === 3 || i === 4) face(g, 0, 14, 72, { color: C.night, ink: C.snow, mood: t > inn ? "happy" : "worried" }); }); }
    if (k > 0 && k < 1) g.at({ y: mix(1400, -1000, k) }, g => g.glow(0, 0, 330, C.life, .9)); });
  vignette(g, .5);
});

// ---------- 11: packed, inside a bud ----------
const budAt = L(11, "inside") - .1;
const folded = (g, s, k) => { for (const [x, r, w, c] of [[-.5, -24, .8, "#d9741c"], [.5, 24, .8, "#e8891f"], [-.25, -11, .95, "#f59c22"], [.25, 11, .95, C.life]]) g.at({ x: x * s * .55, y: s * .1, r: r * k, sx: w }, g => { leaf(g, s * .82, c, { vein: "#a84e2a" }); }); g.at({ y: -s * .02 }, g => { leaf(g, s * .8, "#ffc65e", { vein: "#c8681f" }); }); };
scene(from(11), budAt, (g, t) => {
  const lv = L(11, "leaves"), pk = L(11, "packed"), shut = land(t, pk, "into", .32), X = 540, Y = 1230, w = 400; night(g, t, { moon: [830, 330, 260], ground: 1150 }); g.oval(X, Y + 12, 980, 100, { fill: rgba(C.night, .45) });
  g.at({ x: X, y: Y, ...squash(t, pk, .09, .4), id: "case" }, g => { const lid = mix(-1, 1, shut); if (shut < .9) g.glow(0, -330, 560, C.life, .5 * (1 - shut));
    const LID = g => { g.at({ y: -330, sy: lid }, g => { form(g, [[-w, 0], [w, 0], [w * (1 - .06 * (1 - shut)), 150], [-w * (1 - .06 * (1 - shut)), 150]], { fill: lid < 0 ? "#7c4632" : "#8a5140", lit: "#c98a5f", side: [0, 10 * lid] }); }); };
    if (lid < 0) { g.at({ y: -330, sy: 1 }, g => { g.shape([[-w, 0], [w, 0], [w * .93, -430 * -lid], [-w * .93, -430 * -lid]], { fill: ["#a56a47", "#5e3230"] }); g.shape([[-w + 40, -16], [w - 40, -16], [w * .86, -390 * -lid], [-w * .86, -390 * -lid]], { fill: "#e9b871" }); }); }
    for (let i = 0; i < 6; i++) { const a = from(11) - .12 + i * .13, q = lin(t, a, a + .55), z = 1 - shut * .8; g.at({ x: mix((i - 2.5) * 260, (i - 2.5) * 112, ease(q, 0, 1)), y: mix(-1500, -350, q * q * .4 + q * .6) + 60 * shut, r: mix(140 * (i % 2 ? 1 : -1), (i - 2.5) * 7, q), sy: z, sx: mix(1.25, .8, q) }, g => leaf(g, 128, ["#f08f1f", C.life, "#ffc65e"][i % 3], { vein: "#a84e2a" })); }
    if (lid >= 0) g.shape([[-w, -330], [w, -330], [w, -330 - 70 * (1 - shut)], [-w, -330 - 70 * (1 - shut)]], { fill: "#a56a47" });
    form(g, [[-w, -330], [w, -330], [w, 0], [-w, 0]], { fill: run(g, [0, -330], [0, 0], ["#8a5140", "#4c2836"]), lit: "#e0a070", side: [8, 10] }); for (const d of [-1, 1]) { g.rect(d * 235, -165, 62, 330, { fill: "#3a2036" }); g.rect(d * 235, -285, 84, 66, { fill: C.life, round: 10 }); } g.sun(0, -160, 62, { color: C.life, line: 0 });
    if (shut > .5) { g.line([[-80, -335], [-70, -400], [70, -400], [80, -335]], { w: 26, color: "#3a2036", soft: true }); g.at({ x: 330, y: -325, r: 100 }, g => leaf(g, 44, C.life)); } });
  tree(g, 95, 1330, 620, { id: "tree", snow: true, armR: [.24, mix(-.5, -.36, shut)], face: { mood: ["think", "proud", shut], look: [1, .4] } }); if (t > pk) for (let i = 0; i < 10; i++) { const z = lin(t, pk, pk + .5), s = 1; if (z < 1) g.circle(X + s * (420 + 190 * z * rnd(i)), Y - 40 - 120 * z * rnd(i + 5), 20 * (1 - z), { fill: C.snow }); }
  g.falling("snow", 30); vignette(g, .5);
});
scene(budAt, to(11), (g, t) => {
  const k = land(t, L(11, "inside") + .12, "ease", .5), ev = L(11, "every"); g.fill([C.night, C.deep, C.blue]); g.circle(180, 330, 420, { fill: rgba(C.haze, .18) }); g.circle(180, 330, 300, { fill: rgba(C.snow, .2) });
  drift(g, t, budAt, to(11), { by: .06, x: 600, y: 760 }, g => {
    const small = (x, y, r, s, n) => { const q = pop(t, ev - .1 + n * .1); g.at({ x, y, r, s }, g => { if (q > 0) g.glow(0, -80, 260 * q, C.life, .9); g.shape([[0, -190], [70, -70], [50, 30], [-50, 30], [-70, -70]], { soft: true, fill: "#5a3140" }); g.shape([[0, -190], [70, -70], [50, 30], [0, 20]], { fill: "#3a2036" }); if (q > 0) g.at({ y: -75, s: q }, g => g.shape([[0, -80], [34, -10], [20, 60], [-20, 60], [-34, -10]], { soft: true, fill: C.life })); }); };
    form(g, taper([[250, 2050], [420, 1560], [560, 1200]], 210, 130), { fill: "#141a45", lit: "#8faaf0", side: [12, 6] }); form(g, taper([[430, 1560], [760, 1400], [900, 1180]], 100, 60), { fill: "#141a45", lit: "#8faaf0", side: [6, 10] }); form(g, taper([[330, 1800], [150, 1500], [130, 1330]], 90, 56), { fill: "#141a45", lit: "#8faaf0", side: [8, 6] }); small(910, 1180, 20, 1.15, 0); small(128, 1330, -8, 1, 1);  g.at({ x: 570, y: 1230, r: 8 }, g => {
      if (k > 0) g.glow(0, -480, 760 * k, C.life, .75); g.at({ y: -430, s: mix(.72, 1, k) }, g => folded(g, 400, mix(.35, 1, k)));
      for (const d of [-1, 1]) g.at({ x: d * 40, r: d * 34 * k }, g => { const sc = (a, w, y, col, li) => form(g, [[-d * 40, y], [d * w, y - a * .22], [d * w * 1.05, y - a * .55], [d * w * .3, y - a * .92], [-d * 40, y - a]], { soft: false, fill: col, lit: li, side: [-d * 9, 8] }); sc(900, 330, 0, d < 0 ? "#6b3a44" : "#4a2738", "#c98a5f"); sc(640, 350, 10, d < 0 ? "#7c4632" : "#5a3040", "#e0a070"); sc(360, 320, 20, d < 0 ? "#8a5140" : "#6b3a44", "#f0b67f"); });
      g.shape([[-190, 30], [-120, -60], [120, -60], [190, 30], [100, 90], [-100, 90]], { soft: true, fill: "#2c1a38" }); });
  }); vignette(g, .5);
});

// ---------- 12 and 13: not dead; the sun ----------
function last(g, t) {
  const n = L(12, "not"), beat = ease(t, n - .12, n + .1), pulse = .8 + .2 * Math.max(0, Math.sin((t - n) * 7)) , sun = L(13, "sun"), d = ease(t, from(13), sun + .1), letgo = ease(t, L(13, "is"), sun - .1), z = mix(1, 1.42, ease(t, from(12), n)) - .42 * ease(t, from(13) - .1, L(13, "waiting") + .3);
  g.at({ x: 540 * (1 - z), y: 1080 * (1 - z), s: z }, g => grove(g, t, { grip: mix(1, -.3, letgo), lift: 1250 * into(t, L(13, "waiting"), sun + .35), dawn: d, red: .8 * (1 - beat), leaf: 0, skew: -.32 * (1 - d) - .02, sun: g => { const y = mix(1560, 760, land(t, sun, "ease", 1.7)); g.glow(540, y, 900, "#ff9a4d", .55 * d); for (const [r, a] of [[560, .18], [470, .25]]) g.circle(540, y, r * d, { fill: rgba("#ffd98a", a) }); g.circle(540, y, 390, { fill: ["#fff0c4", "#ffc65e", C.life] }); },
    tree: { snow: d < .6, lit: d >= .6 ? "#ffe2a6" : undefined, side: d >= .6 ? [6, 8] : undefined, heart: beat * pulse * .9, buds: (i, m) => pop(t, n + .15 + i / m * .7), lean: wave(t, 5, .6), face: { mood: d > .5 ? ["calm", "happy", ease(d, .5, .9)] : beat > .5 ? "calm" : "sleepy", shut: 1 - ease(t, n - .05, n + .2), look: [mix(0, .5, d), mix(.2, -.8, d)] } } }));
}
scene(from(12), to(12), last); scene(from(13), to(13), last);
change(from(3), through(540, 1165, 52, .7));
