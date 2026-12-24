// Role: valve. The very narrow tube (expansion valve) between the condenser and the cold coil.
function draw(g, t) {
  const v = S.geo.valve;
  const c = S.cold(t);            // 0 = warm, 1 = freezing
  const warm = S.col.hot;
  const cold = S.col.cold;
  const pipeCol = tint(warm, cold, c);

  g.at({ id: "valve" }, g => {
    // small cold halo around the narrow tube, kept inside the top band, fades in after line 11
    g.at({ x: v.x, y: v.y, a: c }, g => {
      g.circle(0, 0, 50, { fill: cold, line: 0 });
    });

    // the pipe run through the valve, colour turns from hot to cold
    g.line([[600, 240], [800, 240]], { w: 26, color: pipeCol, soft: true });

    // the valve body: a narrow block
    g.rect(v.x, v.y, v.w, v.h, { fill: S.col.valve, round: 10 });

    // the very narrow slit the coolant squirts through
    g.rect(v.x, v.y, 26, 8, { fill: "#2b2f35", round: 4 });

    // coolant squirting through, only while the compressor-driven flow runs
    stream(g, [[600, 240], [800, 240]], {
      n: 7,
      moved: S.flow(t),
      draw: (g, i, k) => {
        g.circle(0, 0, 9, { fill: S.col.coolant, line: 0 });
      },
    });
  });
}

function drawTop(g, t) {
  g.label("tiny opening", [700, 240], [0, -70], { at: at("squirts") });
}
