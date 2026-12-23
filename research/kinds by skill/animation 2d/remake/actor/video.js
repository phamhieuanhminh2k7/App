const V = { AUT: "#ef8b2c" };
const grey = (g, k, c = "#5c74a8") => { if (k > .01) g.rect(540, 960, 1300, 2100, { fill: c.replace("#", "#") + Math.round(clamp(k) * 255).toString(16).padStart(2, "0"), line: 0 }); };

// 1 ---------- Winter comes
scene(0, from(2), (g, t) => {
  const kill = at("kill"), b = ease(t, kill - .22, kill) * (1 - .75 * ease(t, 1.85, 2.2)), wx = keys(t, [-.5, 1190], [.75, 770]), x = 390, y = 1318;
  outdoors(g, { hour: 12, season: 2.25, sun: false, near: false }, (g, L) => {
    g.sun(880, 270, 105); grey(g, .5 * ease(t, .1, .9)); L.slant = .5;
    stand(g, x, y, L, g => hero(g, { x, y, s: .84, shake: b, crown: { color: V.AUT, full: 1, snow: 0 }, rest: { mood: "happy", A: [.5, -.7], B: [.5, -.7], look: [.5, -.6] },
      keys: [[.6, { mood: "worried", look: [.8, -1], A: [.35, .1], B: [.3, -.5], bend: 5 }, .45], [kill + .06, { mood: "scared", bend: -27, dx: -20, A: [.55, .95], B: [.95, .35], look: [.7, -.6] }, .32], [2.15, { bend: -17, cold: 1, A: [-.1, .12], B: [-.1, .1] }, .5]] }));
    shed(g, kill - .05, x - 60, y, .84, { n: 34, wind: -950 }); winter(g, wx, 290 - 20 * b, 600, { blow: b, mx: -8, to: [250, 1000], mood: b > .3 ? "angry" : "proud", look: [-.8, .9], wide: 300 }); if (t > kill - .2) g.falling("snow", 46, { bottom: 1330, speed: 420 });
  });
});

// 2 ---------- cannot walk, no coat, full of water
scene(from(2), to(2), (g, t) => {
  const x = 420, y = 1318, w = at("away,"), co = at("coat,"), f = at("full"), z = at("2:water."), off = at("2:and") + .1;
  outdoors(g, { hour: 11, season: 2.3, near: false, earth: { free: [300, 420, 560, 200, 660], worm: [840, 1700] } }, (g, L) => {
    const tug = bump(t, at("2:cannot") - .1, .4) * .6 + bump(t, at("walk") - .1, .42); for (const [a, l, q, n] of [[-.7, 440, 3, -80], [-.2, 500, 5, -28], [.25, 500, 8, 28], [.65, 460, 12, 80]]) root(g, x + n + 8 * tug, 1384, l * (1 - .05 * tug), { angle: a, seed: q, w: 40, n: 1 });
    const go = path(t, beastSize(300), [3.7, 1300, -1], [at("no") + .1, 850, -1], [off, 850, 1], [off + 1.1, 1300]);
    const out_ = stand(g, x, y, L, g => hero(g, { x, y, s: .92, glass: t < f - .15 ? 0 : .04 + .74 * ease(t, f - .15, z + .1), crown: { color: V.AUT }, rest: { mood: "worried" },
      keys: [[at("2:cannot"), { A: { at: [x + 75, 1262] }, B: { at: [x - 75, 1262] }, look: [0, 1], mood: "angry", up: -.05 }, .3], [at("walk") + .05, { up: .13 }, .4], [w - .06, { up: .02, bend: 27, dx: 34, A: [1.05, .15], B: [.7, .5], look: [1, 0], mood: "scared" }, .34], [w + .52, { bend: -8, dx: 0, A: [.5, -.8], B: [.5, -.8], mood: "sad", look: [0, .4] }, .36], [at("no"), { bend: 3, look: [1, .7], mood: "think", A: [.05, -.35] }, .35], [co + .12, { A: [-.42, .02], B: [-.42, -.08], cold: 1, mood: "cold", bend: 0 }, .3], [f - .1, { cold: 0, look: [0, 1], mood: "worried", A: [.35, .1], B: [.35, .1] }, .35], [z + .05, { mood: "shocked", A: [.62, .5], B: [.62, .5], up: .03 }, .35]] }));
    if (t > 3.6 && t < off + 1.2) { g.shadow(go.x, 1322, 250); beast(g, { id: "dog", kind: "dog", go, y: 1322, h: 300, wag: 1, scarf: "#d9434f", hat: (g, w) => beanie(g, w, "#2f8fd8"), face: { mood: "proud" } }); }
    if (t > w && t < w + .5) impact(g, x + 60, 1330, w + .2, { r: 150, color: "#fff2c9" });
  });
});

