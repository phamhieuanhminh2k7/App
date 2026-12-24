function draw(g, t) {}

function drawTop(g, t) {
  const on = n => t >= line(n).s && t <= line(n).e;
  if (on(2)) g.label("Flap lifts up", [470, 847], [0, -430], { at: line(2).s });
  if (on(3)) g.label("Tank water", [400, 680], [-200, -280], { at: line(3).s });
  if (on(4)) g.label("The trap", [200, 975], [20, -55], { at: line(4).s });
  if (on(5)) g.label("Pulled away", [145, 1240], [160, 0], { at: line(5).s });
  if (on(6)) g.label("Float drops", t => [300, S.floatY(t)], [-40, -330], { at: line(6).s });
  if (on(7)) g.label("Tap closes", [150, 530], [0, -130], { at: line(7).s });
}
