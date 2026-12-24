function draw(g, t) {
  const W = S.col.water;
  const G = S.geo;

  // local smoothstep, so this file does not depend on the state file's names
  const wsm = (x, a, b) => {
    if (x <= a) return 0;
    if (x >= b) return 1;
    const u = (x - a) / (b - a);
    return u * u * (3 - 2 * u);
  };

  // tank water level: falls 6.0-8.4 s, rises 17.2-19.6 s
  const span = G.tankFull - G.tankLow;
  const tk = G.tankFull - span * wsm(t, 6.0, 8.4) + span * wsm(t, 17.2, 19.6);

  // bowl water level: rises 6.0-8.4 s, drains 11.8-13.9 s
  const bRest = G.bowlRest, bHigh = G.bowlHigh, bLow = G.bowlLow;
  const bk = bRest + (bHigh - bRest) * wsm(t, 6.0, 8.4) - (bHigh - bLow) * wsm(t, 11.8, 13.9);

  // pipe water: climbs over the bend 8.8-11.4 s, pulled away 11.8-13.9 s
  const pk = G.pipeRest + 0.45 * wsm(t, 8.8, 11.4) - 0.6 * wsm(t, 11.8, 13.9);

  g.at({ id: "tankwater" }, g => {
    level(g, G.tankPts, { k: tk, color: W });
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, G.bowl, { k: bk, color: W });
    // falling water from the tank outlet while the flush runs
    const falling = wsm(t, 5.9, 6.1) - wsm(t, 8.4, 8.6);
    if (falling > 0.001) {
      g.line(G.down.pts, { w: G.down.w - 10, color: W, line: 0, draw: falling });
    }
  });

  g.at({ id: "pipewater" }, g => {
    if (pk > 0.001) {
      g.line(G.pipe.pts, { w: G.pipe.w - 14, color: W, line: 0, draw: pk });
    }
  });

  // tap stream: visible only from 14.3 to 19.6 s
  if (t >= 14.3 && t < 19.6) {
    const open = wsm(t, 14.0, 14.3) - wsm(t, 19.2, 19.6);
    if (open > 0.001) {
      const yEnd = G.tank.y1 + 14 - tk * (G.tank.y1 - G.tank.y0 + 28);
      g.at({ id: "tapflow" }, g => {
        g.line([G.tap.outlet, [G.tap.outlet[0], yEnd]], { w: 14, color: W, line: 0, draw: open });
      });
    }
  }
}
