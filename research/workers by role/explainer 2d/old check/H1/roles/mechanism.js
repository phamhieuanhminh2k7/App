function draw(g, t) {
  const T = S.geo.tank;
  const H = S.geo.handle;
  const F = S.geo.flap;
  const fl = S.geo.float;
  const tp = S.geo.tap;

  const hk = S.handleTurn(t);
  const ang = hk * -28;
  const armEnd = [H.end[0] + 0, H.end[1] + 0];
  const rot = (p, deg) => {
    const r = deg * Math.PI / 180;
    const dx = p[0] - H.pivot[0], dy = p[1] - H.pivot[1];
    return [H.pivot[0] + dx * Math.cos(r) - dy * Math.sin(r),
            H.pivot[1] + dx * Math.sin(r) + dy * Math.cos(r)];
  };
  const hEnd = rot(H.end, ang);

  const fk = S.flapUp(t);
  const flapTop = [F.x, F.y - F.h / 2];
  const flapLift = fk * 70;
  const flapCY = F.y - flapLift;

  const floatY = S.floatY(t);
  const tapK = S.tapOpen(t);

  g.at({ id: "handle" }, g => {
    g.line([H.pivot, hEnd], { w: 22, color: S.col.handle, soft: true });
    g.circle(H.pivot[0], H.pivot[1], 16, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const from = hEnd;
    const to = [F.x, flapCY - F.h / 2];
    g.line([from, to], { w: 8, color: S.col.chain, soft: true });
  });

  g.at({ id: "flap" }, g => {
    g.rect(F.x, flapCY, F.w, F.h, { fill: S.col.flap, round: 6 });
  });

  g.at({ id: "float" }, g => {
    g.line([[fl.x, floatY - fl.r - 60], [fl.x, floatY - fl.r * 0.5]], { w: 6, color: S.col.float });
    g.circle(fl.x, floatY, fl.r, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tp.x - 12, tp.y - 10, 40, 20, { fill: S.col.tap, round: 6 });
    g.line([[tp.x - 12, tp.y], [tp.x - 40, tp.y]], { w: 14, color: S.col.tap, soft: true });
    g.circle(tp.x - 40, tp.y, 10, { fill: S.col.tap });
    if (tapK > 0) {
      g.line([[tp.x - 40, tp.y + 10], [tp.x - 40, tp.y + 10 + 6 * tapK]], { w: 0, color: S.col.water });
    }
  });
}
