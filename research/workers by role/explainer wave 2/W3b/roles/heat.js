// Role: heat. Orange arrows from the food and inside air into the cold coil,
// and from the black coil out into the kitchen.
function rrH(t, a, b) {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
}

function draw(g, t) {
  const kIn = S.heatIn(t);
  const kOut = S.heatOut(t);
  // Heat shown from the start: orange arrows leave the cabinet (line 1).
  const kIntro = rrH(t, line(1).s, line(1).s + 0.6) * (1 - rrH(t, line(1).e - 0.5, line(1).e));

  g.at({ id: "heat" }, g => {
    // Line 1: heat moves out of the fridge, shown from the first second.
    if (kIntro > 0.01) {
      for (const y of [420, 600, 780]) {
        g.arrow([880, y], [1030, y], { bend: 0, draw: kIntro, color: S.col.heat, w: 16 });
      }
    }

    // Heat from the warm food and inside air, rising into the cold coil (lines 2-5).
    if (kIn > 0.01) {
      const starts = [
        [330, 880], [400, 880], [470, 880],
        [620, 800], [700, 800],
      ];
      for (const [x, y] of starts) {
        g.arrow([x, y], [x, 520], { bend: 0, draw: kIn, color: S.col.heat, w: 16 });
      }
    }

    // Heat leaving the black coil into the kitchen (line 8 onward).
    if (kOut > 0.01) {
      for (const y of [420, 600, 780]) {
        g.arrow([940, y], [1035, y], { bend: 0, draw: kOut, color: S.col.heat, w: 16 });
      }
    }
  });
}
