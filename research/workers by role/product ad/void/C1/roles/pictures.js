function draw(t, g) {
  const C = S.col;
  const m = S.moment(t);

  // Shared backing panel for each picture: a framed CREAM card inside the pic area (x 60..1020, y 520..1040).
  const panel = (gr) => {
    gr.rect(60, 520, 960, 520, { fill: C.INK, r: 30 });
    gr.rect(72, 532, 936, 496, { fill: C.CREAM, r: 24 });
  };

  if (m.name === "p1") {
    g.group("pic1", () => {
      panel(g);
      const cols = 6, tile = 80, gap = 18, step = tile + gap;
      const x0 = 255, y0 = 544;
      const p = S.ease(t, m.from + 0.3, m.to - 0.3);
      const filled = Math.floor(p * 30);
      for (let i = 0; i < 30; i++) {
        const c = i % cols, r = Math.floor(i / cols);
        const x = x0 + c * step, y = y0 + r * step;
        if (i < filled) {
          g.rect(x, y, tile, tile, { fill: C.LEAF, r: 14 });
        } else if (i === filled) {
          g.rect(x, y, tile, tile, { fill: C.TERRA, r: 14 });
        } else {
          g.rect(x, y, tile, tile, { fill: C.INK, r: 14 });
          g.rect(x + 6, y + 6, tile - 12, tile - 12, { fill: C.CREAM, r: 9 });
        }
      }
    });
  }

  if (m.name === "p2") {
    g.group("pic2", () => {
      panel(g);
      const gx = 480, gy = 560, gw = 120, gh = 440;
      const bottom = gy + gh;
      const lv = S.levelAt(t);
      const wh = gh * lv;
      const ly = bottom - wh;
      g.rect(gx - 10, gy - 10, gw + 20, gh + 20, { fill: C.INK, r: 20 });
      g.rect(gx, gy, gw, gh, { fill: C.CREAM, r: 10 });
      g.rect(gx, ly, gw, wh, { fill: C.WATER });
      [0.25, 0.5, 0.75].forEach(k => {
        const y = bottom - gh * k;
        g.line(gx - 40, y, gx - 12, y, { stroke: C.INK, width: 6 });
      });
      g.poly([[gx + gw + 16, ly], [gx + gw + 52, ly - 20], [gx + gw + 52, ly + 20]], { fill: C.TERRA });
    });
  }

  if (m.name === "p3") {
    g.group("pic3", () => {
      panel(g);
      const p = S.ease(t, m.from + 0.3, m.from + 1.2);
      const slash = (x1, y1, x2, y2) => {
        g.line(x1, y1, x1 + (x2 - x1) * p, y1 + (y2 - y1) * p, { stroke: C.TERRA, width: 22 });
      };
      // battery
      g.rect(240, 720, 180, 120, { fill: C.INK, r: 16 });
      g.rect(420, 750, 18, 60, { fill: C.INK, r: 6 });
      slash(240, 700, 438, 860);
      // plug
      g.rect(680, 730, 140, 120, { fill: C.INK, r: 18 });
      g.rect(700, 680, 18, 60, { fill: C.INK, r: 6 });
      g.rect(762, 680, 18, 60, { fill: C.INK, r: 6 });
      slash(664, 664, 836, 876);
    });
  }
}
