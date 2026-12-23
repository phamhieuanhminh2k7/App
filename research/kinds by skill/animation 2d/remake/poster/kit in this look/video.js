LOOK.line = 0; LOOK.ink = "#0b1030"; LOOK.grain = .12;
scene(0, 1, (g, t) => outdoors(g, { hour: 23, season: 3 }, (g, L) => stand(g, 470, 1310, L, g => yearTree(g, 470, 1310, 980, { season: 3, face: { mood: "worried" } }))));
scene(1, 2, (g, t) => { g.fill("#1a2258"); cells(g, { size: 250, state: () => ({ hurt: .3 }) }); crystal(g, 500, 800, { dir: -90, spread: 60, r: 400, k: 1 }); });
scene(2, 3, (g, t) => { g.fill("#1a2258"); pipe(g, [[500, 0], [500, 1900]], { w: 300, full: 1, moved: 100 }); airBubble(g, 500, 800, 90); molecule(g, 500, 1200, 80, { face: { mood: "happy" } }); });
scene(3, TIMES.length, (g, t) => { g.fill("#3450a8"); beast(g, { kind: "fox", x: 300, y: 900, h: 300, turn: 1 }); bird(g, { x: 700, y: 500, h: 190, fly: 1 }); g.tree(760, 1300, 700, { kind: "pine", snow: 1 }); });
