function draw(g, t) {
  g.at({ id: "pipewater" }, g => {
    // Water only inside the pipe, never below y 1240 (subtitles start at y 1385).
    const P = S.geo.pipe.pts.slice(0, 7); // bowl end up to [905,1200]
    const segs = [];
    let L = 0;
    for (let i = 1; i < P.length; i++) {
      const d = Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      segs.push(d);
      L += d;
    }
    const k = Math.max(0, Math.min(1, S.pipeK(t)));
    const target = k * L;
    const sub = [P[0]];
    let acc = 0;
    for (let i = 1; i < P.length; i++) {
      const d = segs[i - 1];
      if (acc + d <= target) {
        sub.push(P[i]);
        acc += d;
      } else {
        const u = d > 0 ? (target - acc) / d : 0;
        sub.push([
          P[i - 1][0] + (P[i][0] - P[i - 1][0]) * u,
          P[i - 1][1] + (P[i][1] - P[i - 1][1]) * u
        ]);
        break;
      }
    }
    if (sub.length < 2) sub.push([P[1][0], P[1][1]]);
    pipe(g, sub, {
      w: S.geo.pipe.w,
      full: 1,
      moved: t * 200 * S.flowing(t),
      color: S.col.water
    });
  });
}