// 3 ---------- thousands of pipes, from the roots to the leaves
scene(from(3), to(3), (g, t) => {
  const th = at("thousands"), fr = at("from"), z = mix(2.25, 1, ease(t, fr - .25, fr + .55)), rk = lin(t, fr - .1, till("roots") + .35), up = lin(t, till("roots") + .1, at("3:leaves") + .1), op = clamp(act(t, th - .3, th + .15)), x = 540, y = 872, s = .62;
  g.cam({ x: 540, y: mix(960, 745, (z - 1) / 1.25), zoom: z }, g => underground(g, { land: 872, hour: 11, season: 1.9, earth: { stones: 1520, free: [540, 240, 840, 400, 700], worm: [830, 1760], n: 12 } }, () => {
    for (const [a, l, q, n] of [[-.75, 880, 3, -70], [-.25, 900, 5, -24], [.2, 900, 8, 24], [.7, 880, 12, 70]]) root(g, x + n, y + 10, l, { angle: a, seed: q, w: 40, n: 1 });
    hero(g, { x, y, s, fat: 1.3, crown: { color: "#f0a02e" }, rest: { mood: "worried", look: [0, 1], A: [-.2, -.3], B: [-.2, -.3] }, keys: [[th - .3, { A: [-.3, -.18], B: [-.3, -.18], mood: "think", up: -.03 }, .35], [th + .1, { A: [.42, .33], B: [.42, .33], up: .04, mood: "proud", look: [0, 0] }, .36], [fr + .7, { A: [.6, .1], B: [.6, .1], mood: "happy", look: [0, .9] }, .5], [at("3:leaves") + .05, { A: [.45, .9], B: [.45, .9], look: [0, -1], mood: "joy", up: .05 }, .4]],
      belly: g => shirt(g, { w: 106, k: op }, (g, w, h) => { for (let i = 0; i < 10; i++) { const X = -94 + i * 21; pipe(g, [[X, h / 2 + 30], [X, -h / 2 - 30]], { w: 11, wall: 2.5, line: 2.5, color: "#a5683a", moved: t * 170 + i * 37 }); } pin(g, "x", 73, -55); }) });
    const drop = (g, i) => { g.at({ s: 1 }, () => { g.drop(0, 0, 27, { line: 5 }); g.face(0, 9, 40, { mood: "happy", look: [0, -1], seed: i, blink: false }); }); };
    if (rk > 0) for (const P of [[-.75, 880, 3, -70], [-.25, 900, 5, -24], [.7, 880, 12, 70]].map(([a, l, q, n]) => [...rootWay(x + n, y + 10, l, a, q).reverse(), [540, 850], [540, 800]])) stream(g, P, { n: 7, even: true, moved: (t - fr) * 480, upTo: rk, draw: drop });
    if (up > 0) for (const P of [[[530, 500], [470, 440], [400, 390], [350, 340]], [[550, 500], [620, 440], [680, 390], [730, 340]], [[540, 500], [535, 400], [520, 300], [515, 225]]]) stream(g, P, { n: 4, even: true, moved: (t - fr) * 330, upTo: up, draw: drop });
  }));
  if (t > th + .1) tag(g, "xylem", "x", { at: [880, 960], k: Math.min(lin(t, th + .3, th + .65), 1 - lin(t, fr - .25, fr - .1)) });
});

// 4 ---------- ice cannot hold air; the pipes freeze
const SKYC = ["#7fa9dc", "#cfe3f5"], FARC = "#6f93b8", SOILC = "#eef5ff";
scene(from(4), to(4), (g, t) => {
  const air_ = at("air,"), pi = at("4:pipes"), fz = at("4:freeze"), bu = at("4:bubbles"), x = keys(t, [air_ + .3, 330], [pi - .1, 540]), y = 1445, s = 2.5, op = clamp(act(t, pi - .35, pi + .05)), w = ease(t, fz - .3, fz + .35), mv = gone(t, [0, 170], [fz - .2, 170], [fz + .3, 0]);
  backdrop(g, SKYC, FARC, SOILC, 1240, 1); const sq = bump(t, air_ - .25, .3);
  hero(g, { x, y, s, blink: false, crown: { color: V.AUT }, rest: { mood: "think", A: [.3, -.6], B: [.45, -.7], look: [.6, .4] }, holdA: t < air_ + .75 ? g => g.at({ y: -46, r: 6 * Math.sin(t * 2) + 40 * wave(t, .1, .05) * sq, sx: 1 + .1 * sq, sy: 1 - .14 * sq }, () => { iceBlock(g, 124); if (t < air_) for (let i = 0; i < 3; i++) g.at({ x: (i - 1) * 24 * (1 - lin(t, air_ - .5, air_)), y: 8 - 40 * into(t, air_ - .5, air_) + 8 * (i % 2) }, () => airBubble(g, 0, 0, 11 + 3 * i)); }) : null,
    keys: [[at("4:ice") - .05, { A: [.37, .02], look: [1, .1] }, .45], [air_ - .2, { mood: "worried" }, .3], [air_ + .08, { mood: "shocked", look: [1, -.8], bend: -3 }, .3], [pi - .42, { A: [-.2, -.25], B: [-.2, -.25], bend: 0, mood: "worried", look: [0, 1] }, .4], [pi + .02, { A: [.27, .02], B: [.27, .02] }, .35], [fz + .1, { cold: .8, mood: "cold" }, .3], [bu + .1, { mood: "scared", cold: .4 }, .3]],
    belly: g => shirt(g, { k: op }, (g, W2, h) => { const col = tint("#3d9be9", "#cdeafa", w); for (const X of [-44, 44]) pipe(g, [[X, h / 2 + 40], [X, -h / 2 - 40]], { w: 66, wall: 5, line: 3.4, color: "#a5683a", liquid: col, moved: mv + X });
      if (w > 0) for (let i = 0; i < 15; i++) { const X = -44 + 88 * (i % 2) + (rnd(i) - .5) * 36, Y = (rnd(i + 8) - .5) * h; g.at({ x: X, y: Y, r: 40 * rnd(i + 3) - 20, s: pop(t, fz - .25 + .4 * rnd(i + 5)) }, () => { g.line([[-12, -9], [0, 0], [12, -11]], { w: 3.4, color: "#ffffff" }); g.line([[0, 0], [2, 14]], { w: 3.4, color: "#ffffff" }); }); }
      [[-46, -56, 23], [44, 6, 27], [-42, 14, 25], [46, 76, 20], [-46, 82, 21], [42, -68, 21]].forEach(([X, Y, r], i) => { const k = pop(t, bu - .1 + i * .11); if (k > 0) rascal(g, X + wave(t, .5, 2, i / 4), Y - 6 * (t - bu), r * k, i % 2 ? "happy" : "joy", [X ? -X / 58 : 0, -1]); }); }) });
  if (t > air_ - .02 && t < pi) { const k = out(t, air_ - .02, air_ + .55); impact(g, 872, 480, air_, { r: 130, color: "#ffffff" }); rascal(g, 872 + 50 * k + wave(t, .7, 8), 560 - 260 * k - 160 * into(t, air_ + .4, pi), 74 * pop(t, air_ - .04, .3), "joy"); }
  if (w > 0) g.falling("snow", 34, { bottom: 1900 });
});

