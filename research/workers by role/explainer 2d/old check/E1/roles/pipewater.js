function draw(g, t) {
  const a = S.pipeTail(t), b = S.pipeK(t);
  if (b - a < .01) return;
  const T = track(S.geo.pipe.pts);
  const pts = [];
  const n = 40;
  for (let i = 0; i <= n; i++) pts.push(T.place(a + (b - a) * i / n));
  g.at({ id: "pipewater" }, g => {
    g.line(pts, { w: S.geo.pipe.w, color: S.col.water, soft: true });
  });
}
