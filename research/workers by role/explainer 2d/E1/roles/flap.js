function draw(g, t) {
  const f = S.geo.flap;
  const u = S.flapUp(t);
  const a = f.maxDeg * u * Math.PI / 180;
  const hx = f.hinge[0], hy = f.hinge[1];
  const h2 = f.h / 2;
  // tip of the flap: lies flat when closed (a = 0), rises when opened
  const tx = hx + f.len * Math.cos(a), ty = hy - f.len * Math.sin(a);
  // half-thickness offset, perpendicular to the flap direction
  const nx = Math.sin(a) * h2, ny = Math.cos(a) * h2;
  g.at({ id: "flap" }, g => {
    g.shape([
      [hx + nx, hy + ny],
      [tx + nx, ty + ny],
      [tx - nx, ty - ny],
      [hx - nx, hy - ny]
    ], { fill: S.col.flap, line: 0 });
    g.circle(hx, hy, h2, { fill: S.col.flap, line: 0 });
    g.circle(tx, ty, h2, { fill: S.col.flap, line: 0 });
  });
}
