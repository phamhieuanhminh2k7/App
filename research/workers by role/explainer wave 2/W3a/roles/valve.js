function draw(g, t) {
  const V = S.geo.valve;
  const rp = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const flowing = S.on(t);
  const spray = S.boil(t);
  const k = S.flow(t) / 120;
  const cool = mix(0.2, 1, rp(t, line(10).s, line(11).e));
  const pulse = wave(t, 1.2, 6) * flowing;

  g.at({ id: "valve", x: V.x, y: V.y, s: 2 }, g => {
    // narrow tube body
    g.rect(0, 0, V.w, V.h, { fill: ["#b9c2cb", "#7a8590"], round: 12, line: 4 });
    // tight constriction rings
    g.rect(0, -40, V.w + 16, 14, { fill: "#5d6872", round: 6 });
    g.rect(0, 40, V.w + 16, 14, { fill: "#5d6872", round: 6 });
    // the very narrow outlet, pinched
    g.shape([[-8, -4], [8, -4], [8, 4], [-8, 4]], { fill: "#4a545d", line: 0 });

    // cold spray squirting out of the narrow tube
    if (spray > 0) {
      g.line([[0, -60], [4, -140], [30, -200]], {
        w: 14, color: tint("#9fd6ff", S.col.cold, cool), soft: true, draw: spray
      });
      g.circle(30, -200, 14 + pulse, { fill: S.col.cold });
    }

    // flow dots sliding through the pipe
    if (flowing > 0) {
      for (let i = 0; i < 4; i++) {
        const yy = 90 - ((S.flow(t) * 0.8 + i * 45) % 180);
        g.circle(0, yy, 7, { fill: S.col.cold, line: 0 });
      }
    }
  });
}

function drawTop(g, t) {
  const V = S.geo.valve;
  if (t >= line(10).s && t <= line(11).e) {
    g.label("valve", [V.x, V.y], [-220, -40], { at: at("narrow") });
  }
}
