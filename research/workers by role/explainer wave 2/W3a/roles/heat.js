// heat: orange arrows and waves moving from the food and inside air into the cold coil,
// and from the black coil out into the kitchen. Only heat is drawn here.

function draw(g, t) {
  const G = S.geo;
  const rp = (x, a, b) => Math.min(1, Math.max(0, (x - a) / (b - a)));

  // the compressor runs from line 3 until line 13, and again from line 14
  const on = (t >= line(3).s && t < line(13).s) || t >= line(14).s ? 1 : 0;

  // heat from the warm food starts in line 1 and grows through line 2,
  // then fades as the cold coil takes it in (line 4)
  const foodK = rp(t, 0.2, 3.9) * (1 - rp(t, line(4).s, line(4).s + 0.6));

  // heat entering the cold coil while the compressor runs (lines 4 to 5)
  const inK = on * rp(t, line(4).s, line(5).e);

  // heat leaving the black coil into the kitchen (line 8)
  const outK = on * rp(t, line(8).s, line(8).e);

  // a small moving offset, so the heat is seen to travel
  const wig = Math.sin(t * 6) * 10;

  if (foodK > 0.001) {
    g.at({ id: "heat" }, g => {
      // waves rising from the warm food, into the inside air
      for (let i = 0; i < 3; i++) {
        const x = 460 + i * 80;
        const k = rp(foodK, i * 0.2, 1);
        g.line([[x, 730 - wig * 0.3], [x, 640 - wig * 0.3]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
      g.arrow([480, 730], [420, 540], {
        bend: -40, draw: foodK, color: S.col.heat, w: 16
      });
    });
  }

  if (inK > 0.001) {
    g.at({ id: "heat" }, g => {
      // from the inside air on the right of the cold coil into the coil
      g.arrow([760, 620], [700 + wig, 520], {
        bend: 50, draw: inK, color: S.col.heat, w: 16
      });
      // heat waves rising up into the cold coil underneath it
      for (let i = 0; i < 3; i++) {
        const x = 400 + i * 140;
        const k = rp(inK, i * 0.2, 1);
        g.line([[x, 580], [x, 500]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
    });
  }

  if (outK > 0.001) {
    g.at({ id: "heat" }, g => {
      // arrows leaving the black coil to the right, into the kitchen (kept inside x 40 to 1040)
      const ys = [520, 680, 840];
      for (let i = 0; i < ys.length; i++) {
        const k = rp(outK, i * 0.25, 1);
        g.arrow([1000, ys[i]], [1030 + wig * 0.2, ys[i] - 50], {
          bend: -20, draw: k, color: S.col.heat, w: 16
        });
      }
      // waves arcing up out of the top of the black coil
      for (let i = 0; i < 2; i++) {
        const x = 920 + i * 50;
        const k = rp(outK, 0.3 + i * 0.2, 1);
        g.line([[x, 270 - wig * 0.4], [x + 20, 220 - wig * 0.4]], {
          w: 14, color: S.col.heat, soft: true, draw: k, dash: [20, 16]
        });
      }
    });
  }
}

function drawTop(g, t) {
  // no labels from heat: the top part of the picture is left for the other workers
}
