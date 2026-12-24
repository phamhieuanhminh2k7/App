// ===== role "water": all water and only water =====
const WATER_LIGHT = tint(S.col.water, "#ffffff", 0.4); // same look as the level() water in the tank

// Height of the bowl's water surface for a fill k (same formula as level()).
function bowlSurfaceY(k) {
  const ys = S.geo.bowl.map(p => p[1]);
  const top = Math.min(...ys);
  const bottom = Math.max(...ys);
  return bottom + 14 - k * (bottom - top + 28);
}

// Water is drawn over the glass of the tank, bowl and pipe so it stays visible.
function drawTop(g, t) {
  // Tank water: clipped to the inside of the tank so it never shows outside it.
  g.at({ id: "tankwater" }, g => {
    g.inside(c => c.rect(262, 382, 556, 356), g => {
      level(g, S.geo.tankPts, { k: S.tankK(t), color: S.col.water });
    });

    // Water pouring from the tank drain down onto the bowl water during line 3.
    const pour = bump(t, 6.0, 2.4);
    if (pour > 0.001) {
      const landY = bowlSurfaceY(S.bowlK(t));
      g.at({ a: pour }, g => {
        stream(g, [[540, 736], [540, landY]], {
          n: 7,
          moved: t * 300,
          draw: (g, i, k) => g.circle(0, 0, 9, { fill: WATER_LIGHT, line: 0 })
        });
      });
    }
  });

  g.at({ id: "bowlwater" }, g => {
    level(g, S.geo.bowl, { k: S.bowlK(t), color: S.col.water });
  });

  g.at({ id: "pipewater" }, g => {
    pipe(g, S.geo.pipe.pts, {
      w: S.geo.pipe.w,
      full: S.pipeK(t),
      moved: t * 200,
      color: S.col.water
    });
  });
}

function draw(g, t) {
  // The stream from the tap is drawn only while the tap is open.
  const open = S.tapOpen(t);
  if (open > 0.001) {
    g.at({ id: "tapflow", a: open }, g => {
      const surf = S.floatY(t);
      stream(g, [[S.geo.tap.x, S.geo.tap.y + 12], [S.geo.tap.x, surf]], {
        n: 9,
        moved: t * 300,
        draw: (g, i, k) => g.circle(0, 0, 10, { fill: WATER_LIGHT, line: 0 })
      });
    });
  }
}
