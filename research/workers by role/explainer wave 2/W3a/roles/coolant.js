function draw(g, t) {
  const P = S.geo.pipes;
  const flow = S.flow(t);
  const cold = S.col.cold;
  const hot = S.col.hot;
  const warm = tint(hot, cold, 0.5);

  const run = (pts, color) => {
    pipe(g, pts, { w: 70, full: 1, moved: flow, color });
    stream(g, pts, {
      n: 9,
      moved: flow,
      draw: (g, i, k) => {
        g.circle(0, 0, 14, { fill: color });
      }
    });
  };

  g.at({ id: "coolant" }, g => {
    // cold gas returning from the evaporator to the compressor
    run(P.evapToComp, cold);
    // hot gas from the compressor to the condenser
    run(P.compToCond, hot);
    // warm liquid from the condenser to the valve
    run(P.condToValve, warm);
    // freezing spray from the valve back into the evaporator
    run(P.valveToEvap, cold);
  });
}
