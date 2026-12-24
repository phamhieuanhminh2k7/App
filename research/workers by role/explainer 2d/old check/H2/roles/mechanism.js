function draw(g, t) {
  const fk = S.flapUp(t);
  const hk = S.handleTurn(t);
  const tk = S.tapOpen(t);

  // Handle: pivot on the tank's outer right wall, arm end rises when pushed.
  const px = 700, py = 330;
  const ang = -25 * Math.PI / 180 * hk;
  const vx = 90, vy = -30;
  const ex = px + vx * Math.cos(ang) - vy * Math.sin(ang);
  const ey = py + vx * Math.sin(ang) + vy * Math.cos(ang);

  // Flap: closed on the tank floor (bottom edge 600), lifted by the chain.
  const flapY = 586 - 60 * fk;
  const ax = 460, ay = flapY - 14;

  // Float: middle rides on the tank water surface.
  const fy = S.floatY(t);
  const fx = 600;

  // Tap: at the tank's right wall.
  const tapX = 668, tapY = 290;

  g.at({ id: "handle" }, g => {
    g.line([[px, py], [ex, ey]], { w: 14, color: S.col.handle });
    g.circle(px, py, 14, { fill: S.col.handle });
  });

  g.at({ id: "chain" }, g => {
    const sag = 16 * (1 - fk);
    const mx = (ex + ax) / 2;
    const my = (ey + ay) / 2 + sag;
    g.line([[ex, ey], [mx, my], [ax, ay]], {
      w: 8, color: S.col.chain, dash: [16, 10], soft: true
    });
  });

  g.at({ id: "flap" }, g => {
    g.rect(440, flapY, 120, 28, { fill: S.col.flap, round: 10 });
  });

  g.at({ id: "float" }, g => {
    g.line([[fx, fy], [tapX, tapY]], { w: 10, color: S.col.tap });
    g.circle(fx, fy, 40, { fill: S.col.float });
  });

  g.at({ id: "tap" }, g => {
    g.rect(tapX, tapY, 50, 28, { fill: S.col.tap, round: 6 });
    g.line([[tapX, tapY - 14], [tapX, tapY - 14 - 24 * tk]], { w: 8, color: S.col.tap });
  });
}
