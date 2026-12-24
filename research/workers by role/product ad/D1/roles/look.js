// ===== SIPPO look: pot and pictures =====
S.artBox = {
  pot: { w: 400, h: 560 },
  picture1: { w: 600, h: 440 },
  picture2: { w: 600, h: 440 },
  picture3: { w: 600, h: 440 }
};

S.art = {
  pot: function (g, level) {
    var L = Math.max(0, Math.min(1, level));
    g.group("body", () => {
      g.rect(-150, -400, 300, 400, { fill: S.col.TERRA, r: 24 });
    });
    g.group("rim", () => {
      g.rect(-180, -440, 360, 40, { fill: S.col.INK, r: 10 });
    });
    g.group("window", () => {
      g.rect(-40, -330, 80, 220, { fill: S.col.CREAM, r: 12 });
    });
    g.group("water", () => {
      var hh = 200 * L;
      g.rect(-30, -120 - hh, 60, hh, { fill: S.col.WATER });
    });
    g.group("plant", () => {
      g.line(0, -440, 0, -540, { stroke: S.col.LEAF, width: 10 });
      g.ellipse(-40, -500, 40, 18, { fill: S.col.LEAF, turn: -25 });
      g.ellipse(40, -520, 40, 18, { fill: S.col.LEAF, turn: 25 });
    });
  },

  picture1: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    var lit = Math.floor(K * 30);
    g.group("days", () => {
      for (var i = 0; i < 30; i++) {
        var col = i % 6;
        var row = Math.floor(i / 6);
        var x = -200 + col * 80;
        var y = -120 + row * 60;
        if (i < lit) {
          g.circle(x, y, 22, { fill: S.col.WATER });
        } else {
          g.circle(x, y, 22, { fill: S.col.INK, alpha: 0.2 });
        }
      }
    });
    g.group("progress", () => {
      g.rect(-250, 170, 500, 16, { fill: S.col.INK, alpha: 0.15, r: 8 });
      g.rect(-250, 170, 500 * K, 16, { fill: S.col.WATER, r: 8 });
    });
  },

  picture2: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    var level = 88 - 276 * K;
    g.group("gauge", () => {
      g.rect(-80, -200, 160, 300, { fill: S.col.INK, r: 20 });
      g.rect(-68, -188, 136, 276, { fill: S.col.CREAM, r: 12 });
      g.rect(-68, level, 136, 276 * K, { fill: S.col.WATER });
    });
    g.group("marks", () => {
      g.line(80, 88 - 276 * 0.25, 104, 88 - 276 * 0.25, { stroke: S.col.INK, width: 6 });
      g.line(80, 88 - 276 * 0.5, 104, 88 - 276 * 0.5, { stroke: S.col.INK, width: 6 });
      g.line(80, 88 - 276 * 0.75, 104, 88 - 276 * 0.75, { stroke: S.col.INK, width: 6 });
    });
    g.group("pointer", () => {
      g.poly([[120, level], [150, level - 14], [150, level + 14]], { fill: S.col.TERRA });
    });
  },

  picture3: function (g, k) {
    var K = Math.max(0, Math.min(1, k));
    var plugX = -270 + 170 * K;
    g.group("socket", () => {
      g.rect(-300, -60, 24, 120, { fill: S.col.INK, r: 6 });
    });
    g.group("cord", () => {
      g.line(-276, 0, plugX, 0, { stroke: S.col.INK, width: 6 });
    });
    g.group("plug", () => {
      g.rect(plugX, -30, 60, 60, { fill: S.col.TERRA, r: 10 });
    });
    g.group("battery", () => {
      g.rect(100, -50, 90, 50, { fill: S.col.INK, r: 8 });
      g.rect(190, -35, 10, 20, { fill: S.col.INK });
      g.line(90, -70, 200, 20, { stroke: S.col.TERRA, width: 10, alpha: K });
    });
  }
};
