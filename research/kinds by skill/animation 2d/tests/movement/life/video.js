// One held picture, six ways: 1 dead, 2 drift, 3 breath and sway, 4 trembling line, 5 all small (the one to use), 6 too much
const held = (g, t, life, dead) => { g.fill(["#bfe3f2", "#f3f7ea"]); g.ground(1120, "#a9d38f", { hill: 50, line: 5 }); g.ground(1240, "#7cbf6b", { hill: 26, seed: 3, line: 7 }); const real = g.t; if (dead) g.t = 0;
  g.at({ x: 330, y: 1290, ...life(1) }, g => g.tree(0, 0, 820, { sway: 0, face: { mood: "think", look: [1, 0], blink: !dead } })); g.person({ id: "ana", x: 800, y: 1330, h: 540, long: true, shirt: "#e8604c", turn: -1, handR: [.24, .5], face: { mood: "calm", blink: !dead }, seed: 2 });
  g.at({ x: 560, y: 1690, ...life(2) }, g => { g.shape([[-150, 0], [-130, -90], [-20, -130], [110, -100], [160, 0]], { soft: true, fill: "#97a1b2", shade: true }); }); g.at({ x: 860, y: 1760, ...life(3) }, g => { for (const d of [-1, 0, 1]) g.line([[0, 0], [d * 30, -80], [d * 70, -130]], { w: 12, color: "#3f8f55", soft: true }); }); g.at({ x: 200, y: 1800, ...life(4) }, g => { for (const d of [-1, 0, 1]) g.line([[0, 0], [d * 30, -80], [d * 70, -130]], { w: 12, color: "#3f8f55", soft: true }); }); g.t = real; };
const none = () => ({}), soft_ = t => n => alive(t, n);
scene(0, to(1), (g, t) => held(g, t, none, true));
scene(from(2), to(2), (g, t) => drift(g, t, from(2), to(2), { x: 520, y: 760, by: .03 }, g => held(g, t, none, true)));
scene(from(3), to(3), (g, t) => held(g, t, soft_(t)));
scene(from(4), to(4), (g, t) => boil(g, g => held(g, t, none, true)));
scene(from(5), to(5), (g, t) => drift(g, t, from(5), to(5), { x: 520, y: 760, by: .025 }, g => boil(g, { size: 1.6 }, g => held(g, t, soft_(t)))));
scene(from(6), to(6), (g, t) => drift(g, t, from(6), to(6), { x: 520, y: 760, by: .2 }, g => boil(g, { size: 8, fps: 15 }, g => held(g, t, n => alive(t * 3, n, 4)))));
