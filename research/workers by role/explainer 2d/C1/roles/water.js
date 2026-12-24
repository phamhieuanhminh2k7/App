// Helper: the first `frac` (0..1) of a polyline's length, as a new polyline.
function pipeSub(pts, frac) {
  const segs = [];
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const L = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
    segs.push(L);
    total += L;
  }
  let want = clamp(frac, 0, 1) * total;
  const out = [pts[0]];
  for (let i = 0; i < segs.length; i++) {
    const a = pts[i], b = pts[i + 1], L = segs[i];
    if (want >= L) {
      out.push(b);
      want -= L;
    } else {
      const f = L > 0 ? want / L : 0;
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  const W = S.col.water;

  // Tank water: stays inside the tank, rises and falls with the state.
  g.at({ id: "tankwater" }, g => {
    level(g, S.geo.tankPts, { k: S.tankK(t), color: W });
  });

  // Bowl water, plus the stream entering the bowl while the flap is up.
  // The stream starts at the bowl's top edge (y 950), so no water stands above the bowl.
  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: W });
    const pour = ease(t, 6.0, 8.4) * (1 - ease(t, 11.8, 13.9)) * S.flapUp(t);
    if (pour > 0.01) {
      const h = 100 * pour;
      g.rect(425, 950 + h / 2, 70, h, { fill: W, line: 0 });
    }
  });

  // Pipe water: starts at the bowl end, climbs over the bend between 8.8 and 11.4,
  // spills down the far leg, drains by 13.9, and returns to still water.
  g.at({ id: "pipewater" }, g => {
    const frac = S.pipeK(t);
    if (frac > 0.005) {
      const pts = pipeSub(S.geo.pipe, frac);
      g.line(pts, { w: S.geo.pipeW, color: W, line: 0 });
    }
  });

  // Stream from the tap's outlet into the tank, only while the tap is open (14.1 to before 19.9).
  if (t >= 14.1 && t < 19.85 && S.tapOpen(t) > 0.01) {
    g.at({ id: "tapflow", a: S.tapOpen(t) }, g => {
      const surf = 864 - S.tankK(t) * 358;
      stream(g, [[117, 550], [150, 562], [180, 566], [180, surf]], { n: 9, moved: t * 300, color: W });
    });
  }
}