// 5 ---------- the thaw: one big bubble snaps the thread
scene(from(5), to(5), (g, t) => {
  const me = at("melts,"), bg = at("big"), sn = at("snap") + .06, s = 2.7, y = 1540, jolt = bump(t, sn, .3), warm = ease(t, from(5), me + .3);
  backdrop(g, [tint("#8fb4df", "#ffc27a", warm), tint("#d6e7f5", "#fff0cf", warm)], tint("#7fa2c0", "#e0a070", warm), tint("#eef5ff", "#fff3dc", warm), 1240, 1); g.glow(960, 200, 620, "#ffe27a", .75 * warm);
  for (let i = 0; i < 8; i++) { const X = 60 + i * 138, k = (t * .9 + rnd(i)) % 1; if (X > 230 && X < 850) continue; g.at({ a: warm * Math.min(1, (1 - k) * 4) }, () => g.drop(X, 330 + 850 * k * k, 15, { line: 5 })); }
  const big = keys(t, [at("one") - .1, .3], [bg + .15, 1]), mv = gone(t, [0, 0], [me, 30], [sn - .3, 34], [sn, 0]), sp = out(t, sn, sn + .45), dr = into(t, sn + .05, sn + .9);
  hero(g, { x: 540 + 10 * wave(t, .08, 1) * jolt, y, s, blink: false, crown: { color: tint(V.AUT, "#8d6b4d", ease(t, sn + .2, sn + 1.1)) }, rest: { mood: "worried", look: [0, 1], A: [.34, -.02], B: [.34, -.02] }, keys: [[me + .1, { mood: "happy", look: [.8, -.6] }, .35], [at("one") + .1, { mood: "worried", look: [0, 1] }, .3], [bg + .1, { mood: "scared", up: .02 }, .3], [sn + .04, { mood: "shocked", up: .01, A: [.5, .5], B: [.5, .5], look: [0, 1] }, .22], [at("thread") + .35, { mood: "sad", up: -.05, bend: 5, tilt: 7, A: [.3, -.55], B: [.3, -.55], look: [.2, 1] }, .7]],
    belly: g => shirt(g, { k: 1, w: 95, y0: -286, y1: -84 }, (g, w, h) => { const W2 = 128, H2 = h / 2; g.rect(0, 0, W2 + 26, h + 40, { fill: "#a5683a", line: 3.4 }); g.rect(0, 0, W2, h + 40, { fill: "#5d3a35", line: 3.4 }); const u = -H2 - 20, yb = 8, top = mix(yb, u, dr), bot = mix(yb, H2 + 24, dr * .82); const blue = "#3d9be9";
      if (top > u + 3) g.rect(0, (u + top) / 2, W2 - 3, top - u, { fill: blue, line: 0 }); g.rect(0, (bot + H2 + 24) / 2, W2 - 3, H2 + 24 - bot, { fill: blue, line: 0 }); if (dr > 0 && dr < 1) for (const [Y, d] of [[top, 1], [bot, -1]]) for (let i = -2; i < 3; i++) g.oval(i * 25, Y, 28, 15 + 5 * wave(t, .3, 1, i / 3), { fill: blue, line: 0 });
      for (let i = 0; i < 8; i++) g.line([[-50 + i * 14, ((i * 57 - mv * 2) % 220 + 220) % 220 - 110], [-50 + i * 14, ((i * 57 - mv * 2) % 220 + 220) % 220 - 128]], { w: 3, color: "rgba(255,255,255," + .5 * (1 - dr) + ")" });
      const r = 17 + 34 * big; chain(g, [[0, H2 + 60], [0, -H2 - 60]], { n: 6, moved: mv + 6, at: .47, snap: sp, gap: 26 + 80 * dr, strain: .1 * big, wedge: r + 17, w: 10, color: "#dff3ff", draw: (g, i, k, side) => { g.drop(0, 0, 19, { line: 3.4, fill: "#6cc0f5" }); g.face(0, 6, 30, { mood: sp > 0 ? "shocked" : big > .4 ? "scared" : "happy", look: [0, side], seed: i, blink: false }); } });
      if (big < .95) for (const [X, Y, q] of [[-34, -42, 13], [36, 50, 14], [-30, 66, 11]]) { const k = ease(t, bg - .45, bg + .05); rascal(g, X * (1 - k), mix(Y, yb, k), q * (1 - k * .6), "happy"); } rascal(g, 0, yb, r * (1 + .12 * jolt), sp > 0 ? "joy" : big > .5 ? "proud" : "happy", [0, sp > 0 ? 1 : 0]); }) });
  impact(g, 540, 1040, sn, { r: 420, n: 13, w: 24, long: .5, color: "#ffe14d" });
});

