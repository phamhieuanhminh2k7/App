// ===== the water role: tank, bowl, pipe and the tap stream =====

// The tank refills during 17.2-19.4 s so the water visibly rises in line 7.
// S.floatY reads S.tankK at call time, so the float rides on this same surface.
S.tankK = t => 0.5 - 0.325 * ease(t, 6.0, 8.4) + 0.325 * ease(t, 17.2, 19.4);

// Clip a polygon to the half-plane y >= c (Sutherland-Hodgman, one edge).
function clipBelowY(poly, c) {
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % n];
    const aIn = a[1] >= c;
    const bIn = b[1] >= c;
    if (aIn) out.push(a);
    if (aIn !== bIn) {
      const k = (c - a[1]) / (b[1] - a[1]);
      out.push([a[0] + (b[0] - a[0]) * k, c]);
    }
  }
  return out;
}

// Clip a polygon to one axis-aligned edge. axis 0 = x, 1 = y.
// keepGE true keeps coordinate >= c, false keeps coordinate <= c.
function clipAxis(poly, axis, c, keepGE) {
  const ins = p => (keepGE ? p[axis] >= c : p[axis] <= c);
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % n];
    const aIn = ins(a);
    const bIn = ins(b);
    if (aIn) out.push(a);
    if (aIn !== bIn) {
      const k = (c - a[axis]) / (b[axis] - a[axis]);
      const o = 1 - axis;
      const p = [0, 0];
      p[axis] = c;
      p[o] = a[o] + (b[o] - a[o]) * k;
      out.push(p);
    }
  }
  return out;
}

// Part of a polyline between fractions f0 and f1 of its total length.
function partOfPath(pts, f0, f1) {
  const segs = [];
  let L = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i];
    const b = pts[i + 1];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push({ a, b, len, s: L });
    L += len;
  }
  const A = f0 * L;
  const B = f1 * L;
  if (B <= A) return [];
  const pointAt = d => {
    for (const sg of segs) {
      if (d <= sg.s + sg.len) {
        const k = sg.len ? (d - sg.s) / sg.len : 0;
        return [sg.a[0] + (sg.b[0] - sg.a[0]) * k, sg.a[1] + (sg.b[1] - sg.a[1]) * k];
      }
    }
    return pts[pts.length - 1];
  };
  const out = [pointAt(A)];
  for (const sg of segs) {
    if (sg.s > A && sg.s < B) out.push(sg.b);
  }
  out.push(pointAt(B));
  return out;
}

// Unit normal of the segment a->b.
function segNormal(a, b) {
  const dx = b[0] - a[0];
  const dy = b[1] - a[1];
  const len = Math.hypot(dx, dy);
  if (!len) return [0, 1];
  return [-dy / len, dx / len];
}

// Turn a polyline into a filled tube of half-width hw (mitred corners),
// so the water is a solid shape exactly like the tank and bowl water.
function tubePoly(pts, hw) {
  const L = [];
  const R = [];
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    let nrm;
    if (i === 0) {
      nrm = segNormal(pts[0], pts[1]);
    } else if (i === n - 1) {
      nrm = segNormal(pts[n - 2], pts[n - 1]);
    } else {
      const a = segNormal(pts[i - 1], pts[i]);
      const b = segNormal(pts[i], pts[i + 1]);
      let m = [a[0] + b[0], a[1] + b[1]];
      const ml = Math.hypot(m[0], m[1]);
      if (ml < 1e-6) {
        nrm = a;
      } else {
        m = [m[0] / ml, m[1] / ml];
        const d = Math.max(0.3, m[0] * a[0] + m[1] * a[1]);
        nrm = [m[0] / d, m[1] / d];
      }
    }
    L.push([pts[i][0] + nrm[0] * hw, pts[i][1] + nrm[1] * hw]);
    R.push([pts[i][0] - nrm[0] * hw, pts[i][1] - nrm[1] * hw]);
  }
  return L.concat(R.reverse());
}

function draw(g, t) {
  const C = S.col.water;
  const G = S.geo;

  // TANK WATER: same surface formula as the shared sheet, drawn as a plain fill
  const T = G.tank;
  const tankSurf = T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28);
  const tankPoly = clipBelowY(G.tankPts, tankSurf);
  g.at({ id: "tankwater" }, g => {
    if (tankPoly.length > 2) {
      g.shape(tankPoly, { fill: C, line: 0, shade: false });
    }
  });

  // BOWL WATER: same surface formula, clipped to the bowl outline
  const bTop = Math.min(...G.bowl.map(p => p[1]));
  const bBot = Math.max(...G.bowl.map(p => p[1]));
  const bowlSurf = bBot + 14 - S.bowlK(t) * (bBot - bTop + 28);
  const bowlPoly = clipBelowY(G.bowl, bowlSurf);
  g.at({ id: "bowlwater" }, g => {
    if (bowlPoly.length > 2) {
      g.shape(bowlPoly, { fill: C, line: 0, shade: false });
    }
  });

  // PIPE WATER: fills the trap from the bowl end, climbs the rising leg,
  // spills over the top of the bend, then drains out of the far end.
  // The water is clipped to a box that grows upward from y 1250 to y 963
  // between 8.8s and 11.4s, so the water visibly climbs over the pipe top.
  const fill = ease(t, 8.8, 11.4);
  const drain = ease(t, 12.2, 13.9);
  const pipeSeg = partOfPath(G.pipe.pts, drain, fill);
  const hw = G.pipe.w / 2;
  const boxTop = 1250 + (963 - 1250) * fill;
  g.at({ id: "pipewater" }, g => {
    if (pipeSeg.length > 1) {
      let poly = tubePoly(pipeSeg, hw);
      poly = clipAxis(poly, 0, 378, true);
      poly = clipAxis(poly, 0, 755, false);
      poly = clipAxis(poly, 1, boxTop, true);
      poly = clipAxis(poly, 1, 1250, false);
      if (poly.length > 2) {
        g.shape(poly, { fill: C, line: 0, shade: false });
      }
    }
  });

  // TAP STREAM: same blue, drawn only while the tap is open
  if (t >= 14.0 && t < 19.9) {
    const surf = T.y1 + 14 - S.tankK(t) * (T.y1 - T.y0 + 28);
    const pts = [[G.tap.x, G.tap.y + 16], [G.tap.x, surf]];
    g.at({ id: "tapflow" }, g => {
      stream(g, pts, {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 9, { fill: C, line: 0, shade: false })
      });
    });
  }
}
