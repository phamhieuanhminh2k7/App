function draw(g, t) {
  const C = S.col, G = S.geo;

  // Room: wall behind, floor in front (painted to every edge)
  g.fill([C.wall, "#e9dcc6"]);
  g.rect(540, 1620, 1080, 600, { fill: C.floor, line: 0 });

  // Tank: open-top box with a floor that has a gap for the outlet
  g.at({ id: "tank" }, g => {
    const w = 12, col = C.line;
    g.line([[470, 560], [470, 860]], { w, color: col });
    g.line([[960, 560], [960, 860]], { w, color: col });
    g.line([[470, 860], [600, 860]], { w, color: col });
    g.line([[700, 860], [960, 860]], { w, color: col });
  });

  // Bowl: white china with its outline, plus the short neck to the tank outlet
  g.at({ id: "bowl" }, g => {
    g.line([[610, 860], [610, 940]], { w: 12, color: C.line });
    g.line([[690, 860], [690, 940]], { w: 12, color: C.line });
    g.shape(G.bowlPts, { fill: C.china });
  });

  // Pipe (the trap): outline first, then the white inside it
  g.at({ id: "pipe" }, g => {
    g.line(G.pipePts, { w: G.pipeW + 14, color: C.line });
    g.line(G.pipePts, { w: G.pipeW, color: C.china });
  });
}

function drawTop(g, t) {
  const C = S.col;
  // Six labels, 1 to 3 words each, clear of each other and of the subtitle zone
  g.text("WATER TANK", 715, 505, { size: 52, color: C.text, plate: C.plate });
  g.text("FLOAT", 780, 430, { size: 52, color: C.text, plate: C.plate });
  g.text("TAP", 970, 505, { size: 52, color: C.text, plate: C.plate });
  g.text("FLAP", 360, 800, { size: 52, color: C.text, plate: C.plate });
  g.text("BOWL", 420, 1180, { size: 52, color: C.text, plate: C.plate });
  g.text("PIPE", 820, 1220, { size: 52, color: C.text, plate: C.plate });
}