// 6 ---------- ice outside a cell sucks it dry
scene(from(6), to(6), (g, t) => {
  const su = at("suck"), dry = at("dry."), h = lin(t, su - .3, dry - .05), hurt = h * h * (3 - 2 * h), ic = ease(t, at("6:ice") - .3, at("outside") + .3), cx = 540, cy = 880, r = 390, y = 960, s = 1.62;
  backdrop(g, ["#6d78c4", "#c3cdf2"], "#5d6bb0", "#e6ecfb", 1240, 1); g.falling("snow", 40);
  const K = [[at("living"), { mood: "think", look: [0, 1] }, .3], [su + .05, { mood: "scared", up: .02 }, .3], [dry, { mood: "sad", bend: 3 }, .4]];
  hero(g, { x: 540, y: 965, s, fat: 1.25, crown: { color: V.AUT, snow: 0 }, rest: { mood: "worried", look: [0, 1], A: [.52, -.62], B: [.52, -.62] }, keys: K });
  g.line([[cx + 265, cy + 300], [cx + 420, cy + 480]], { w: 96, color: LOOK.ink }); g.line([[cx + 265, cy + 300], [cx + 420, cy + 480]], { w: 78, color: "#8a4b34" });
  g.circle(cx, cy, r + 34, { fill: "#d8a13c", line: 9 }); g.inside(c => c.arc(cx, cy, r, 0, 7), () => {
    g.fill(["#dff1e4", "#b9dcc6"]); for (const [X, Y, q] of [[-330, -300, 190], [330, -330, 200], [-370, 300, 200], [380, 290, 190]]) g.at({ x: cx + X, y: cy + Y, a: .75 }, () => { g.circle(0, 0, q, { fill: "#7fbf68", line: 8 }); g.circle(0, 0, q * .86, { fill: "#a9d88a", line: 0 }); });
    const fat = .62 + .5 * h, spots = [[-300, 20, 8, 0], [300, -30, 186, 1], [20, 330, -85, 2], [-10, -345, 92, 3]];
    for (const [X, Y, , i] of spots) g.at({ x: cx + X, y: cy + Y, s: ic * fat, r: wave(t, 3, 2, i / 4) }, () => { const p = []; for (let j = 0; j < 9; j++) { const a = j / 9 * 6.283 + i, q = 135 * (.82 + .36 * rnd(i * 9 + j)); p.push([Math.cos(a) * q, Math.sin(a) * q]); } g.shape(p, { fill: "#d9f2ff", shade: "#9ed4f2" }); g.line([p[0], [0, -12], p[3]], { w: 5, color: "#86c4ea" }); g.line([[0, -12], p[6]], { w: 5, color: "#86c4ea" }); if (i < 2) g.face(0, 8, 150, { mood: h > .1 ? "joy" : "proud", look: [i ? -1 : 1, 0], seed: i, cheeks: h > .1 }); });
    g.at({ x: cx + wave(t, .12, 5) * h * (1 - h) * 3, y: cy }, () => cellGuy(g, 205, hurt, { face: { mood: h < .02 ? (t < su - .4 ? "happy" : "worried") : h < .75 ? "scared" : "sad", look: h > .7 ? [0, 1] : [Math.sign(wave(t, 1.1)), 0] } }));
    if (h > 0 && h < 1) for (let i = 0; i < 20; i++) { const S = spots[i % 4], k = (t * 1.25 + rnd(i)) % 1; if (t - k / 1.25 < su - .3) continue; const a = Math.atan2(S[1], S[0]) + (rnd(i + 4) - .5) * .7, q = mix(150, 270, ease(k, 0, 1)); g.at({ a: Math.min(1, k * 6, (1 - k) * 5) }, () => g.drop(cx + Math.cos(a) * q, cy + Math.sin(a) * q, 21, { line: 5 })); }
  }); g.circle(cx, cy, r, { fill: null, line: 9 }); g.shape([[cx - 300, cy - 170], [cx - 190, cy - 290], [cx - 165, cy - 268], [cx - 278, cy - 150]], { soft: true, fill: "rgba(255,255,255,.65)", line: 0 });
});

// 7 ---------- the plan
scene(from(7), to(7), (g, t) => {
  const pl = at("plan."), a = at("tree", 2), x = 262, y = 1318;
  outdoors(g, { hour: 10, season: 2.3, near: false }, (g, L) => {
    const b = act(t, from(7) - .1, from(7) + .45); g.at({ x: 36, y: -900 * (1 - b) }, () => { g.line([[590, 860], [560, 1330]], { w: 26 }); g.line([[930, 860], [960, 1330]], { w: 26 }); g.rect(755, 660, 560, 660, { fill: "#b9763f", round: 16 }); g.rect(755, 660, 506, 606, { fill: ["#2f6b5b", "#28594f"], round: 8 }); g.text("Not dying", 755, 430, { size: 78, font: "hand", color: "#ffffff" }); g.line([[590, 492], [760, 484], [925, 494]], { w: 8, color: "#ffd84d", soft: true });
      for (const [i, Y] of [[1, 625], [2, 835]]) { g.text(i + ".", 610, Y, { size: 90, font: "hand", color: "#ffffff" }); const k = pop(t, at("7:has") + (i - 1) * .3); if (k > 0) g.at({ x: 800, y: Y, s: k }, () => { if (i === 1) { g.at({ x: -8, y: -6, r: -28 }, () => leafOne(g, 66, V.AUT, 7)); g.arrow([92, -58], [92, 72], { color: "#ffd84d", w: 13 }); } else { sugar(g, 110); g.at({ x: 86, y: 14 }, () => sugar(g, 74)); } }); } });
    stand(g, x, y, L, g => hero(g, { x, y, s: .8, spec: out(t, a - .25, a + .1), crown: { color: V.AUT }, rest: { mood: "think", A: [-.2, -.14], B: [.2, -.6], look: [.4, -.7] }, holdA: g => { g.line([[0, 0], [115, -120]], { w: 24 }); g.line([[0, 0], [115, -120]], { w: 11, color: "#f4d9a0" }); }, keys: [[a + .1, { look: [1, 0], mood: "happy" }, .3], [at("7:has") + .1, { A: [.62, .42], B: [.05, -.42], mood: "happy", bend: -3, up: .03 }, .4], [pl + .1, { A: [.72, .2], up: .05, mood: "happy", look: [0, 0] }, .3]] }));
  });
});

