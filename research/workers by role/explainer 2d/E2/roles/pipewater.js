function draw(g, t) {
  const pts = S.geo.pipe.pts;
  const k = Math.max(0, Math.min(1, S.pipeK(t)));

  // length of each pipe segment, from the bowl end
  const segs = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    segs.push(d);
    total += d;
  }

  // walk along the pipe centre line up to the share k of its length
  const target = k * total;
  const out = [pts[0]];
  let done = 0;
  for (let i = 1; i < pts.length; i++) {
    const d = segs[i - 1];
    if (done + d <= target) {
      out.push(pts[i]);
      done += d;
    } else {
      const f = d > 0 ? (target - done) / d : 0;
      out.push([
        pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f,
        pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f
      ]);
      break;
    }
  }

  if (out.length < 2) return;

  // water inside the pipe: the pipe's inner width, same blue all the time
  g.at({ id: "pipewater" }, g => {
    g.line(out, { w: S.geo.pipe.inner, color: S.col.water, line: 0 });
  });
}
