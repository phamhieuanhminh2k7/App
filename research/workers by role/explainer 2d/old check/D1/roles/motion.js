const CLIP_BELOW = (poly, s) => {
  const out = [];
  const n = poly.length;
  for (let i = 0; i < n; i++) {
    const P = poly[i], Q = poly[(i + 1) % n];
    const pin = P[1] >= s, qin = Q[1] >= s;
    if (pin) out.push(P);
    if (pin !== qin) {
      const k = (s - P[1]) / (Q[1] - P[1]);
      out.push([P[0] + (Q[0] - P[0]) * k, s]);
    }
  }
  return out;
};

// tank level for this file: full 0.70 until 6.0, drains to 0.10 by 8.4 and holds,
// then only rises from 14.3 to 0.70 at 19.6 (never drops again)
const motionSmooth01 = u => {
  u = Math.max(0, Math.min(1, u));
  return u * u * (3 - 2 * u);
};
const motionTankK = t => {
  if (t <= 6.0) return 0.70;
  if (t <= 8.4) return 0.70 + (0.10 - 0.70) * motionSmooth01((t - 6.0) / 2.4);
  if (t <= 14.3) return 0.10;
  if (t <= 19.6) return 0.10 + (0.70 - 0.10) * motionSmooth01((t - 14.3) / 5.3);
  return 0.70;
};

function draw(g, t) {
  // 1. background, always first
  S.art.bg(g);

  // 2. pipe body, then the water in it
  S.art.pipe(g);
  S.art.pipewater(g, S.pipeK(t));

  // 3. tank and its water (water = the part of the tank shape below its surface)
  S.art.tank(g);
  const tk = motionTankK(t);
  const tankY = S.surfaceY(S.geo.tankPoly, tk);
  g.at({ id: "tankwater" }, g => {
    const wp = CLIP_BELOW(S.geo.tankPoly, tankY);
    if (wp.length >= 3) g.shape(wp, { fill: S.col.water, line: 0 });
  });

  // 4. bowl and its water; pour runs through the neck during the drain of the tank
  const pour = (t >= 6.0 && t <= 8.4) ? Math.min(1, (t - 6.0) / 2.4) : 0;
  const bowlY = S.surfaceY(S.geo.bowl, S.bowlK(t));
  S.art.bowl(g);
  g.at({ id: "bowlwater" }, g => {
    const bp = CLIP_BELOW(S.geo.bowl, bowlY);
    if (bp.length >= 3) g.shape(bp, { fill: S.col.water, line: 0 });
    if (pour > 0) {
      g.line([[345, 878], [345, bowlY]], { w: 22, color: S.col.water, soft: true, draw: pour });
    }
  });

  // 5. tap and its flow (only while open)
  S.art.tap(g);
  S.art.tapflow(g, S.tapOpen(t), tankY);

  // 6. float rides on the tank water surface, but its bottom never goes below the
  //    tank floor (872): ball centre at most 836. Rod first, then the ball alone.
  const fy = Math.min(tankY, 836);
  g.line([[S.geo.float.x, fy], S.geo.float.pivot], { w: 8, color: S.col.line, soft: true });
  g.at({ id: "float" }, g => {
    g.circle(S.geo.float.x, fy, S.geo.float.r, { fill: S.col.float, line: 0 });
  });

  // 7. flap, chain, handle
  const turn = S.handleTurn(t);
  S.art.flap(g, S.flapUp(t));
  S.art.chain(g, turn, S.flapUp(t));
  S.art.handle(g, turn);

  // 8. person pushes the handle
  S.art.person(g, t);
}

// labels drawn over everybody (6 labels, 1 to 3 words, none of them a word the subtitle shows then)
function drawTop(g, t) {
  // label 1: the push (0.3-2.6)
  if (t >= 0.3 && t < 2.6) {
    g.label("person", [855, 620], [120, -240], { at: 0.3 });
  }
  // label 2: the handle lifts the flap (3.0-5.6)
  if (t >= 3.0 && t < 5.6) {
    g.label("lever", [620, 580], [180, -250], { at: 3.0 });
  }
  // label 3: water pours into the bowl (6.0-8.4)
  if (t >= 6.0 && t < 8.4) {
    g.label("flush water", [330, 700], [-150, -330], { at: 6.0 });
  }
  // label 4: the pipe fills (8.8-11.4)
  if (t >= 8.8 && t < 11.4) {
    g.label("trap", [220, 1030], [-60, -600], { at: 8.8 });
  }
  // label 5: the float drops, the tap opens (14.3-16.8)
  if (t >= 14.3 && t < 16.8) {
    g.label("ball", [235, 600], [-150, -200], { at: 14.3 });
  }
  // label 6: water rises, the tap closes (17.2-19.6)
  if (t >= 17.2 && t < 19.6) {
    g.label("refill", [235, 640], [-150, -230], { at: 17.2 });
  }
}
