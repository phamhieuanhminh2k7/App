function draw(t, g) {
  var mom = S.at(t);
  var C = S.col;
  var P = S.prod;
  var wp = P.water;

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  var boxes = S.box[mom.name];
  var box = boxes ? boxes.product : null;
  if (!box) return;

  var sc = box.w / P.w;
  var lvl = S.level(t);
  var waterH = wp.maxH * lvl;

  g.group("product", function () {
    g.group("plant", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(192, 70, 16, 220, { fill: C.LEAF, r: 6 });
        g.ellipse(130, 110, 70, 40, { fill: C.LEAF, turn: -30 });
        g.ellipse(270, 100, 70, 40, { fill: C.LEAF, turn: 30 });
        g.ellipse(200, 40, 55, 35, { fill: C.LEAF });
        g.ellipse(120, 200, 60, 32, { fill: C.LEAF, turn: 20 });
        g.ellipse(280, 190, 60, 32, { fill: C.LEAF, turn: -20 });
      });
    });

    g.group("body", function () {
      g.at(box.x, box.y, sc, function () {
        g.poly([[25, 350], [375, 350], [320, 600], [80, 600]], { fill: C.TERRA });
      });
    });

    g.group("rim", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(0, 280, 400, 70, { fill: C.INK, r: 12 });
      });
    });

    g.group("window", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(165, 375, 70, 190, { fill: C.CREAM, r: 8 });
      });
    });

    g.group("water", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(wp.x, wp.bottom - waterH, wp.w, waterH, { fill: C.WATER });
      });
    });
  });
}
