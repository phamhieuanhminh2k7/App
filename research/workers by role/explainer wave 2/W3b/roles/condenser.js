// Condenser: the black hot coil on the back of the fridge.
function draw(g, t) {
  const c = S.geo.condenser;
  const hot = S.hotK(t);
  const out = S.heatOut(t);
  // warm pulse during line 15: the back of the fridge feels warm
  const warm = bump(t, line(15).s, line(15).e - line(15).s);
  const fin = tint(S.col.condenser, S.col.hot, Math.min(1, hot * 0.6 + warm * 0.5));

  g.at({ id: "condenser" }, g => {
    // the coil body, turning orange-red as the gas gets hot
    g.rect(c.x, c.y, c.w, c.h, { fill: fin, round: 12 });

    // the zigzag pipe across the body
    const pts = [];
    const top = c.y - c.h / 2 + 30;
    const step = (c.h - 60) / 10;
    for (let i = 0; i <= 10; i++) {
      pts.push([c.x + (i % 2 ? 26 : -26), top + i * step]);
    }
    g.line(pts, { w: 10, color: "#111111", soft: true });

    // heat leaving into the room, to the right of the coil
    if (out > 0) {
      for (let i = 0; i < 3; i++) {
        const y = c.y - 200 + i * 200;
        g.arrow([1000, y], [1035, y], { draw: out, color: S.col.heat, w: 14 });
      }
    }

    // during line 15: extra heat arrows slide out from the coil and pulse
    if (warm > 0) {
      const slide = (t - line(15).s) * 60;
      for (let i = 0; i < 4; i++) {
        const y = c.y - 300 + i * 200;
        const x0 = 1000 - (slide % 60) + i * 8;
        g.arrow([x0 - 30, y], [x0 + 10, y], { draw: warm, color: S.col.heat, w: 14 });
      }
    }
  });
}

function drawTop(g, t) {
  const c = S.geo.condenser;
  g.label("hot coil", [c.x, c.y], [0, -420], { at: at("leaks") });
}
