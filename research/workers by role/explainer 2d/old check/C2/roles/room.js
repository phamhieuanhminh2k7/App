function draw(g, t) {
  g.ground(S.geo.groundY, S.col.ground);

  // the bent pipe (behind the bowl): dark outline, then the empty inside
  g.at({ id: "pipe" }, g => {
    const P = S.geo.pipe;
    g.line(P.pts, { w: P.w + 14, color: S.col.line });
    g.line(P.pts, { w: P.w, color: S.col.inside });
  });

  // the tank: open box with a floor; the floor has a gap over the outlet
  g.at({ id: "tank" }, g => {
    g.rect(700, 660, 480, 320, { fill: S.col.inside, line: 0 });   // inside, x 460-940, y 500-820
    g.rect(502, 827, 84, 14, { fill: S.col.porcelain });            // floor left of outlet
    g.rect(783, 827, 315, 14, { fill: S.col.porcelain });           // floor right of outlet
    g.rect(467, 667, 14, 334, { fill: S.col.porcelain });           // left wall
    g.rect(933, 667, 14, 334, { fill: S.col.porcelain });           // right wall
  });

  // the bowl: stand, empty inside, open top (outline without the top edge), flush channel
  g.at({ id: "bowl" }, g => {
    g.shape(S.geo.bowlFoot, { fill: S.col.porcelain });
    g.shape(S.geo.bowl, { fill: S.col.inside, line: 0 });
    g.line(S.geo.bowl, { w: 14, color: S.col.line });
    g.line([[557, 828], [557, 900]], { w: 10, color: S.col.line });
    g.line([[613, 828], [613, 900]], { w: 10, color: S.col.line });
  });
}

function drawTop(g, t) {
  g.label("Tank", [700, 500], [0, -50], { at: line(2).s });
  g.label("Trap", [900, 920], [-50, -50], { at: line(4).s });
  g.label("Bowl", [600, 1160], [0, 80], { at: line(5).s });
}
