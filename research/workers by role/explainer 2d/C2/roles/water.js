// Pipe water: a thick stroke along the trap's centre line, filled from the bowl end up to k.
// It stays low in the trap until 8.8 s, rises over the top bend by 11.4 s, flows while the bowl
// empties, and settles back to the low level by 14.3 s.
function pipeRun(pts, k) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push({ a, b, d, s: total });
    total += d;
  }
  const want = total * Math.max(0, Math.min(1, k));
  const out = [pts[0]];
  for (const s of segs) {
    if (want >= s.s + s.d) {
      out.push(s.b);
    } else if (want > s.s) {
      const f = (want - s.s) / s.d;
      out.push([s.a[0] + (s.b[0] - s.a[0]) * f, s.a[1] + (s.b[1] - s.a[1]) * f]);
      break;
    } else {
      break;
    }
  }
  return out;
}

function draw(g, t) {
  const W = S.col.water;
  const geo = S.geo;

  g.at({ id: "tankwater" }, g => {
    level(g, geo.tankPts, { k: S.tankK(t), color: W });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, geo.bowl, { k: S.bowlK(t), color: W });

    // Water falling down the neck from the tank into the bowl (flap up only).
    const flow = ease(t, 6.0, 6.3) * (1 - ease(t, 8.2, 8.6)) * S.flapUp(t);
    if (flow > 0.01) {
      for (let i = 0; i < 4; i++) {
        const y = 866 + ((t * 400 + i * 22) % 66);
        g.circle(520, y, 9, { fill: W, line: 0 });
      }
    }
  });

  // Pipe water: low in the trap at rest (top near y 1100), over the top bend by 11.4 s,
  // flowing through 13.9 s, back to low by 14.3 s.
  const lowK = 0.10, hiK = 0.46;
  const pk = lowK + (hiK - lowK) * (ease(t, 8.8, 11.4) - ease(t, 13.9, 14.3));
  const run = pipeRun(geo.pipe.pts, pk);
  g.at({ id: "pipewater" }, g => {
    if (run.length > 1) {
      g.line(run, { w: geo.pipe.w, color: W, soft: false });
    }
  });

  // Stream from the tap mouth down to the tank water surface (only while the tap is open).
  const open = S.tapOpen(t);
  if (open > 0.01) {
    g.at({ id: "tapflow" }, g => {
      const m = geo.tap.mouth;
      const surf = S.surfaceY(geo.tankPts, S.tankK(t));
      const len = surf - m[1];
      g.line([[m[0], m[1]], [m[0], surf]], { w: 14, color: W, soft: true, draw: open });
      for (let i = 0; i < 5; i++) {
        const y = m[1] + ((t * 300 + i * 50) % len);
        g.circle(m[0], y, 9, { fill: W, line: 0 });
      }
    });
  }
}