// 8 ---------- lets go of its leaves; hardly needs a drink
const mug = (g, w, h, k, col = "#3d9be9") => { const p = [[-w * .42, -h], [w * .42, -h], [w * .34, 0], [-w * .34, 0]]; g.shape(p, { fill: "rgba(225,242,252,.85)", line: 0 }); g.shape([[-w * mix(.34, .42, k), -h * k], [w * mix(.34, .42, k), -h * k], [w * .33, -6], [-w * .33, -6]], { fill: [light(col, .2), col], line: 0 }); g.oval(0, -h * k, w * 2 * mix(.34, .42, k), w * .12, { fill: light(col, .5), line: 0 }); g.shape(p, { fill: null }); g.line([[-w * .27, -h * .8], [-w * .23, -h * .3]], { w: w * .06, color: "#ffffff" }); };
scene(from(8), to(8), (g, t) => {
  const go_ = at("8:go"), le = at("8:leaves") - .16, so = at("8:so") , no_ = at("hardly"), dk = at("drink."), x = 400, y = 1318, cold = ease(t, le + .1, le + 1.2);
  outdoors(g, { hour: 12, season: mix(2.35, 3, cold), near: false, sun: false }, (g, L) => { L.slant = .3; const X = 850, go = path(t, { legs: 80, w: 190, step: 90 }, [so - .35, 1290, -1], [no_ - .05, X, -1]);
    const sh = bump(t, go_ - .35, .95); stand(g, x, y, L, g => hero(g, { x, y, s: .92, shake: sh * 1.3 * (t > go_ - .1), crown: { color: V.AUT, full: t < le ? 1 : 1 - ease(t, le, le + .22), snow: ease(t, le + .5, le + 1.4) }, rest: { mood: "calm" },
      holdA: t > dk - .3 ? Object.assign(g => g.at({ s: pop(t, dk - .3, .35), y: 8, x: -6 }, () => { g.oval(50, -48, 44, 52, { fill: "#ffffff" }); g.oval(50, -48, 20, 28, { fill: "#a9dcf5" }); mug(g, 104, 96, .5); }), { front: true }) : null,
      keys: [[at("lets") - .1, { mood: "sleepy", up: .07, A: [.3, .2], B: [.3, .2], look: [0, -1] }, .5], [le - .05, { mood: "angry", up: -.09, A: [.6, -.6], B: [.6, -.6] }, .3], [le + .1, { up: .04, mood: "shocked", A: [.85, .1], B: [.85, .1] }, .25], [le + .5, { A: [.1, 1.05], B: [.12, .95], up: 0, mood: "worried", look: [0, -1] }, .3], [no_ - .05, { A: [.72, .3], B: [.3, -.6], look: [1, .4], mood: "calm", bend: -5 }, .35], [dk - .1, { A: [.4, .06], mood: "proud", bend: 0, look: [.3, .6] }, .35]] }));
    shed(g, le, x, y, .92, { n: 110 }); if (cold > .3) g.falling("snow", Math.round(50 * cold), { bottom: 1330 });
    if (t > so - .4) { g.shadow(go.x, 1330, 200); dropGuy(g, { id: "waiter", go, y: 1328, s: 1.05, do: [cheer(1, 0)], face: { mood: t < no_ ? "happy" : ["happy", "shocked", ease(t, no_ + .1, no_ + .3)], look: [-1, -.5] } }); const lift = ease(t, no_ + .25, no_ + .55); g.at({ x: go.x - 5 - 65 * lift * 0, y: 1052 + 245 * 0, r: wave(t, .5, 2.5) }, () => { mug(g, 330, 400, .84); g.line([[60, -300], [95, -520], [160, -560]], { w: 26 }); g.line([[60, -300], [95, -520], [160, -560]], { w: 13, color: "#ff6b6b" }); }); }
  });
});

// 9a ---------- fills its cells with sugar
const GOLD = "#ffc93c";
scene(from(9), at("9:because") - .07, (g, t) => {
  const su = at("sugar,"), t0 = from(9), y = 1445, s = 2.5; backdrop(g, ["#f2a65e", "#ffe7bd"], "#d98d5c", "#fff4e2", 1240, 1);
  const n = 7, hits = Array.from({ length: n }, (_, i) => t0 + .45 + i * .29), gold = keys(t, [t0 + .5, 0], [su + .1, 1]), chew = hits.reduce((v, h) => Math.max(v, bump(t, h - .12, .26)), 0);
  hero(g, { x: 540, y, s, crown: { full: 0, snow: 1 }, talk: chew, rest: { mood: "happy", A: [.3, .05], B: [.3, .05], look: [0, -.8] }, keys: [[su + .1, { mood: "proud", look: [0, 1], A: [.36, .1], B: [.36, .1], up: .03 }, .35]],
    belly: g => shirt(g, { k: 1 }, (g, w, h) => { cells(g, { x: -w - 10, y: -h / 2 - 10, w: 2 * w + 20, h: h + 20, size: 74, seed: 6, wall: "#2f7a3f", state: (i, x, y) => { const k = clamp(gold * 1.7 - (y + h / 2) / h * .7); return { fill: tint("#a5de72", "#ffd34f", k), inner: tint("#5bb054", "#f0a02c", k), face: Math.abs(x) < 50 ? { mood: k > .5 ? "joy" : "calm", look: [0, -.6], seed: i, blink: false } : null }; } }); for (let i = 0; i < 9; i++) { const k = clamp((t - t0 - .7 - i * .2) * 1.6); if (k > 0 && k < 1) g.at({ x: (rnd(i) - .5) * w * 1.5, y: -h / 2 + h * .8 * k, r: i * 40 + t * 90, a: 1 - into(k, .5, 1) }, () => sugar(g, 24)); } }) });
  for (let i = 0; i < n; i++) { const k = lin(t, hits[i] - .55, hits[i]); if (k > 0 && k < 1) { const p = arc([i % 2 ? 1130 : -50, 760 - 60 * (i % 3)], [540, 492], k, 330); g.at({ x: p[0], y: p[1], r: 300 * k * (i % 2 ? -1 : 1), s: 1 - .45 * into(k, .6, 1) }, () => sugar(g, 100)); } }
});

