// Condenser: the black hot coil on the back of the fridge.
function draw(g, t) {
  const c = S.geo.condenser;
  const hot = S.hotK(t);
  const k = S.heatOut(t);
  const col = tint(S.col.black, S.col.hot, hot);

  // Zigzag coil points, relative to the middle of the condenser
  const pts = [];
  for (let i = 0; i <= 7; i++) {
    pts.push([i % 2 ? 22 : -22, -330 + i * 90]);
  }

  // Coil sways slightly while heat leaves, so the picture acts with the line
  const sway = k * 6 * Math.sin(t * 4);

  g.at({ id: "condenser", x: c.x + sway, y: c.y }, g => {
    g.rect(0, 0, c.w, c.h, { fill: "#2a2a2a", round: 14 });
    g.line(pts, { w: 12, color: col, soft: true, draw: 1 });
    if (k > 0) {
      g.glow(0, 0, 260, S.col.hot);
    }
  });
}
