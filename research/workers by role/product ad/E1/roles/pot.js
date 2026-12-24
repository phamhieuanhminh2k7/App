function draw(t, g) {
  const m = S.at(t);
  const box = S.box[m.name].product;
  const s = box.w / S.prod.w;
  const C = S.col;
  const lvl = S.level(t);
  const wp = S.prod.water;
  const wh = wp.maxH * lvl;

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", () => {
    g.at(box.x, box.y, s, () => {
      g.group("plant", () => {
        g.rect(192, 70, 16, 220, { fill: C.LEAF, r: 6 });
        g.ellipse(130, 110, 70, 40, { fill: C.LEAF, turn: -30 });
        g.ellipse(270, 100, 70, 40, { fill: C.LEAF, turn: 30 });
        g.ellipse(200, 40, 55, 35, { fill: C.LEAF });
        g.ellipse(120, 200, 60, 32, { fill: C.LEAF, turn: 20 });
        g.ellipse(280, 190, 60, 32, { fill: C.LEAF, turn: -20 });
      });

      g.group("body", () => {
        g.poly([[25, 350], [375, 350], [320, 600], [80, 600]], { fill: C.TERRA });
      });

      g.group("rim", () => {
        g.rect(0, 280, 400, 70, { fill: C.INK, r: 12 });
      });

      g.group("window", () => {
        g.rect(165, 375, 70, 190, { fill: C.CREAM, r: 8 });
      });

      g.group("water", () => {
        g.rect(wp.x, wp.bottom - wh, wp.w, wh, { fill: C.WATER });
      });
    });
  });
}