// 9b ---------- sweet water is harder to freeze
scene(at("9:because") - .07, to(9), (g, t) => {
  const sw = at("sweet"), hd = at("harder"), fz = at("9:freeze"), b = ease(t, sw + .25, hd) * (1 - ease(t, fz + .1, fz + .4)), fr = lin(t, hd - .15, fz + .05), x = 270, y = 1318;
  outdoors(g, { hour: 12.5, season: 3, near: false, sun: false }, (g, L) => { L.slant = -.3; grey(g, .16); 
    stand(g, x, y, L, g => hero(g, { x, y, s: .8, crown: { full: 0, snow: 1 }, scarf: null, rest: { mood: "think", A: [-.2, -.16], B: [.12, -.5], look: [1, .4] }, keys: [[hd, { cold: .6, mood: "worried", bend: -9 }, .35], [fz + .05, { cold: 0, bend: 4, mood: "joy", A: [.6, .75], B: [.55, .75], up: .03 }, .35]] }));
    const A = 592, B = 900, s = 1.12; g.shadow(A, 1326, 210); g.shadow(B, 1326, 210); const fk = ease(fr, 0, 1);
    dropGuy(g, { id: "plain", x: A, y: 1322, s, turn: .3, do: [shiver(ease(t, sw + .3, sw + .55), fk > .97 ? 0 : t)], face: { mood: t < sw + .4 ? "happy" : fr < .8 ? "cold" : "shocked", look: [0, -1], blink: false }, color: tint("#4aa8ea", "#a9daf5", fk) });
    if (fr > 0) { const H2 = 345 * fk; g.inside(c => c.rect(A - 200, 1332 - H2, 400, H2 + 4), () => g.at({ x: A, y: 1156 }, () => { g.rect(0, 0, 268, 340, { fill: "rgba(190,232,252,.55)", round: 26 }); g.line([[-104, -120], [-104, 60]], { w: 15, color: "#ffffff" }); g.line([[-104, 95], [-104, 112]], { w: 15, color: "#ffffff" }); g.line([[100, 30], [56, 130]], { w: 11, color: "#ffffff" }); })); if (fk > .95) impact(g, A, 1150, fz - .02, { r: 260, color: "#ffffff" }); }
    dropGuy(g, { id: "sweet", x: B + wave(t, .5, 9) * ease(t, fz - .5, fz), y: 1322, s, turn: -.3, color: "#ffc53d", shoes: "#e8604c", do: [hips(ease(t, sw, sw + .3) * (1 - ease(t, fz - .3, fz))), cheer(ease(t, fz - .3, fz), t)], face: { mood: t < fz - .2 ? "calm" : "joy", look: [-1, 0] }, over: (g, s) => { const k = clamp(out(t, sw - .2, sw + .1)); if (k > 0) g.at({ x: -4, y: 24 * s - 300 * (1 - k) }, () => { for (const d of [-1, 1]) g.shape([[d * 5, -16], [d * 52, -18], [d * 48, 14], [d * 26, 22], [d * 9, 12]], { fill: "#1b2438", line: 5 }); g.line([[-8, -12], [8, -12]], { w: 9 }); }); } });
    g.at({ x: B + 118, y: 1290, s: pop(t, sw - .1) }, () => sugar(g, 80)); 
    winter(g, 745, 330, 600, { blow: b, to: [745, 1240], wide: 330, mood: t > fz ? "shocked" : "angry", look: [0, 1] });
  });
});

// 10a ---------- a pine keeps its needles
const PINE = { bark: "#7b5a4a", crown: { kind: "pine", color: "#2f8a64", snow: 1 } };
scene(from(10), at("thinner") - .07, (g, t) => {
  const pi = at("pine"), ne = at("needles:"), y = 1318; outdoors(g, { hour: 17.9, season: 3, near: false, sun: false }, (g, L) => { L.slant = -.35;
    stand(g, 285, y, L, g => hero(g, { x: 285, y, s: .78, crown: { full: 0, snow: 1 }, rest: { mood: "cold", cold: 1, A: [-.4, 0], B: [-.4, -.1], look: [.2, 0] }, keys: [[pi + .3, { look: [1, -.6], mood: "worried" }, .3], [ne, { cold: 0, mood: "shocked", bend: -5, A: [.3, .2], B: [.4, -.4] }, .35]] }));
    stand(g, 765, y, L, g => hero(g, { ...PINE, id: "pine", seed: 4, x: 765, y, s: mix(.6, .98, act(t, from(10) - .15, pi + .25)), rest: { mood: "calm", A: [.3, -.5], B: [.3, -.5], look: [0, 0] }, keys: [[ne, { mood: "proud", A: [.45, .72], B: [.45, .72], up: .03 }, .4]] }));
    const k = lin(t, ne - .1, ne + .7); if (k > 0) for (let i = 0; i < 5; i++) g.at({ x: 590 + i * 95 + 20 * rnd(i), y: 380 + 190 * rnd(i + 4), s: bump(k, i * .1, .5) }, () => { for (let j = 0; j < 4; j++) g.line([[0, -30], [0, 30]].map(([a, b]) => { const w = j * Math.PI / 4; return [-b * Math.sin(w), b * Math.cos(w)]; }), { w: 9, color: "#fff7c2" }); });
  });
});
// 10b ---------- thinner pipes, smaller bubbles
scene(at("thinner") - .07, at("10:and") - .1, (g, t) => {
  const s = 1.9, y = 1395, tp = at("thinner"), sm = at("smaller"), bb = at("10:bubbles,"), cy = 1035, r = 212; backdrop(g, ["#6fb3c9", "#d6efef"], "#4f97a8", "#f2f8ff", 1240, 1);
  const R = (X, k, draw) => { g.at({ x: X, y: cy, s: k }, () => { g.circle(0, 0, r + 20, { fill: "#e7b683" }); g.inside(c => c.arc(0, 0, r, 0, 7), () => draw()); g.circle(0, 0, r, { fill: null }); }); };
  hero(g, { arms: 0, x: 268, y, s, crown: { full: 0, snow: 1 }, rest: { mood: "worried", look: [1, .3], A: [.2, -.95], B: [.2, -.9] }, keys: [[sm, { mood: "sad", look: [0, 1] }, .4]] });
  hero(g, { arms: 0, ...PINE, id: "pine", seed: 4, x: 812, y, s, rest: { mood: "calm", look: [0, .6], A: [.2, -.9], B: [.2, -.95] }, keys: [[sm, { mood: "proud", look: [-.7, .2] }, .4]] });
  R(268, pop(t, from(10) > 0 ? tp - .3 : 0, .35), () => { g.fill("#c98f5c"); pipe(g, [[0, 330], [0, -330]], { w: 270, wall: 20, color: "#a5683a", moved: gone(t, [0, 160], [sm, 160], [bb, 0]) }); const k = keys(t, [sm - .1, .3], [bb + .15, 1]); rascal(g, 0, 20 + 60 * (1 - k), 128 * k, "joy", [0, 0]); });
  R(812, pop(t, tp - .12, .35), () => { g.fill("#c98f5c"); for (let i = 0; i < 7; i++) { const X = -186 + i * 62; pipe(g, [[X, 330], [X, -330]], { w: 34, wall: 6, line: 5, color: "#8d5b40", moved: t * 210 + i * 40 }); for (let j = 0; j < 2; j++) { const k = pop(t, sm - .1 + rnd(i * 2 + j) * .4), Y = 230 - ((t * 120 + rnd(i * 3 + j) * 460) % 460); if (k > 0) airBubble(g, X, Y, 12 * k); } } });
});
// 10c ---------- wax keeps the water in
scene(at("10:and") - .1, to(10), (g, t) => {
  const wx = at("wax"), wi = at("10:water"), y = 900, s = 1.5; backdrop(g, ["#f7b9a0", "#fff0dc"], "#d99384", "#f4f8ff", 1240, 1);
  const k = mix(.38, 1, ease(t, wx - .35, at("10:the") + .05)), hx = 540 + mix(-560, 480, Math.min(1, k)), hand = [hx - 45, 700 - (hx - 540) * .087 + 20 * wave(t, .3, 1) * (k > .23 && k < .99)]; hero(g, { x: 180, y: 980, s: 1.05, id: "tree", crown: { full: 0, snow: 1 }, rest: { mood: "think", look: [1, .5], A: [-.2, -.16], B: [.3, -.8] }, keys: [[wi, { mood: "happy", A: [.3, .4] }, .4]] });
  hero(g, { ...PINE, id: "pine", seed: 4, x: 600, y: 1050, s: 1.5, rest: { mood: "calm", look: [0, 1], B: [.3, -.4], A: [.1, -.2] }, keys: [[-1, { A: { at: hand } }, .1], [wi + .1, { mood: "proud" }, .3]] });
  g.at({ x: 540, y: 1040, r: -5 }, () => { const N = [[-560, -70], [-300, -126], [200, -122], [400, -70], [505, 0], [400, 70], [200, 122], [-300, 126], [-560, 70]]; g.shape(N, { soft: true, fill: "#2f7f55", line: 10 }); g.inside(c => trace(c, N.map(([a, b]) => [a * .985, b * .8]), true), () => { g.fill("#8fd49a"); for (let i = 0; i < 16; i++) g.oval(-560 + i * 74, (i % 2 ? 38 : -38), 66, 58, { fill: "#a9e3ad", line: 3, ink: "#5fae77" }); });
    const X = mix(-560, 480, k); g.inside(c => c.rect(-700, -300, X + 700, 600), () => { g.shape(N.map(([a, b]) => [a * 1.012, b * 1.13]), { soft: true, fill: null, line: 24, ink: "#ffe69a" }); g.shape(N.map(([a, b]) => [a * 1.03, b * 1.24]), { soft: true, fill: null, line: 6 }); g.line([[-420, -96], [-60, -104], [230, -98]], { w: 15, color: "#ffffff", soft: true }); g.line([[300, -78], [345, -62]], { w: 15, color: "#ffffff" }); });
    [[-290, 0], [-40, 1], [210, 2]].forEach(([a, i]) => { const h = wi - .3 + i * .2, u = bump(t, h - .18, .36), v = t > h ? 1 : 0; g.at({ x: a, y: 34 - 62 * u, sy: 1 - .12 * bump(t, h - .05, .15), id: "in" + i }, () => { g.drop(0, 0, 54); g.face(0, 20, 82, { mood: u > .6 ? "angry" : v ? "worried" : "calm", look: [0, -1], seed: i }); }); g.at({}, () => impact(g, a, -104, h, { r: 80, n: 7, color: "#ffffff" })); });
    g.at({ x: X, y: -40, a: 1 }, () => { g.at({ r: 14 }, () => { g.rect(0, -240, 34, 250, { fill: "#d9534a", round: 15 }); g.rect(0, -120, 84, 40, { fill: "#c9ccd8" }); g.shape([[-42, -100], [42, -100], [50, 40], [22, 112], [0, 84], [-24, 116], [-50, 40]], { soft: false, fill: ["#f4d9a0", "#ffe69a"] }); }); });
  });
});

