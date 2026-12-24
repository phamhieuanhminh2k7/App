S.art = {
  pot: function (g, level) {
    var L = Math.max(0, Math.min(1, level));
    g.group("body", function () {
      g.rect(-170, -380, 340, 380, { fill: S.col.TERRA, r: 30 });
    });
    g.group("rim", function () {
      g.rect(-200, -440, 400, 60, { fill: S.col.INK, r: 14 });
    });
    g.group("window", function () {
      g.rect(-50, -310, 100, 220, { fill: S.col.INK, r: 14 });
      g.rect(-40, -300, 80, 200, { fill: S.col.CREAM, r: 10 });
    });
    g.group("water", function () {
      var h = 200 * L;
      if (h > 0) {
        g.rect(-40, -100 - h, 80, h, { fill: S.col.WATER });
      }
    });
    g.group("plant", function () {
      g.line(0, -440, 0, -500, { stroke: S.col.LEAF, width: 12 });
      g.ellipse(-40, -480, 40, 22, { fill: S.col.LEAF, turn: -30 });
      g.ellipse(40, -500, 40, 22, { fill: S.col.LEAF, turn: 30 });
    });
  },

  picture1: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    var passed = Math.floor(K * 30);
    g.rect(-375, -250, 750, 500, { fill: S.col.LEAF, alpha: 0.15, r: 40 });
    var cols = [-250, -150, -50, 50, 150, 250];
    var rows = [-150, -75, 0, 75, 150];
    for (var row = 0; row < 5; row++) {
      for (var col = 0; col < 6; col++) {
        var i = row * 6 + col;
        var on = i < passed;
        g.circle(cols[col], rows[row], 26, {
          fill: on ? S.col.WATER : S.col.INK,
          alpha: on ? 1 : 0.25
        });
      }
    }
  },

  picture2: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    g.rect(-375, -250, 750, 500, { fill: S.col.LEAF, alpha: 0.15, r: 40 });
    g.rect(-200, -180, 160, 360, { fill: S.col.INK, r: 14 });
    g.rect(-190, -170, 140, 340, { fill: S.col.CREAM, r: 8 });
    var fillH = 340 * K;
    if (fillH > 0) {
      g.rect(-190, 170 - fillH, 140, fillH, { fill: S.col.WATER });
    }
    for (var j = 1; j <= 3; j++) {
      var ty = 170 - 85 * j;
      g.line(-40, ty, -10, ty, { stroke: S.col.INK, width: 6 });
    }
    var my = 170 - fillH;
    g.poly([[10, my], [50, my - 18], [50, my + 18]], { fill: S.col.TERRA });
  },

  picture3: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    g.rect(-375, -250, 750, 500, { fill: S.col.LEAF, alpha: 0.15, r: 40 });
    g.rect(140, -120, 130, 240, { fill: S.col.INK, r: 24 });
    g.rect(180, -70, 14, 44, { fill: S.col.CREAM });
    g.rect(226, -70, 14, 44, { fill: S.col.CREAM });
    g.rect(-300, -50, 120, 100, { fill: S.col.INK, r: 18 });
    g.rect(-180, -30, 50, 14, { fill: S.col.INK });
    g.rect(-180, 6, 50, 14, { fill: S.col.INK });
    g.line(140, -120, 270, 120, { stroke: S.col.TERRA, width: 16, alpha: K });
    g.line(270, -120, 140, 120, { stroke: S.col.TERRA, width: 16, alpha: K });
  }
};

S.artBox = {
  pot: { w: S.potSize.w, h: S.potSize.h },
  picture1: { w: S.picSize.w, h: S.picSize.h },
  picture2: { w: S.picSize.w, h: S.picSize.h },
  picture3: { w: S.picSize.w, h: S.picSize.h }
};
