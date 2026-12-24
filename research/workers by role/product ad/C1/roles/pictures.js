function draw(t, g) {
  const C = S.col;
  const m = S.moment(t);

  if (m.name === "p1") {
    g.group("pic1", () => {
      const cols = 6, tile = 56, gap = 12, step = tile + gap;
      const x0 = 342, y0 = 540;
      const p = S.ease(t, m.from + 0.3, m.to - 0.3);
      const filled = Math.floor(p * 30);
      for (let i = 0; i < 30; i++) {
        const c = i % cols, r = Math.floor(i / cols);
        const x = x0 + c * step, y = y0 + r * step;
        let fill = C.INK, alpha = 0.15;
        if (i < filled) { fill = C.LEAF; alpha = 1; }
        if (i === filled && filled < 30) { fill = C.TERRA; alpha = 1; }
        g.rect(x, y, tile, tile, { fill: fill, r: 12, alpha: alpha });
      }
    });
  }

  if (m.name === "p2") {
    g.group("pic2", () => {
      const gx = 495, gy = 560, gw = 90, gh = 300;
      const bottom = gy + gh;
      const lv = S.levelAt(t);
      const wh = gh * lv;
      const ly = bottom - wh;
      g.rect(gx - 10, gy - 10, gw + 20, gh + 20, { fill: C.INK, r: 20 });
      g.rect(gx, gy, gw, gh, { fill: C.CREAM, r: 10 });
      g.rect(gx, ly, gw, wh, { fill: C.WATER });
      [0.25, 0.5, 0.75].forEach(k => {
        const y = bottom - gh * k;
        g.line(gx - 30, y, gx - 10, y, { stroke: C.INK, width: 6 });
      });
      g.poly([[gx + gw + 14, ly], [gx + gw + 46, ly - 18], [gx + gw + 46, ly + 18]], { fill: C.TERRA });
    });
  }

  if (m.name === "p3") {
    g.group("pic3", () => {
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
