function draw(g, t) {
  // Handle: pivot fixed on the tank's left wall, arm turns about it.
  const hp = S.geo.handle.pivot;
  const ang = S.handleTurn(t) * 35 * Math.PI / 180;
  const ex = hp[0] + (-80 * Math.cos(ang) - 70 * Math.sin(ang));
  const ey = hp[1] + (-80 * Math.sin(ang) + 70 * Math.cos(ang));

  // Flap: closed on the tank floor, lifts 70 px when pulled.
  const F = S.geo.flap;
  const lift = 70 * S.flapUp(t);
  const fy = F.y - lift;
  const ax = F.x - 30;      // chain attaches at the flap's left part
  const ay = fy - 9;        // rest position gives (610, 600), as in the sheet

  g.at({ id: "handle" }, g => {
    g.line([[hp[0], hp[1]], [ex, ey]], { w: 14, color: S.col.handle });
    g.circle(hp[0], hp[1], 12, { fill: S.col.handle });
    g.circle(ex, ey, 9, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    g.line([[ex, ey], [ax, ay]], { w: 6, color: S.col.chain, dash: [14, 10] });
  });

  g.at({ id: "flap" }, g => {
    g.rect(F.x, fy, F.w, F.h, { fill: S.col.flap, round: 6 });
  });

  // Float: rides on the tank water surface; its arm reaches the tap lever.
  const fx = S.geo.float.x;
  const fyF = S.floatY(t);
  const tap = S.geo.tap;
  g.at({ id: "float" }, g => {
    g.line([[fx, fyF], [tap.x - 18, tap.y - 12]], { w: 8, color: S.col.float });
    g.circle(fx, fyF, S.geo.float.r, { fill: S.col.float });
  });

  // Tap: metal fitting at the tank's top edge.
  g.at({ id: "tap" }, g => {
    g.rect(tap.x, tap.y - 12, 64, 24, { fill: S.col.tap, round: 8 });
    g.rect(tap.x + 36, tap.y - 4, 40, 12, { fill: S.col.tap, round: 6 });
  });
}
