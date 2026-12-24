// Labels only: at most 7 short labels, each timed to its line.
function drawTop(g, t) {
  g.label("cabinet", [300, 210], [0, 0], { at: line(1).s });
  g.label("refrigerant", [160, 800], [150, -40], { at: line(3).s });
  g.label("evaporator", [540, 430], [0, -110], { at: line(4).s });
  g.label("motor", [540, 1200], [0, -130], { at: line(6).s });
  g.label("condenser", [960, 760], [-150, 0], { at: line(8).s });
  g.label("valve", [700, 240], [0, -60], { at: line(10).s });
  g.label("switch", [790, 600], [0, -90], { at: line(13).s });
}
