// "Why popcorn pops". One kernel is the actor all the way: it wishes to pop, the hard shell is its enemy.
const TBL = 1300;                                                        // the table top: the actor's feet stand here
const HERO = { x: 540, y: TBL };
const CLOSE = { x: 540, y: 1111, zoom: 1.8 };                            // the kernel big, its feet at y 1300
const MID = { x: 540, y: 1050, zoom: 1.2 };

// the kernel: round, golden, going white when it pops (p 0..1); sh = the shell's rim, cr = a crack (0..1)
function kernel(g, t, o = {}) {
  const p = o.puff ?? 0, sc = o.grow ?? 1, sh = o.shell ?? 0, cr = o.crack ?? 0;
  alive(g, { id: "hero", x: o.x ?? HERO.x, y: o.y ?? TBL, w: 330, h: 300, legs: 70, limb: "#c98a2e", faceAt: [0, 16], face: { blink: false, ...(o.face ?? { mood: "calm" }) }, do: o.do ?? [] }, g => {
    if (o.fuse !== undefined) { g.line([[0, -140], [30, -200], [80, -215]], { w: 10, color: "#3a2a1a", draw: 1 }); g.at({ x: 80, y: -215, s: o.fuse }, g => flame(g, 0, 0, 120)); }
    if (p > .02) for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2 + .3; g.circle(Math.cos(a) * 150 * sc * p, Math.sin(a) * 140 * sc * p, 64 * p * (.8 + .4 * rnd(i)), { fill: "#fffdf6" }); }
    g.oval(0, 0, 330 * sc, 300 * sc, { fill: [tint("#fff0b8", "#fffdf6", p), tint("#e9b048", "#eee8d6", p)], shade: true, line: sh > 0 ? 9 + 22 * sh : LOOK.line, ink: sh > 0 ? "#6e4a22" : LOOK.ink });
    if (cr > 0) g.line([[-60, -90], [-20, -40], [25, -95], [70, -50]], { w: 9, color: "#6e4a22", draw: cr });
  });
}

// the kitchen with the kernel on the table, the camera close
function kitchenShot(g, t, body, cam = CLOSE) {
  g.cam(cam, g => kitchen(g, { table: {} }, (g, L) => stand(g, HERO.x, TBL, L, g => body(g, L))));
}

// inside the kernel (cut open): starch in cells that go soft, and the water drop; steam = the drop grows into a cloud
function inside(g, t, o = {}) {
  g.fill(["#fff6d6", "#f2cf70"]);
  cells(g, { size: 250, state: () => ({ hurt: o.soft ?? 0, fill: "#fff0bf" }) });
  if (o.steam) {
    const k = ease(t, at("4:steam") - .2, at("room"));
    g.at({ x: 540, y: 900, s: pop(t, at("2:water"), .5) * (1 - ease(t, at("4:steam") - .2, at("4:steam") + .2)) }, g => g.drop(0, 0, 120));
    g.cloud(540, 900, 140 + 640 * k, { fill: "#ffffff" });
  } else {
    g.at({ x: 540, y: 900, s: pop(t, at("2:water"), .5) }, g => g.drop(0, 0, 130));
    g.at({ x: 540, y: 900 }, g => g.face(0, 30, 110, { mood: ["calm", "worried", o.soft ?? 0] }));
  }
}

// 1. line 1: the kernel on the table; its fuse catches on "bomb"
scene(from(1), from(2), (g, t) => kitchenShot(g, t, (g) => kernel(g, t, {
  grow: 1 + .025 * wave(t, 1.6, 1), face: { mood: ["happy", "scared", lin(t, at("bomb") - .1, at("bomb") + .2)] }, fuse: pop(t, at("bomb")) })));

// 2. line 2: the kernel opens up on "inside"; the water is trapped on "water"
scene(from(2), from(3), (g, t) => {
  const k = ease(t, at("2:inside") - .3, at("2:inside") + .5) * (1 - ease(t, at("there") - .2, at("there") + .3));
  dive(g, { k, x: 540, y: 904, r: 60, ring: pop(t, at("2:inside") - .4), outer: g => kitchenShot(g, t, (g) => kernel(g, t, { face: { mood: "worried" } })), inner: g => inside(g, t) });
});

// 3. line 3: the heat comes on "heat"; the kernel looks worried
scene(from(3), from(4), (g, t) => kitchenShot(g, t, (g) => {
  kernel(g, t, { face: { mood: ["happy", "worried", lin(t, at("heat") - .1, at("heat") + .4)] } });
  heat(g, 540, 1280, 700, 170, { k: lin(t, at("turn"), at("heat")), color: "#ff8a3d" });
}));

// 4. line 4: the water becomes steam; the cut-open view shows it swell to fill the kernel
scene(from(4), from(5), (g, t) => {
  const k = ease(t, at("4:water") - .4, at("4:water") + .3) * (1 - ease(t, at("room") + .1, at("room") + .5));
  dive(g, { k, x: 540, y: 904, r: 60, ring: pop(t, at("4:water") - .3), outer: g => kitchenShot(g, t, (g) => kernel(g, t, { face: { mood: "worried" } })), inner: g => inside(g, t, { steam: 1 }) });
});

// 5. line 5: the shell will not let it out: the rim goes dark and thick, the kernel shakes
scene(from(5), from(6), (g, t) => {
  const sh = ease(t, at("5:shell") - .5, at("5:shell") + .3);
  kitchenShot(g, t, (g) => kernel(g, t, { shell: sh, x: HERO.x + wave(t, .14, 5 * sh), face: { mood: ["worried", "angry", lin(t, at("5:out") - .4, at("5:out"))] } }));
});

