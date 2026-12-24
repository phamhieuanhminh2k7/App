function draw(g, t) {
  const H = S.geo.handle;
  const grip = S.gripPos(t);
  const pivot = H.pivot;
  const inner = S.chainTop(t);

  g.at({ id: "handle" }, g => {
    g.line([grip, pivot, inner], { w: 18, color: S.col.handle, soft: true });
    g.circle(pivot[0], pivot[1], 12, { fill: S.col.handle });
  });

  const top = S.chainTop(t);
  const bot = S.chainBottom(t);
  const dx = bot[0] - top[0];
  const dy = bot[1] - top[1];
  const d = Math.sqrt(dx * dx + dy * dy);
  const s = d < 236 ? (236 - d) * 0.5 : 0;
  const pts = [];
  for (let i = 0; i <= 12; i++) {
    const u = i / 12;
    pts.push([
      top[0] + dx * u,
      top[1] + dy * u + 4 * s * u * (1 - u)
    ]);
  }

  g.at({ id: "chain" }, g => {
    g.line(pts, { w: 10, color: S.col.chain, soft: true });
    for (let i = 0; i < pts.length; i += 2) {
      g.circle(pts[i][0], pts[i][1], 7, { fill: S.col.chain });
    }
  });
}
