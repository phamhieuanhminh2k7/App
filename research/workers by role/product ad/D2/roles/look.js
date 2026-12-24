const C = S.col;
const clamp01 = (v) => Math.max(0, Math.min(1, v));

S.art = {
  pot: (g, level) => {
    const L = clamp01(level);

    g.group("body", () => {
      g.rect(-160, -400, 320, 400, { fill: C.TERRA, r: 24 });
    });

    g.group("plant", () => {
      g.line(0, -440, 0, -575, { stroke: C.LEAF, width: 12 });
      g.ellipse(-55, -510, 58, 26, { fill: C.LEAF, turn: -25 });
      g.ellipse(55, -550, 58, 26, { fill: C.LEAF, turn: 25 });
      g.ellipse(0, -578, 36, 22, { fill: C.LEAF });
    });

    g.group("rim", () => {
      g.rect(-200, -440, 400, 56, { fill: C.INK, r: 20 });
    });

    g.group("window", () => {
      g.rect(-64, -326, 128, 204, { fill: C.INK, r: 18 });
      g.rect(-56, -318, 112, 188, { fill: C.CREAM, r: 0 });
    });

    g.group("water", () => {
      const h = 188 * L;
      if (h > 0) {
        g.rect(-56, -130 - h, 112, h, { fill: C.WATER, r: 0 });
      }
    });
  },

  picture1: (g, k) => {
    const n = Math.floor(clamp01(k) * 30 + 1e-6);
    for (let i = 0; i < 30; i++) {
      const col = i % 10;
      const row = Math.floor(i / 10);
      const x = -324 + col * 72;
      const y = -110 + row * 110;
      if (i < n) {
        g.rect(x - 26, y - 26, 52, 52, { fill: C.WATER, r: 12 });
      } else {
        g.rect(x - 26, y - 26, 52, 52, { fill: C.INK, r: 12, alpha: 0.15 });
      }
    }
  },

  picture2: (g, k) => {
    const lvl = 0.3 + 0.5 * clamp01(k);
    const h = 428 * lvl;
    const py = 214 - h;

    g.rect(-110, -230, 220, 460, { fill: C.INK, r: 40 });
    g.rect(-94, -214, 188, 428, { fill: C.CREAM, r: 0 });
    g.rect(-94, 214 - h, 188, h, { fill: C.WATER, r: 0 });
    g.line(94, py, 118, py, { stroke: C.TERRA, width: 8 });
    g.poly([[118, py], [172, py - 18], [172, py + 18]], { fill: C.TERRA });
  },

  picture3: (g, k) => {
    const p = clamp01(k);
    const px = 60 - 120 * p;

    // battery, crossed out
    g.rect(-290, -70, 120, 140, { fill: C.INK, r: 12 });
    g.rect(-260, -92, 40, 24, { fill: C.INK, r: 6 });
    g.line(-275, -55, -185, 35, { stroke: C.TERRA, width: 16 });
    g.line(-185, -55, -275, 35, { stroke: C.TERRA, width: 16 });

    // socket
    g.rect(140, -80, 100, 140, { fill: C.INK, r: 14 });
    g.circle(170, -20, 9, { fill: C.CREAM });
    g.circle(210, -20, 9, { fill: C.CREAM });

    // plug, pulling away from the socket, crossed out
    g.rect(px, -45, 80, 90, { fill: C.TERRA, r: 14 });
    g.rect(px + 80, -30, 30, 14, { fill: C.CREAM });
    g.rect(px + 80, 16, 30, 14, { fill: C.CREAM });
    g.line(px + 10, -36, px + 70, 36, { stroke: C.INK, width: 12 });
    g.line(px + 70, -36, px + 10, 36, { stroke: C.INK, width: 12 });
  }
};

S.artBox = {
  pot: { w: 400, h: 600 },
  picture1: { w: 760, h: 500 },
  picture2: { w: 760, h: 500 },
  picture3: { w: 760, h: 500 }
};