// 11 ---------- next year's leaves are packed in every bud
const bigBud = (g, h, k, t, awake) => { const u = h / 100, half = d => { g.shape([[0, 50], [d * 22, 46], [d * 37, 22], [d * 34, -8], [d * 18, -34], [0, -54]].map(p => p.map(v => v * u)), { soft: true, fill: "#b5603e" }); for (const [a, b, c] of [[4, 26, 26], [0, 6, 24], [-2, -14, 18]]) g.shape([[d * a, b + 16], [d * (a + c + 8), b + 8], [d * (a + c), b - 14], [d * (a + 5), b - 22]].map(p => p.map(v => v * u)), { soft: true, fill: b === 6 ? "#c9744c" : "#a85636", line: 6 }); };
  if (k > .02) { g.shape([[0, 48], [26, 38], [32, 10], [22, -20], [0, -46], [-22, -20], [-32, 10], [-26, 38]].map(p => p.map(v => v * u)), { soft: true, fill: "#f4e3b0" }); [[-15, 14, -14, 0], [15, 14, 14, 1], [0, -12, 0, 2], [0, 28, 0, 3]].forEach(([a, b, r, i]) => g.at({ x: a * u, y: b * u + wave(t, 2, 4, i / 4), r, s: u }, () => { g.shape([[0, 15], [13, 4], [9, -10], [0, -20], [-9, -10], [-13, 4]], { soft: true, fill: i % 2 ? "#79cf4f" : "#96de62", line: 1.4 }); g.line([[0, -15], [0, -8]], { w: 1.2, color: "#4b9a3a" }); g.face(0, 1, 20, { mood: i === 2 && awake ? "happy" : "sleepy", blink: i === 2 && awake ? false : undefined, look: [-1, -.4], cheeks: true, seed: i }); })); }
  for (const d of [-1, 1]) g.at({ x: d * 29 * u * k, y: 10 * u * k, r: d * 26 * k }, () => half(d)); if (k < .5) { g.line([[-14 * u, -50 * u], [-12 * u, -66 * u], [12 * u, -66 * u], [14 * u, -50 * u]], { w: 24, soft: true }); g.line([[-14 * u, -50 * u], [-12 * u, -66 * u], [12 * u, -66 * u], [14 * u, -50 * u]], { w: 10, color: "#ffd84d", soft: true }); g.rect(0, 4 * u, 14 * u, 11 * u, { fill: "#ffd84d", round: 8 }); } };
