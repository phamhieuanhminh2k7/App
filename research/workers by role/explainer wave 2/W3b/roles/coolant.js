function draw(g, t) {
  const P = S.geo.pipes;
  const num = (v, fallback) => (typeof v === "number" && Number.isFinite(v) ? v : fallback);
  const moved = Math.max(0, num(S.flow(t), 0));
  const hot = Math.min(1, Math.max(0, num(S.hotK(t), 0)));
  const coldSide = S.col.cold;
  const warm = tint(S.col.cold, S.col.hot, hot) || S.col.hot;
  const liquid = tint(S.col.hot, S.col.cold, 0.4) || S.col.coolant;

  g.at({ id: "coolant" }, g => {
    // Low-pressure return: evaporator to compressor
    pipe(g, P.evapToComp, { w: 70, full: 1, moved, color: coldSide });
    stream(g, P.evapToComp, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.cold })
    });

    // High-pressure hot side: compressor to condenser
    pipe(g, P.compToCond, { w: 70, full: 1, moved, color: warm });
    stream(g, P.compToCond, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.hot })
    });

    // Condenser to valve: liquid cooling down
    pipe(g, P.condToValve, { w: 70, full: 1, moved, color: liquid });
    stream(g, P.condToValve, {
      n: 9, moved,
      draw: (g, i, k) => g.circle(0, 0, 14, { fill: S.col.coolant })
    });

    // Very narrow valve tube back into the evaporator
    pipe(g, P.valveToEvap, { w: 40, full: 1, moved, color: coldSide });
    stream(g, P.valveToEvap, {
      n: 5, moved,
      draw: (g, i, k) => g.circle(0, 0, 10, { fill: S.col.cold })
    });
  });
}

function drawTop(g, t) {
  g.label("hot gas", [560, 210], [0, 0], { at: at("7:hotter") });
}
