function draw(g, t) {
  const H = S.geo.handle;
  const turn = S.handleTurn(t);
  const a = H.deg * turn * Math.PI / 180;
  const top = [H.pivot[0] - H.inLen * Math.cos(a), H.pivot[1] - H.inLen * Math.sin(a)];
  const knob = [H.pivot[0] + H.outLen * Math.cos(a), H.pivot[1] + H.outLen * Math.sin(a)];
  const end = S.chainEnd(t);

  g.at({ id: "chain" }, g => {
    g.line([top, end], { w: 9, color: S.col.chain, soft: true });
    g.circle(end[0], end[1], 8, { fill: S.col.chain });
  });

  g.at({ id: "handle" }, g => {
    g.line([top, H.pivot, knob], { w: 18, color: S.col.handle, soft: true });
    g.circle(H.pivot[0], H.pivot[1], 14, { fill: S.col.edge });
    g.circle(knob[0], knob[1], 16, { fill: S.col.handle });
  });
}