scene(from(11), to(11), (g, t) => {
  const lv = at("11:leaves"), pk = at("packed,"), ev = at("every"), bu = at("bud."), z = ease(t, at("inside") - .15, ev), k = clamp(act(t, pk - .2, pk + .2, .8)), x = mix(245, 440, z), y = mix(1545, 1318, z), s = mix(1.72, .92, z);
  outdoors(g, { hour: 14, season: 3, near: false, sun: false, cut: true }, (g, L) => { L.slant = null; if (z < 1) g.at({ a: 1 - z }, () => backdrop(g, ["#58b7a8", "#d5f3e2"], "#3f9a90", "#f2f9ff", 1240, 1));
    const h = mix(430, 230, z), show = act(t, at("already") - .1, at("already") + .35), bx = mix(785, 850, z), by = mix(840, 700, z) + 900 * (1 - show) * (1 - z);
    hero(g, { x, y, s, crown: { full: 0, snow: 1 - z * .4, budS: 1.7, buds: t > ev - .25 ? lin(t, ev - .25, bu + .5) : 0 }, rest: { mood: "worried", look: [0, 1], A: [.42, -.12], B: [.42, -.12] }, keys: [[lv + .05, { A: [.72, .05], B: [.45, .05], mood: "sad", tilt: 8, up: .02, look: [0, 0] }, .4], [at("already") + .15, { A: [.5, -.02], tilt: 0, mood: "happy", look: [1, 0] }, .4], [pk + .1, { mood: "proud", up: .03, look: [.9, .2] }, .3], [ev + .1, { A: [.9, .3], B: [.7, .75], mood: "joy", look: [0, -1] }, .4]] });
    if (t < lv + .55) { const q = pop(t, from(11) + .35) * (1 - lin(t, lv + .35, lv + .55)); g.at({ x: 790, y: 500, s: q }, () => { g.circle(-190, 190, 20, { fill: "#fff" }); g.circle(-150, 140, 32, { fill: "#fff" }); g.cloud(0, 0, 420, { fill: "#ffffff" }); g.at({ x: -70, y: 12, r: -25, s: 1.25 }, () => leafOne(g, 50, "#79cf4f", 7)); g.text("?", 95, 8, { size: 150, font: "hand", color: "#e8604c", quiet: true }); }); }
    if (show > 0) g.at({ x: bx, y: by, id: "bud" }, () => { g.glow(0, 0, h * .95, "#fff3b0", .8 * k); bigBud(g, h, k, t, t > pk + .55); });
  });
});

// 12, 13 ---------- not dead. It is waiting for the sun
scene(from(12), TIMES.length, (g, t) => {
  const no_ = at("12:not"), de = at("dead."), wa = at("waiting"), sun = at("sun."), x = 390, y = 1318, fl = de + .02, dawn = ease(t, wa - .1, sun + .05), op = lin(t, no_ - .02, no_ + .1);
  const zm = ease(t, from(12) + .1, no_ - .1) * (1 - ease(t, de - .3, de + .1)); g.cam({ x: mix(540, 490, zm), y: mix(960, 890, zm), zoom: 1 + .42 * zm }, g => outdoors(g, { hour: mix(28.2, 32.2, dawn), season: 3 + .42 * ease(t, sun - .4, 53.2), near: false, sun: false }, (g, L) => {
    const sy = mix(1480, 560, ease(t, wa + .2, sun + .1)), sx = 830; L.slant = -.7; L.side = 1; if (t > wa) g.inside(c => { ridge(1085, 190, 2.1).slice(0, -2).forEach((p, i) => i ? c.lineTo(...p) : c.moveTo(...p)); c.lineTo(W + 80, -50); c.lineTo(-80, -50); }, () => { g.glow(sx, sy, 900, "#ffe08a", .75 * dawn); g.sun(sx, sy, 140); });
    const rk = into(t, fl - .02, fl + .3), sr = 96 * rk - 9 * bump(t, fl + .3, .22); stand(g, 800, 1300, L, g => g.at({ x: 800, y: 1318, r: sr, a: 1 - lin(t, wa + .1, wa + .4) }, () => { g.rect(0, -110, 40, 230, { fill: "#a9744a" }); g.rect(0, -300, 340, 200, { fill: "#d9a566", round: 14, shade: true }); g.text("R.I.P.", 0, -298, { size: 100, font: "hand", quiet: true }); g.shape([[-172, -396], [172, -396], [150, -372], [60, -380], [-40, -366], [-120, -380]], { fill: "#ffffff", line: 0 }); }));
    const push_ = [fl - .02, { A: [1.12, .12], bend: 6, mood: "proud" }, .3]; stand(g, x, y, L, g => hero(g, { x, y, s: .92, wink: during(t, no_ - .1, de - .1, .02), shades: t > wa - .4 ? out(t, wa - .3, wa + .05) : 0, crown: { full: 0, snow: 1 - .8 * ease(t, sun, sun + .8), budS: 1.25, buds: 1, green: ease(t, sun - .05, sun + .75) }, rest: { mood: "asleep", A: [.24, -.76], B: [.24, -.76], bend: -4, tilt: 7 },
      keys: [[no_ + .05, { mood: "calm", tilt: 0, look: [1, 0] }, .22], push_, [wa - .1, { A: [.12, -.42], B: [.12, -.42], bend: 0, mood: "calm", look: [0, 0] }, .4], [sun + .05, { A: [.6, .78], B: [.6, .78], mood: "joy", up: .05, bend: 5 }, .45]] }));
    const wx = keys(t, [no_ + .3, 760], [de + .3, 800], [wa + .2, 830], [sun, 1500]); if (wx < 1450) winter(g, wx, 300, 560, { mood: t < no_ + .08 ? "proud" : t < wa ? "shocked" : "sad", look: t < wa ? [-.8, 1] : [1, .3] });
    g.falling("snow", Math.round(40 * (1 - dawn)), { bottom: 1330 });
  }));
});

change(from(11), page(.5));
