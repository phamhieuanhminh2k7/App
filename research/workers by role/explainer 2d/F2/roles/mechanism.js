// Mechanism: handle, chain, flap, float, tap.
// Guard: use the shared K() if present, otherwise provide the same function.
if (typeof K === "undefined") {
  globalThis.K = function (t, keys) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 0; i < keys.length - 1; i++) {
      const [a, va] = keys[i], [b, vb] = keys[i + 1];
      if (t <= b) {
        const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
        return va + (vb - va) * (u * u * (3 - 2 * u));
      }
    }
    return keys[keys.length - 1][1];
  };
}

function draw(g, t) {
  const flapK = S.flapUp(t);
  const hk = S.handleTurn(t);
  const tapK = S.tapOpen(t);
  const fy = S.floatY(t);
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;

  // Handle: pivot at the tank's top right; the arm end lifts when pushed.
  const hp = S.geo.handle.pivot;
  const he = S.geo.handle.end;
  const th = -hk * 0.5;
  const dx = he.x - hp.x, dy = he.y - hp.y;
  const hx = hp.x + dx * Math.cos(th) - dy * Math.sin(th);
  const hy = hp.y + dx * Math.sin(th) + dy * Math.cos(th);

  g.at({ id: "handle" }, g => {
    g.line([[hp.x, hp.y], [hx, hy]], { w: 18, color: S.col.handle, line: 0 });
    g.circle(hp.x, hp.y, 14, { fill: S.col.handle, line: 0 });
    g.circle(hx, hy, 10, { fill: S.col.handle, line: 0 });
  });

  // Flap: hinged at its left edge, rotates up when lifted.
  const fl = S.geo.flap;
  const a2 = flapK * -65 * Math.PI / 180;
  const ca = Math.cos(a2), sa = Math.sin(a2);
  const hX = fl.hinge.x, hY = fl.hinge.y;
  const L = fl.w, hh = fl.h / 2;
  const nx = -sa * hh, ny = ca * hh;
  const fX = hX + L * ca, fY = hY + L * sa;

  g.at({ id: "flap" }, g => {
    g.shape([
      [hX + nx, hY + ny],
      [fX + nx, fY + ny],
      [fX - nx, fY - ny],
      [hX - nx, hY - ny]
    ], { fill: S.col.flap, line: 0 });
  });

  // Chain: from the handle arm end down to the top middle of the flap.
  const mX = hX + (L / 2) * ca, mY = hY + (L / 2) * sa;
  const ex = mX - nx, ey = mY - ny;

  g.at({ id: "chain" }, g => {
    g.line([[hx, hy], [ex, ey]], { w: 8, color: S.col.chain, line: 0, soft: true });
  });

  // Float: rides on the tank water surface, with its arm.
  g.at({ id: "float" }, g => {
    g.line([[fx, fy - fr], [fx + 60, fy - fr - 40]], { w: 8, color: S.col.float, line: 0 });
    g.circle(fx, fy, fr, { fill: S.col.float, line: 0 });
  });

  // Tap: mounted on the tank's right wall (x 600), spout pointing inward.
  const tp = S.geo.tap;
  g.at({ id: "tap" }, g => {
    g.rect(tp.x + 25, tp.y - tapK * 6, 50, 26, { fill: S.col.tap, round: 8, line: 0 });
    g.rect(tp.x - 14, tp.y, 28, 16, { fill: S.col.tap, round: 6, line: 0 });
  });
}
