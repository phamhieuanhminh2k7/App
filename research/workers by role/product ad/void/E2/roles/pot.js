function draw(t, g) {
  const tt = (typeof t === "number" && isFinite(t)) ? t : 0;
  const mom = S.moment(tt) || S.TL[0];
  const box = (S.box && S.box[mom.name]) || S.box.hook;
  const b = box.product || S.box.hook.product;
  const s = b.w / S.prod.w;
  const level = S.level(tt);

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: S.col.CREAM });
  });

  g.group("product", function () {
    g.at(b.x, b.y, s, function () {
      g.group("plant", function () {
        g.rect(196, 140, 8, 115, { fill: S.col.LEAF });
        g.ellipse(200, 70, 40, 60, { fill: S.col.LEAF });
        g.ellipse(140, 160, 55, 26, { fill: S.col.LEAF, turn: -25 });
        g.ellipse(262, 150, 55, 26, { fill: S.col.LEAF, turn: 25 });
      });

      g.group("body", function () {
        g.poly([[50, 300], [350, 300], [310, 600], [90, 600]], { fill: S.col.TERRA });
      });

      g.group("rim", function () {
        g.rect(30, 240, 340, 60, { fill: S.col.INK, r: 14 });
      });

      g.group("window", function () {
        g.rect(170, 335, 60, 220, { fill: S.col.INK, r: 12 });
        g.rect(178, 343, 44, 204, { fill: S.col.CREAM });
      });

      g.group("water", function () {
        if (level > 0) {
          const h = 204 * level;
          g.rect(178, 547 - h, 44, h, { fill: S.col.WATER });
        }
      });
    });
  });
}
