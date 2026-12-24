S.potBox = { w: 400, h: 560 };

S.pot = function (g, level) {
  const L = Math.max(0, Math.min(1, level));
  const innerH = 174;            // window interior height, from y -282 to y -108
  const waterH = innerH * L;

  // Drawn first so the stem's base sits behind the body.
  g.group("plant", () => {
    g.line(0, -300, 0, -470, { stroke: S.col.leaf, width: 12 });
    g.ellipse(-40, -440, 46, 22, { fill: S.col.leaf, turn: -30 });
    g.ellipse(40, -470, 46, 22, { fill: S.col.leaf, turn: 30 });
    g.ellipse(0, -500, 22, 36, { fill: S.col.leaf });
  });

  g.group("body", () => {
    g.rect(-150, -330, 300, 330, { fill: S.col.terra, r: 40 });
  });

  g.group("rim", () => {
    g.rect(-170, -370, 340, 40, { fill: S.col.ink, r: 16 });
  });

  g.group("window", () => {
    g.rect(-44, -290, 88, 190, { fill: S.col.ink, r: 12 });
    g.rect(-36, -282, 72, innerH, { fill: S.col.cream, r: 8 });
  });

  g.group("water", () => {
    if (waterH > 0) {
      g.rect(-36, -108 - waterH, 72, waterH, { fill: S.col.water });
    }
  });
};
