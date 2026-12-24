function draw(t, g) {
  const C = S.col;
  const m = S.moment(t);
  const box = S.box[m.name].product;
  const k = box.w / S.product.w;
  const win = S.product.window;
  const level = S.level(t);

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", () => {
    g.at(box.x, box.y, k, () => {
      g.group("body", () => {
        g.rect(60, 345, 280, 255, { fill: C.TERRA, r: 28 });
      });

      g.group("rim", () => {
        g.rect(40, 290, 320, 55, { fill: C.TERRA, r: 14 });
      });

      g.group("window", () => {
        g.rect(win.x - 4, win.y - 4, win.w + 8, win.h + 8, { fill: C.INK, r: 8 });
        g.rect(win.x, win.y, win.w, win.h, { fill: C.CREAM, r: 4 });
      });

      g.group("water", () => {
        const h = win.h * level;
        if (h > 0) {
          g.rect(win.x, win.y + win.h - h, win.w, h, { fill: C.WATER });
        }
      });

      g.group("plant", () => {
        g.rect(196, 120, 8, 172, { fill: C.LEAF });
        g.ellipse(160, 130, 50, 22, { fill: C.LEAF, turn: -30 });
        g.ellipse(240, 95, 50, 22, { fill: C.LEAF, turn: 30 });
        g.ellipse(190, 40, 35, 18, { fill: C.LEAF, turn: -10 });
      });
    });
  });
}
