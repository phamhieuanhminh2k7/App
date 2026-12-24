function draw(g, t) {
  const G = S.geo;
  const tank = G.tank;
  const bowl = G.bowl;
  const P = G.pipe;
  const flush = G.flush;

  // ---- TANK WATER ----
  g.at({ id: "tankwater" }, g => {
    level(g, [[tank.x0 + tank.wall, tank.y0 + tank.wall], [tank.x1 - tank.wall, tank.y0 + tank.wall], [tank.x1 - tank.wall, tank.y1 - tank.wall], [tank.x0 + tank.wall, tank.y1 - tank.wall]], { k: S.tankK(t), color: S.col.water });
  });

  // ---- BOWL WATER ----
  g.at({ id: "bowlwater" }, g => {
    level(g, bowl.pts, { k: S.bowlK(t), color: S.col.water });
    // rushing water in the flush channel while flap is up and tank is draining
    const draining = S.flapUp(t) > 0.5 && t > 5.0 && t < 13.9 && S.tankK(t) > tank.lowK + 0.01;
    if (draining) {
      const k = S.flapUp(t);
      g.line(flush.pts, { w: flush.w, color: S.col.water, soft: true, draw: k });
    }
  });

  // ---- PIPE WATER ----
  g.at({ id: "pipewater" }, g => {
    const k = S.pipeK(t);
    pipe(g, P.pts, { w: P.w, full: k, moved: 0, color: S.col.water });
  });

  // ---- TAP STREAM ----
  g.at({ id: "tapflow" }, g => {
    if (t >= 14.0 && t < 19.9) {
      const sx = G.tap.spout[0];
      const topY = G.tap.spout[1];
      const botY = S.floatY(t);
      const k = S.tapOpen(t);
      if (k > 0.01) {
        g.line([[sx, topY], [sx, botY]], { w: 14, color: S.col.water, soft: true, draw: k });
      }
    }
  });
}

function drawTop(g, t) {}
