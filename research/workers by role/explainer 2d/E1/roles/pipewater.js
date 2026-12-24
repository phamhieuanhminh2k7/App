function draw(g, t) {
  // Water inside the bent pipe: from the tail fraction to the front fraction along pipe.pts.
  if (t < 8.8) return;
  const a = S.pipeTail(t);
  const b = S.pipeK(t);
  if (!(b > a)) return;

  const T = track(S.geo.pipe.pts);
  const N = 24;
  const pts = [];
  for (let i = 0; i <= N; i++) {
    const f = a + (b - a) * i / N;
    pts.push(T.place(f));
  }

  g.at({ id: "pipewater" }, g => {
    // Slightly narrower than the pipe (w 64) so the water stays inside its walls.
    g.line(pts, { w: 56, color: S.col.water, line: 0 });
  });
}
