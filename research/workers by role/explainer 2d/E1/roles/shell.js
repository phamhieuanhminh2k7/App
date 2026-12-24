function draw(g, t) {
  // ground and sky first
  g.fill(S.col.bg);
  g.ground(S.geo.groundY, S.col.ground);

  // bent pipe (trap), behind the bowl
  g.at({ id: "pipe" }, g => {
    const p = S.geo.pipe.pts;
    g.line(p, { w: 76, color: S.col.china, soft: true });
    g.line(p, { w: 52, color: S.col.inside, soft: true });
  });

  // tank shell: empty inner space, walls, floor with the hole; ends at its floor y 821
  g.at({ id: "tank" }, g => {
    // empty inner space of the tank
    g.rect(650, 660, 460, 320, { fill: S.col.inside, line: 0 });
    // side walls, 16 thick, from y 500 down to the floor at y 821
    g.rect(412, 660.5, 16, 321, { fill: S.col.china });
    g.rect(888, 660.5, 16, 321, { fill: S.col.china });
    // floor on each side of the hole (hole x 560 to 620), y 805 to 821
    g.rect(482, 813, 156, 16, { fill: S.col.china });
    g.rect(758, 813, 276, 16, { fill: S.col.china });
  });

  // bowl shell: connector from the tank floor down into the bowl, then the inner bowl with its china wall
  g.at({ id: "bowl" }, g => {
    // connector between the tank floor (y 821) and the bowl (y 899)
    g.line([[590, 821], [590, 899]], { w: 52, color: S.col.china, soft: true });
    const b = S.geo.bowl;
    g.shape(b, { fill: S.col.inside, line: 0 });
    g.line([...b, b[0]], { w: 26, color: S.col.china, soft: true });
  });
}
