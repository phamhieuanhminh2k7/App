// ===== role "water": all water, only water =====

// Local clamp, so this file does not depend on the state file's helper.
const wc01 = v => Math.max(0, Math.min(1, v));

// Returns the first part of a polyline, as far as the fraction frac of its total length.
function waterPartial(pts, frac) {
  const segs = [];
  let L = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const a = pts[i], b = pts[i + 1];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]);
    segs.push(d);
    L += d;
  }
  let want = wc01(frac) * L;
  const out = [pts[0]];
  for (let i = 0; i < segs.length; i++) {
    const a = pts[i], b = pts[i + 1], d = segs[i];
    if (want >= d) {
      out.push(b);
      want -= d;
    } else {
      const f = d > 0 ? want / d : 0;
      out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
      break;
    }
  }
  return out;
}

function draw(g, t) {
  // Tank water: drains 6.0-8.4, refills 16.8-19.4
  g.at({ id: "tankwater" }, g => {
    const k = S.tankK(t);
    if (k > 0.001) {
      level(g, S.geo.tankPts, { k: k, color: S.col.water });
    }
  });

  // Bowl water: pour column down the duct (6.0-8.4), rises, is sucked out, refills to rest.
  // The group is always entered so the part is present in every second.
  g.at({ id: "bowlwater" }, g => {
    const pourK = wc01(ease(t, 6.0, 6.4) - ease(t, 8.0, 8.4));
    if (pourK > 0.001) {
      const h = 100 * pourK;
      g.rect(430, 900 + h / 2, 60, h, { fill: S.col.water, line: 0 });
    }
    const k = S.bowlK(t);
    if (k > 0.001) {
      level(g, S.geo.bowl, { k: k, color: S.col.water });
    }
  });

  // Pipe water: fills from the bowl end, over the bend, and drains back to rest.
  // The group is always entered so the part is present in every second.
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    if (k > 0.001) {
      const pts = waterPartial(S.geo.pipe, k);
      if (pts.length >= 2) {
        g.line(pts, { w: 48, color: S.col.water });
      }
    }
  });

  // Tap stream: exists from 14.0 to 19.9, pours only while the tap is open,
  // from the spout down to the tank water surface.
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t < 19.9) {
      const open = S.tapOpen(t);
      if (open > 0.01) {
        const y = S.floatY(t);
        g.line([[S.geo.tap.x, S.geo.tap.y], [S.geo.tapflowX, y]], { w: 14, color: S.col.water });
      }
    }
  });
}
