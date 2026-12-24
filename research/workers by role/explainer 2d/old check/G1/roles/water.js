// ===== corrected water file (role: water) =====

// Tank drain and refill, overridden so the tank level visibly moves in each line.
// floatY reads S.tankK at call time, so the float still rides on the same surface.
S.tankK = function (t) {
  // full 0.75 until 6.0; fast drain to 0.30 by 8.4; slower to 0.18 by 13.6;
  // refill to 0.38 by 16.8; rises to 0.75 by 18.4 (tap closes then)
  return 0.75
    - 0.45 * ease(t, 6.0, 8.4)
    - 0.12 * ease(t, 8.4, 13.6)
    + 0.20 * ease(t, 14.3, 16.8)
    + 0.37 * ease(t, 16.8, 18.4);
};

function draw(g, t) {
  const W = S.col.water;
  const G = S.geo;

  // pipe fill: rest 0.1, climbs from the bowl end over the bend by 11.0,
  // pulled down to 0.1 by 13.9
  function pipeK(t) {
    return 0.1 + 0.8 * ease(t, 8.8, 11.0) - 0.8 * ease(t, 11.8, 13.9);
  }

  // surface y of a level() shape, same formula as level() uses
  function surf(pts, k) {
    const ys = pts.map(p => p[1]);
    const top = Math.min(...ys);
    const bot = Math.max(...ys);
    return bot + 14 - k * (bot - top + 28);
  }

  // fill the first fraction k of a polyline, by its length
  function partLine(pts, k) {
    let total = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      total += Math.hypot(b[0] - a[0], b[1] - a[1]);
    }
    const L = k * total;
    const out = [pts[0]];
    let acc = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const l = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (acc + l <= L) {
        out.push(b);
        acc += l;
      } else {
        const f = l > 0 ? (L - acc) / l : 0;
        out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
        break;
      }
    }
    return out;
  }

  // tank water: a plain shape inside the glass walls, its top at the tank surface
  g.at({ id: "tankwater" }, g => {
    const ys = surf(G.tankPts, S.tankK(t));
    g.shape([[476, ys], [954, ys], [954, 852], [476, 852]], { fill: W, line: 0, soft: false });
  });

  // bowl water, plus the pour through the neck while the flap is up and the tank drains
  g.at({ id: "bowlwater" }, g => {
    const bk = S.bowlK(t);
    level(g, G.bowlPts, { k: bk, color: W });
    const pour = ease(t, 5.8, 6.2) * (1 - ease(t, 13.6, 14.0));
    if (pour > 0.02) {
      const sy = surf(G.bowlPts, bk);
      const top = G.outlet.y;
      const len = sy + 6 - top;
      if (len > 0) {
        g.rect(G.pourX, top + len / 2, G.pourW, len, { fill: W, line: 0, round: 0 });
      }
    }
  });

  // pipe (trap) water: climbs from the bowl end over the bend, pulled away 11.8-13.9
  g.at({ id: "pipewater" }, g => {
    const pts = partLine(G.pipePts, pipeK(t));
    if (pts.length >= 2) {
      g.line(pts, { w: G.pipeWaterW, color: W, soft: false, line: 0 });
    }
  });

  // stream from the tap into the tank: same blue, only while the tap is open
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t <= 19.9 && S.tapOpen(t) > 0.02) {
      const x0 = G.tap.spout[0] - G.flowW / 2;
      const x1 = G.tap.spout[0] + G.flowW / 2;
      const y0 = G.tap.spout[1];
      const y1 = S.floatY(t);
      if (y1 > y0) {
        g.shape([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], { fill: W, line: 0, soft: false });
      }
    }
  });
}
