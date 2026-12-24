function draw(t, g) {
  const m = S.moment(t);
  const b = S.box[m.name].product;
  const s = b.w / S.prod.w;
  const L = S.level(t);

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: S.col.CREAM });
  });

  g.group("product", () => {
    g.at(b.x, b.y, s, () => {
      // plant first, so the stem goes into the pot behind the rim
      g.group("plant", () => {
        g.rect(196, 140, 8, 115, { fill: S.col.LEAF });
        g.ellipse(200, 70, 40, 60, { fill: S.col.LEAF });
        g.ellipse(140, 160, 55, 26, { fill: S.col.LEAF, turn: -25 });
        g.ellipse(262, 150, 55, 26, { fill: S.col.LEAF, turn: 25 });
      });

      g.group("body", () => {
        g.poly([[50, 300], [350, 300], [310, 600], [90, 600]], { fill: S.col.TERRA });
      });

      g.group("rim", () => {
        g.rect(30, 240, 340, 60, { fill: S.col.INK, r: 14 });
      });

      g.group("window", () => {
        g.rect(170, 335, 60, 220, { fill: S.col.INK, r: 12 });
        g.rect(178, 343, 44, 204, { fill: S.col.CREAM });
      });

      g.group("water", () => {
        if (L > 0) {
          const h = 204 * L;
          g.rect(178, 547 - h, 44, h, { fill: S.col.WATER });
        }
      });
    });
  });
}
