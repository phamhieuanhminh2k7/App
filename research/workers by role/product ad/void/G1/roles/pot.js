function draw(t, g) {
  var col = S.col;
  var mom = S.moment(t);
  var boxes = S.box[mom.name] || S.box.hook;
  var pb = boxes.product;
  var scl = pb.w / S.product.w;
  var win = S.product.window;
  var lev = S.level(t);
  var waterH = win.h * Math.max(0, Math.min(1, lev));

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: col.CREAM });
  });

  g.group("product", function () {
    g.at(pb.x, pb.y, scl, function () {
      g.group("body", function () {
        g.rect(60, 345, 280, 255, { fill: col.TERRA, r: 28 });
      });

      g.group("rim", function () {
        g.rect(40, 290, 320, 55, { fill: col.TERRA, r: 14 });
      });

      g.group("window", function () {
        g.rect(win.x - 4, win.y - 4, win.w + 8, win.h + 8, { fill: col.INK, r: 8 });
        g.rect(win.x, win.y, win.w, win.h, { fill: col.CREAM, r: 4 });
      });

      g.group("water", function () {
        if (waterH > 0) {
          g.rect(win.x, win.y + win.h - waterH, win.w, waterH, { fill: col.WATER });
        }
      });

      g.group("plant", function () {
        g.rect(196, 120, 8, 172, { fill: col.LEAF });
        g.ellipse(160, 130, 50, 22, { fill: col.LEAF, turn: -30 });
        g.ellipse(240, 95, 50, 22, { fill: col.LEAF, turn: 30 });
        g.ellipse(190, 40, 35, 18, { fill: col.LEAF, turn: -10 });
      });
    });
  });
}
