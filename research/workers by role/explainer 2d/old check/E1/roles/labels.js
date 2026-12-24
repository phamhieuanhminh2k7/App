function draw(g, t) {}

function drawTop(g, t) {
  const L = (n, text, thing, off) => {
    if (t >= line(n).s && t < line(n).e) g.label(text, thing, off, { at: line(n).s });
  };
  L(1, "Tank", [670, 720], [0, -260]);
  L(2, "Lever", [440, 640], [-150, -170]);
  L(2, "Seal", [610, 876], [-90, -410]);
  L(4, "Trap", [850, 1030], [130, -70]);
  L(5, "Tap", [880, 590], [80, -110]);
  L(6, "Ball", t => [730, S.floatY(t)], [0, -360]);
}
