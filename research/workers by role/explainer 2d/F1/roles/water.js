function draw(g, t) {
  const G = S.geo;

  // Water in the pipe: it climbs from the outlet end up through the bend
  // and over the top near y 998 at full. Points run from the floor to the bowl.
  const PIPE_RISE = [[420, 1340], [420, 1180], [500, 1180], [600, 1140], [600, 1040], [600, 998]];

  const partialPath = (P, f) => {
    const k = Math.max(0, Math.min(1, f));
    if (k <= 0) return null;
    const segs = [];
    let total = 0;
    for (let i = 0; i < P.length - 1; i++) {
      const len = Math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]);
      segs.push(len);
      total += len;
    }
    const want = total * k;
    const out = [P[0]];
    let acc = 0;
    for (let i = 0; i < segs.length; i++) {
      if (acc + segs[i] <= want) {
        out.push(P[i + 1]);
        acc += segs[i];
      } else {
        const r = segs[i] > 0 ? (want - acc) / segs[i] : 0;
        const a = P[i], b = P[i + 1];
        out.push([a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r]);
        break;
      }
    }
    return out.length >= 2 ? out : null;
  };

  g.at({ id: "tankwater" }, g => {
    level(g, [[G.tank.x0, G.tank.y0], [G.tank.x1, G.tank.y0], [G.tank.x1, G.tank.y1], [G.tank.x0, G.tank.y1]], {
      k: S.tankK(t),
      color: S.col.water
    });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, G.bowl, {
      k: S.bowlK(t),
      color: S.col.water
    });
  });

  g.at({ id: "pipewater" }, g => {
    const pts = partialPath(PIPE_RISE, S.pipeK(t));
    if (pts) {
      g.line(pts, {
        w: G.pipe.w,
        color: S.col.water,
        soft: true
      });
    }
  });

  if (t >= 14.0 && t < 19.9) {
    g.at({ id: "tapflow" }, g => {
      const k = S.tapOpen(t);
      const yEnd = S.floatY(t);
      g.line([[G.tap.x, G.tap.y + 12], [G.tap.x, yEnd]], {
        w: 14 * Math.max(k, 0.05),
        color: S.col.water,
        soft: true
      });
    });
  }
}
