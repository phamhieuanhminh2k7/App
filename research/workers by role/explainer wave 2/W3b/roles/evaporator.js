function draw(g, t) {
  const cold = S.cold(t);
  const boil = S.boil(t);
  const e = S.geo.evaporator;

  g.at({ x: e.x, y: e.y, id: "evaporator" }, g => {
    // Serpentine cold coil, 520 wide, centred on its own 0, 0
    const pts = [];
    for (let i = 0; i <= 8; i++) pts.push([-260 + i * 65, i % 2 ? 50 : -50]);
    g.line(pts, { w: 20, color: S.col.evaporator, soft: true });

    // Frost grows on the coil while it is freezing
    if (cold > 0.05) {
      for (let i = 0; i < pts.length; i++) {
        const [x, y] = pts[i];
        g.circle(x, y - 22, (14 + 6 * cold) * cold + 4, { fill: "rgba(255,255,255,0.85)", line: 0 });
      }
    }

    // Coolant boiling into gas: bubbles rise while it boils
    if (boil > 0.05) {
      for (let i = 0; i < 5; i++) {
        const k = (t * 1.5 + i * 0.2) % 1;
        g.circle(-220 + i * 110, 20 - k * 60, 9 * boil, { fill: "#dff0f7", line: 0 });
      }
    }
  });
}

function drawTop(g, t) {
  const e = S.geo.evaporator;
  g.label("evaporator", [e.x, e.y], [0, -175], { at: at("spray") });
}
