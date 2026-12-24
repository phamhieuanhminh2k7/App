function draw(g, t) {
  const hp = S.geo.handle;
  const base = Math.atan2(hp.ey - hp.py, hp.ex - hp.px);
  const len = Math.hypot(hp.ex - hp.px, hp.ey - hp.py);
  const ang = base - S.handleTurn(t) * 0.7;
  const ax = hp.px + len * Math.cos(ang);
  const ay = hp.py + len * Math.sin(ang);

  const u = S.flapUp(t);
  const fy = 650 - 70 * u;
  const ftop = fy - 10;

  // float: sits on the tank water surface, drawn in absolute coordinates
  const fx = S.geo.float.x;
  const fr = S.geo.float.r;
  const surf = S.floatY(t);
  const hingeX = 430;
  const hingeY = 340;

  g.at({ id: "handle" }, g => {
    g.line([[hp.px, hp.py], [ax, ay]], { w: 16, color: S.col.handle });
    g.circle(hp.px, hp.py, 18, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const n = 12;
    const bx = 330, by = ftop;
    g.line([[ax, ay], [bx, by]], { w: 6, color: S.col.chain });
    for (let i = 0; i <= n; i++) {
      const x = ax + (bx - ax) * i / n;
      const y = ay + (by - ay) * i / n;
      g.circle(x, y, 7, { fill: S.col.chain });
    }
  });

  g.at({ id: "flap" }, g => {
    g.rect(320, fy, 130, 20, { fill: S.col.flap, round: 8 });
  });

  g.at({ id: "float" }, g => {
    g.line([[hingeX, hingeY], [fx, surf]], { w: 6, color: S.col.float });
    g.circle(fx, surf, fr, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(180, 372, 36, 56, { fill: S.col.tap, round: 6 });
    g.rect(205, 380, 20, 12, { fill: S.col.tap, round: 4 });
  });
}
