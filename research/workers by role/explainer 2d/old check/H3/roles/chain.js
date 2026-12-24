function draw(g, t) {
  const H = S.geo.handle;
  const C = S.geo.chain;
  const F = S.geo.flap;

  // The handle turns about its pivot: pushed down 3.0-4.0, springs back 5.6-6.4.
  const turn = S.handleTurn(t);
  const ang = -25 * Math.PI / 180 * turn;

  const rot = (p) => {
    const dx = p.x - H.pivot.x;
    const dy = p.y - H.pivot.y;
    return [
      H.pivot.x + dx * Math.cos(ang) - dy * Math.sin(ang),
      H.pivot.y + dx * Math.sin(ang) + dy * Math.cos(ang)
    ];
  };

  // The flap lifts (flapUp), so the chain's far end rises with it.
  const k = S.flapUp(t);
  const start = rot(C.from);
  const end = [C.to.x, C.to.y - 70 * k];

  g.at({ id: "handle" }, g => {
    g.line([[H.pivot.x, H.pivot.y], rot(H.end)], { w: 22, color: S.col.handle });
    g.circle(H.pivot.x, H.pivot.y, 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    chain(g, [start, end], {
      n: 9,
      moved: 0,
      draw: g => g.oval(0, 0, 16, 26, { fill: S.col.chain, line: 0 })
    });
  });
}