// 6. line 6: the steam pushes harder and harder: the kernel swells and shakes more
scene(from(6), from(7), (g, t) => {
  const k = ease(t, at("6:steam"), at("6:harder", 2));
  kitchenShot(g, t, (g) => kernel(g, t, { shell: 1, grow: 1 + .22 * k, x: HERO.x + wave(t, .14, 4 + 8 * k), face: { mood: ["angry", "scared", k] } }));
});

// 7. line 7: inside, the starch goes soft like jelly: the cells sag
scene(from(7), from(8), (g, t) => {
  const k = ease(t, at("7:starch") - .4, at("7:starch") + .3) * (1 - ease(t, at("Then") - .5, at("Then") - .1));
  dive(g, { k, x: 540, y: 904, r: 60, ring: pop(t, at("7:starch") - .3), outer: g => kitchenShot(g, t, (g) => kernel(g, t, { face: { mood: "sad" } })), inner: g => inside(g, t, { soft: ease(t, at("7:starch"), at("7:jelly")) }) });
});

// 8. line 8: the shell cracks on "cracks", a burst on the word
scene(from(8), from(9), (g, t) => kitchenShot(g, t, (g) => {
  kernel(g, t, { shell: 1, crack: lin(t, at("Then"), at("cracks")), face: { mood: ["scared", "shocked", lin(t, at("cracks") - .1, at("cracks") + .2)] } });
  impact(g, 540, 1080, at("cracks"), { r: 170, color: "#fff8d0" });
}));

// 9. line 9: "in a blink" the steam blows out and the soft starch foams up
scene(from(9), from(10), (g, t) => {
  const k = out(t, at("blink"), at("blows"));
  kitchenShot(g, t, (g) => {
    g.glow(540, 1080, 520, "#ffffff", bump(t, at("blink"), .5));
    for (let i = 0; i < 16; i++) { const a = rnd(i) * Math.PI * 2, d = (260 + rnd(i + 4) * 300) * k; g.circle(540 + Math.cos(a) * d, 1080 + Math.sin(a) * d * .9, (40 + 60 * rnd(i + 8)) * k, { fill: "#fffdf8", line: LOOK.line }); }
    kernel(g, t, { puff: ease(t, at("blows"), at("9:foam")), face: { mood: ["shocked", "happy", lin(t, at("9:foam") - .2, at("9:foam") + .2)] } });
  });
});

// 10. line 10: the foam hits the cold air and freezes into a crazy white shape
scene(from(10), from(11), (g, t) => {
  g.fill(["#cfeaf7", "#ffffff"]); g.falling("snow", 40);
  g.cam(CLOSE, g => {
    g.ground(1300, "#eef8ff", { hill: 16 });
    g.ground(1560, "#cfe6f5", { hill: 40, seed: 2 });                  // a second, nearer layer of cold floor under the subtitles
    for (let i = 0; i < 12; i++) g.circle(rnd(i) * 1080, 1600 + rnd(i + 3) * 260, 26 + rnd(i + 5) * 46, { fill: "#ffffff", line: 0 });   // foam lying on the floor
    crystal(g, 540, 1080, { dir: -90, spread: 60, r: 400, k: ease(t, at("freezes") - .1, at("shape")) });
    kernel(g, t, { puff: 1, face: { mood: ["cold", "happy", lin(t, at("shape") - .2, at("shape") + .2)] } });
  });
});

// 11. line 11: the kick: the white popcorn leaps out of the pan
scene(from(11), from(12), (g, t) => {
  const k = lin(t, at("kick"), at("11:out") + .3), p = arc([540, 1300], [760, 700], k, 420);
  g.cam(MID, g => {
    kitchen(g, { table: {} }, (g, L) => {
      kernel(g, t, { puff: 1, x: p[0], y: p[1], do: [cheer(lin(t, at("kick"), at("11:jumps")), t)], face: { mood: ["joy", "happy", 1] } });
    });
  });
});

// 12. line 12: the ones that never pop: a row of kernels, the hero among them, all unhappy
scene(from(12), from(13), (g, t) => g.cam(MID, g => kitchen(g, { table: {} }, (g, L) => {
  for (let i = 0; i < 5; i++) { const x = 120 + i * 210; if (i === 2) continue; g.at({ x, y: 1280 }, g => { g.oval(0, 0, 170, 150, { fill: ["#ffe08a", "#e9b048"], shade: true }); g.face(0, -6, 95, { mood: "sad", look: [0, 0] }); }); }
  kernel(g, t, { x: 540, face: { mood: ["calm", "sad", lin(t, at("12:ones") - .2, at("12:pop") + .2)] } });
})));

// 13. line 13: the ones with a tiny crack: their steam drifts out of the crack and is gone
scene(from(13), TIMES.length, (g, t) => {
  g.cam(CLOSE, g => kitchen(g, { table: {} }, (g, L) => stand(g, HERO.x, TBL, L, g => {
    kernel(g, t, { crack: ease(t, at("13:most"), at("13:crack")), do: [shiver(ease(t, at("13:most"), at("13:tiny")), t)], face: { mood: ["happy", "sad", lin(t, at("13:lost") - .1, at("13:lost") + .3)] } });
    for (let i = 0; i < 3; i++) { const k = lin(t, at("13:crack") + i * .6, TIMES.length - .3); if (k > 0 && k < 1) g.cloud(470 + i * 60, 1000 - k * 300, 150 * (1 + k * .5), { fill: `rgba(255,255,255,${.9 * (1 - k)})`, line: 0 }); }
  })));
});
