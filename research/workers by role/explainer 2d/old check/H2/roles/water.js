// WATER: the tank water, the bowl water, the pipe water and the stream from the tap.

// Points of the bowl's left and right walls, both ordered by increasing y.
const BOWL_LEFT = [[180, 880], [220, 1040], [300, 1150], [440, 1180]];
const BOWL_RIGHT = [[700, 880], [660, 1040], [580, 1150], [440, 1180]];

// x of a wall chain at height y (chain ordered by increasing y).
function wallX(chain, y) {
  for (let i = 0; i < chain.length - 1; i++) {
    const a = chain[i], b = chain[i + 1];
    if (y >= a[1] && y <= b[1]) {
      return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]);
    }
  }
  return chain[chain.length - 1][0];
}

// The bowl's water polygon up to surface height ys (inside the bowl outline only).
function bowlWaterPoly(ys) {
  const poly = [[wallX(BOWL_LEFT, ys), ys]];
  for (const p of BOWL_LEFT) {
    if (p[1] > ys) poly.push(p);
  }
  const rightFromBottom = BOWL_RIGHT.slice().reverse().slice(1);
  for (const p of rightFromBottom) {
    if (p[1] > ys) poly.push(p);
  }
  poly.push([wallX(BOWL_RIGHT, ys), ys]);
  return poly;
}

function draw(g, t) {
  const tankK = S.tankK(t);
  const bowlK = S.bowlK(t);
  const pipeK = S.pipeK(t);
  const { x0, y0, x1, y1 } = S.geo.tank;
  const botY = y1;
  const surf = S.geo.surfaceY(tankK);

  // Tank water: fills the tank box up to the surface, stays inside the tank.
  g.at({ id: "tankwater" }, g => {
    if (tankK > 0.001) {
      g.shape([
        [x0 + 6, surf],
        [x1 - 6, surf],
        [x1 - 6, botY - 6],
        [x0 + 6, botY - 6]
      ], { fill: S.col.water, line: 0 });
    }
  });

  // Bowl water: same blue as the tank, surface rises and falls with bowlK.
  g.at({ id: "bowlwater" }, g => {
    const k = Math.max(bowlK, 0.01);
    const top = 880, bottom = 1180;
    let ys = bottom + 14 - k * (bottom - top + 28);
    ys = Math.max(top, Math.min(1170, ys));
    g.shape(bowlWaterPoly(ys), { fill: S.col.water, line: 0 });
  });

  // Pipe water: fills from the drain end, so the water front climbs the first leg
  // and goes over the top into the bowl as pipeK rises.
  g.at({ id: "pipewater" }, g => {
    const rev = [[760, 1340], [760, 1250], [520, 1250], [520, 1130]];
    const T = track(rev);
    const f = Math.max(pipeK, 0.01);
    const steps = 40;
    const pts = [];
    for (let i = 0; i <= steps; i++) {
      const p = T.place(i / steps * f);
      pts.push([p[0], p[1]]);
    }
    g.line(pts, { w: S.geo.pipe.w - 14, color: S.col.water, line: 0 });
  });

  // Tap stream: only while the tap is open (14.0 to 19.9).
  g.at({ id: "tapflow" }, g => {
    const k = S.tapOpen(t);
    if (k > 0.001 && t >= 14.0 && t < 19.9) {
      const tx = S.geo.tap.x;
      const ty = S.geo.tap.y + 14;
      const len = Math.max(surf - ty, 1);
      g.rect(tx, ty + len / 2, 14, len, { fill: S.col.water, line: 0 });
    }
  });
}
