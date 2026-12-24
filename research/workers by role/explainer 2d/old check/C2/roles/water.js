// Owner's fix: the refill must rise at least 60 px inside 17.2-19.6.
// It starts slowly (quadratic) so most of the 111 px rise lands after 17.2.
// Same start (14.0), same end (19.6), same full level (tankFull) as before.
S.tankK = t => {
  const range = S.geo.tankFull - S.geo.tankLow;
  let u = (t - 14.0) / 5.6;
  if (u < 0) u = 0;
  if (u > 1) u = 1;
  return S.geo.tankFull
    - range * ease(t, 6.0, 8.4)
    + range * u * u;
};

function draw(g, t) {
  const G = S.geo;
  const W = S.col.water;

  // Points of the tank's inside (the water stays inside these).
  const tankPts = [
    [G.tank.x0 + G.tank.wall, G.tank.y0],
    [G.tank.x1 - G.tank.wall, G.tank.y0],
    [G.tank.x1 - G.tank.wall, G.tank.y1],
    [G.tank.x0 + G.tank.wall, G.tank.y1]
  ];

  // Surface height from a level k, same rule as level() and S.floatY.
  function surfaceY(pts, k) {
    let top = Infinity, bottom = -Infinity;
    for (const p of pts) {
      if (p[1] < top) top = p[1];
      if (p[1] > bottom) bottom = p[1];
    }
    return bottom + 14 - k * (bottom - top + 28);
  }

  // Keeps only the part of a closed polygon at or below the line y = ys.
  function clipBelow(poly, ys) {
    const out = [];
    for (let i = 0; i < poly.length; i++) {
      const a = poly[i], b = poly[(i + 1) % poly.length];
      const ain = a[1] >= ys, bin = b[1] >= ys;
      if (ain) out.push(a);
      if (ain !== bin) {
        const f = (ys - a[1]) / (b[1] - a[1]);
        out.push([a[0] + (b[0] - a[0]) * f, ys]);
      }
    }
    return out;
  }

  // Returns the first part of a polyline up to fraction k of its total length.
  function partial(pts, k) {
    const segs = [];
    let L = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const len = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
      segs.push(len);
      L += len;
    }
    const want = Math.max(0, Math.min(1, k)) * L;
    const out = [pts[0]];
    let acc = 0;
    for (let i = 0; i < segs.length; i++) {
      if (acc + segs[i] >= want) {
        const f = segs[i] === 0 ? 0 : (want - acc) / segs[i];
        const a = pts[i], b = pts[i + 1];
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        return out;
      }
      acc += segs[i];
      out.push(pts[i + 1]);
    }
    return out;
  }

  // Tank water: full, drains to low by 8.4, refills 14.0 to 19.6.
  g.at({ id: "tankwater" }, g => {
    const ys = surfaceY(tankPts, S.tankK(t));
    const poly = clipBelow(tankPts, ys);
    if (poly.length >= 3) {
      g.shape(poly, { fill: W, line: 0 });
    }
  });

  // Bowl water, plus the falling water in the flush channel while the tank drains.
  g.at({ id: "bowlwater" }, g => {
    const ys = surfaceY(G.bowl, S.bowlK(t));
    const poly = clipBelow(G.bowl, ys);
    if (poly.length >= 3) {
      g.shape(poly, { fill: W, line: 0 });
    }
    if (t >= 6.0 && t <= 8.4) {
      const amp = bump(t, 6.0, 2.4);
      const h = (G.channel.y1 - G.channel.y0) * amp;
      if (h > 0.5) {
        g.rect(G.channel.x, G.channel.y0 + h / 2, G.channel.w, h, { fill: W, line: 0 });
      }
    }
  });

  // Pipe water: fills from the bowl's start up to pipeK(t) of the trap's length.
  g.at({ id: "pipewater" }, g => {
    const P = partial(G.pipe.pts, S.pipeK(t));
    g.line(P, { w: G.pipe.w - 14, color: W, line: 0, soft: true });
  });

  // Tap stream: only while the tap is open, falling from the mouth to the tank water surface.
  const open = S.tapOpen(t);
  if (t >= 14.0 && t < 19.9 && open > 0.01) {
    const yEnd = S.floatY(t);
    g.at({ id: "tapflow" }, g => {
      g.line([[G.flowX, G.tap.mouth[1]], [G.flowX, yEnd]], {
        w: 16 * open, color: W, line: 0, soft: true
      });
    });
  }
}
