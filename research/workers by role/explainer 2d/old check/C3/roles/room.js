// ROOM: ground, empty tank, bowl and pipe (no water), and all labels.
function draw(g, t) {
  g.fill([S.col.bgTop, S.col.bgBottom]);
  g.ground(S.geo.groundY, S.col.floor, { hill: 0 });

  // Tank: open box with a floor. Walls and floor are china, outside the interior.
  g.at({ id: "tank" }, g => {
    g.shape([[84, 560], [100, 560], [100, 880], [520, 880], [520, 560], [536, 560], [536, 896], [84, 896]], {
      fill: S.col.china
    });
    g.shape(S.geo.tankPts, { fill: S.col.inside, line: 0 });
  });

  // Bowl: empty, open top, outlined so water can stand in it.
  g.at({ id: "bowl" }, g => {
    g.shape([[240, 880], [290, 880], [290, 990], [240, 990]], { fill: S.col.china, line: 0 });
    g.line([[265, 880], [265, 980]], { w: S.geo.chute.w + 16, color: S.col.china });
    g.line([[265, 880], [265, 980]], { w: S.geo.chute.w, color: S.col.inside });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line([...S.geo.bowl, S.geo.bowl[0]], { w: 10, color: S.col.line });
  });

  // Pipe (trap): empty bent tube starting at the bowl, outlined.
  // The drain end is kept above the subtitle band (y 1385): the last point is moved up to y 1300,
  // so the tube's outer edge (half width 33) stays at or above y 1333.
  const pipePts = S.geo.pipe.points.slice(0, -1).concat([[125, 1300]]);
  g.at({ id: "pipe" }, g => {
    g.line(pipePts, { w: S.geo.pipe.w + 16, color: S.col.china });
    g.line(pipePts, { w: S.geo.pipe.w, color: S.col.inside });
  });
}

// Labels lie over everything; each is one word, placed clear of the subtitles.
function drawTop(g, t) {
  g.label("handle", [500, 620], [140, -240], { at: at("handle") });
  g.label("tank", [400, 560], [0, -70], { at: at("tank") });
  g.label("bowl", [440, 1200], [0, 60], { at: at("bowl") });
  g.label("pipe", [180, 1045], [-40, -90], { at: at("pipe") });
  g.label("float", t => [178, S.floatY(t)], [90, -120], { at: at("float") });
}
