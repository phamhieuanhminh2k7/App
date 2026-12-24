scene(0, TIMES.length, (g, t) => { g.fill("#dde"); g.at({ x: 540, y: 600, id: "food" }, g => g.circle(0, 0, 100 + 10 * Math.sin(t * 3), { fill: "#fa0" })); g.text("COLD", 540, 200, { size: 90 }); });
