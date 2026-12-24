function draw(g, t) {
  const ramp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const on = S.on(t);
  const cold = S.cold(t);
  const boil = S.boil(t);
  const spray = ramp(t, line(4).s, line(5).e) * (1 - ramp(t, line(5).e, line(5).e + 0.4));
  const drawK = ramp(t, line(4).s, line(4).e);

  g.at({ id: "evaporator" }, g => {
    // soft cold glow around the coil
    g.glow(540, 420, 260, "rgba(58,143,216," + (0.12 + 0.25 * cold).toFixed(3) + ")");

    // the coil: a serpentine blue pipe inside the fridge
    const coil = [[330, 360], [750, 360], [750, 420], [330, 420], [330, 480], [750, 480]];
    g.line(coil, { w: 34, color: S.col.cold, soft: true, draw: drawK });
    g.line(coil, { w: 10, color: light(S.col.cold), soft: true, draw: drawK });

    // frost on the coil, grows while the inside gets cold
    const frostA = (0.15 + 0.6 * cold).toFixed(3);
    for (let i = 0; i < 12; i++) {
      const x = 345 + i * 35;
      const y = i % 2 === 0 ? 352 : 488;
      g.circle(x, y, 14 + 6 * cold, { fill: "rgba(220,242,255," + frostA + ")", line: 0 });
    }

    // freezing spray droplets moving along the coil
    for (let i = 0; i < 7 && spray > 0; i++) {
      const p = ((t - line(4).s) * 0.35 + i / 7) % 1;
      const x = 330 + 420 * p;
      const y = [360, 420, 480][i % 3];
      g.circle(x, y, 9, { fill: light(S.col.cold), line: 0, a: spray });
    }

    // gas bubbles rising while the spray boils
    for (let i = 0; i < 6 && boil > 0; i++) {
      const p = ((t - line(5).s) * 0.3 + i / 6) % 1;
      const x = 380 + i * 60;
      const y = 480 - 120 * p;
      g.circle(x, y, 9 + 4 * p, { fill: "rgba(255,255,255," + (0.8 * boil).toFixed(3) + ")", line: 0 });
    }
  });
}

function drawTop(g, t) {
  g.label("evaporator", [540, 420], [0, -110], { at: at("freezing") });
  g.label("vapour forming", [540, 420], [0, 110], { at: at("drinks") });
}
