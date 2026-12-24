// Look: the pot and the three pictures. Draws only shapes, no text.
const clampL = (v) => Math.max(0, Math.min(1, v));

S.art = {
  pot: function (g, level) {
    const L = clampL(level);

    g.group("body", () => {
      g.rect(-100, -260, 200, 260, { fill: S.col.TERRA, r: 24 });
    });

    g.group("rim", () => {
      g.rect(-118, -292, 236, 40, { fill: S.col.INK, r: 12 });
    });

    g.group("window", () => {
      g.rect(-44, -204, 88, 104, { fill: S.col.INK, r: 10 });
      g.rect(-38, -198, 76, 92, { fill: S.col.CREAM, r: 6 });
    });

    g.group("water", () => {
      const h = 92 * L;
      if (h > 0) {
        g.rect(-38, -106 - h, 76, h, { fill: S.col.WATER });
      }
    });

    g.group("plant", () => {
      g.line(0, -292, 0, -380, { stroke: S.col.LEAF, width: 8 });
      g.ellipse(-30, -340, 40, 20, { fill: S.col.LEAF, turn: -30 });
      g.ellipse(30, -360, 40, 20, { fill: S.col.LEAF, turn: 30 });
    });
  },

  // 30 days: a grid of 30 day-dots that fill in as k runs 0..1
  picture1: function (g, k) {
    const K = clampL(k);
    const lit = Math.floor(K * 30);
    for (let i = 0; i < 30; i++) {
      const row = Math.floor(i / 6);
      const col = i % 6;
      const x = -210 + 84 * col;
      const y = -168 + 84 * row;
      if (i === lit - 1) {
        g.circle(x, y, 28, { fill: S.col.TERRA });
      } else if (i < lit) {
        g.circle(x, y, 28, { fill: S.col.LEAF });
      } else {
        g.circle(x, y, 28, { fill: S.col.INK, alpha: 0.15 });
      }
    }
  },

  // Reading the level: a tube that fills with water and a pointer that rises with k
  picture2: function (g, k) {
    const K = clampL(k);
    g.rect(-50, -190, 100, 380, { fill: S.col.INK, r: 20 });
    g.rect(-42, -182, 84, 364, { fill: S.col.CREAM, r: 8 });
    const h = 364 * K;
    if (h > 0) {
      g.rect(-42, 182 - h, 84, h, { fill: S.col.WATER });
    }
    for (let j = 0; j <= 4; j++) {
      const y = 182 - j * 91;
      g.line(42, y, 66, y, { stroke: S.col.INK, width: 4 });
    }
    const py = 182 - 364 * K;
    g.poly(
      [[70, py], [100, py - 14], [100, py + 14]],
      { fill: S.col.TERRA }
    );
  },

  // No battery, no plug: a battery and a plug with nothing joining them
  picture3: function (g, k) {
    const K = clampL(k);
    // battery
    g.rect(-270, -60, 170, 120, { fill: S.col.INK, r: 14 });
    g.rect(-100, -30, 14, 60, { fill: S.col.INK });
    g.rect(-256, -46, 142, 92, { fill: S.col.CREAM, r: 8 });
    // plug
    g.rect(110, -70, 120, 140, { fill: S.col.LEAF, r: 20 });
    g.rect(140, -120, 14, 50, { fill: S.col.INK });
    g.rect(190, -120, 14, 50, { fill: S.col.INK });
    // the gap between them
    g.line(-86, 0, 110, 0, { stroke: S.col.INK, width: 6, alpha: 0.3 });
    // a cross that grows in as k runs
    const a = 0.4 + 0.6 * K;
    g.line(-30, -30, 30, 30, { stroke: S.col.TERRA, width: 10, alpha: a });
    g.line(30, -30, -30, 30, { stroke: S.col.TERRA, width: 10, alpha: a });
  }
};

S.artBox = {
  pot: { w: 240, h: 420 },
  picture1: { w: 600, h: 420 },
  picture2: { w: 600, h: 420 },
  picture3: { w: 600, h: 420 }
};
