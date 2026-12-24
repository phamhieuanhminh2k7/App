function draw(g, t) {
  const pivot = [360, 420];
  const outer = S.handEnd(t);
  const top = S.chainTop(t);
  const tip = S.flapTip(t);

  g.at({ id: "handle" }, g => {
    g.line([outer, pivot, top], { w: 18, color: S.col.metal });
    g.circle(pivot[0], pivot[1], 16, { fill: S.col.metal });
  });

  g.at({ id: "chain" }, g => {
    const L = 330;
    const d = Math.hypot(tip[0] - top[0], tip[1] - top[1]);
    const h = Math.sqrt(Math.max(0, 3 * d * (L - d) / 8));
    const pts = [];
    for (let i = 0; i < 9; i++) {
      const u = i / 8;
      pts.push([
        top[0] + (tip[0] - top[0]) * u,
        top[1] + (tip[1] - top[1]) * u + 4 * h * u * (1 - u)
      ]);
    }
    g.line(pts, { w: 8, color: S.col.chain });
    pts.forEach(p => g.circle(p[0], p[1], 9, { fill: S.col.chain }));
  });
}
