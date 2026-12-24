// ===== the file of the role "water": tank, bowl, pipe and tap stream =====

// All water is one blue, S.col.water, with the same 40% white sheen everywhere.
const WATER_SHEEN = "rgba(255,255,255,.4)";

// The first `frac` (0..1) of a polyline's length, as a new polyline.
function pipeUpTo(pts, frac) {
  const f = Math.max(0, Math.min(1, frac));
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push(L);
    total += L;
  }
  const want = total * f;
  const out = [pts[0]];
  let acc = 0;
  for (let i = 0; i < segs.length; i++) {
    const L = segs[i];
    if (acc + L <= want) {
      out.push(pts[i + 1]);
      acc += L;
    } else {
      const k = L > 0 ? (want - acc) / L : 0;
      const a = pts[i], b = pts[i + 1];
      out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  // Tank water: full = 0.5, so the water top sits halfway between the rim (y 240)
  // and the floor (y 600), at y 420: 600 + 14 - 0.5 * (360 + 28) = 420.
  // Drains into the bowl 6.0-8.4, rises again from the tap and refill 14.3-19.6.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, {
      k: S.tankK(t),
      color: S.col.water,
      glass: WATER_SHEEN
    });
  });

  // Bowl water: rises 6.0-8.4, drained 11.8-13.9.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, {
      k: S.bowlK(t),
      color: S.col.water,
      glass: WATER_SHEEN
    });
  });

  // Pipe water: climbs from the bowl into the bent pipe 8.8-11.4, drained 12.0-13.9.
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    const pts = pipeUpTo(S.geo.pipe.pts, k);
    if (pts.length >= 2 && k > 0.001) {
      g.line(pts, { w: S.geo.pipe.w, color: S.col.water, line: 0 });
      g.line(pts, { w: S.geo.pipe.w, color: WATER_SHEEN, line: 0 });
    }
  });

  // Tap stream: only while the tap is open (not before 14.0, gone before 19.9).
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t <= 19.9) {
      const k = S.tapOpen(t);
      const surf = S.floatY(t);
      stream(g, [[230, 292], [230, surf]], {
        n: 9,
        moved: t * 200,
        k: k,
        draw: (g, i, kk) => {
          g.circle(0, 0, 12, { fill: S.col.water, line: 0 });
          g.circle(0, 0, 12, { fill: WATER_SHEEN, line: 0 });
        }
      });
    }
  });
}
