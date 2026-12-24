// look: pot, pictures. Draws only shapes; no words, no numbers.

S.artBox = {
  pot:      { w:400, h:520 },
  picture1: { w:750, h:500 },
  picture2: { w:750, h:500 },
  picture3: { w:750, h:500 }
};

S.art = {
  pot: function (g, level) {
    var lv = Math.max(0, Math.min(1, level));
    g.group("body", () => {
      g.poly([[-170,-300],[170,-300],[150,0],[-150,0]], {fill:S.col.TERRA});
    });
    g.group("rim", () => {
      g.rect(-200,-340,400,50,{fill:S.col.INK,r:12});
    });
    g.group("window", () => {
      g.rect(-60,-250,120,190,{fill:S.col.INK,r:14});
      g.rect(-50,-240,100,170,{fill:S.col.CREAM,r:10});
    });
    g.group("water", () => {
      var wh = 160 * lv;
      if (wh > 0) {
        g.rect(-50, -70 - wh, 100, wh, {fill:S.col.WATER});
      }
    });
    g.group("plant", () => {
      g.line(0,-340,0,-470,{stroke:S.col.LEAF,width:12});
      g.ellipse(-45,-430,55,28,{fill:S.col.LEAF,turn:-30});
      g.ellipse(45,-455,55,28,{fill:S.col.LEAF,turn:30});
      g.ellipse(0,-500,38,22,{fill:S.col.LEAF});
    });
  },

  picture1: function (g, k) {
    // 30 days passing: a row of 30 small dots filling in one by one, plus a sun arc moving across
    var filled = Math.floor(k * 30);
    for (var i = 0; i < 30; i++) {
      var col = i % 10, row = Math.floor(i / 10);
      var x = -300 + col * 66, y = -120 + row * 110;
      var on = i < filled;
      g.circle(x, y, 26, {fill: on ? S.col.WATER : S.col.INK, alpha: on ? 1 : 0.25});
    }
    var sx = -330 + 660 * k;
    g.circle(sx, 200, 30, {fill:S.col.TERRA});
    g.line(-330, 200, 330, 200, {stroke:S.col.INK, width:6, alpha:0.4});
  },

  picture2: function (g, k) {
    // the water level being read: a tall gauge whose fill rises, with a marker arrow
    g.rect(-260,-220,120,440,{fill:S.col.INK,r:16});
    g.rect(-250,-210,100,420,{fill:S.col.CREAM,r:12});
    var h = 400 * k;
    if (h > 0) g.rect(-250, 200 - h, 100, h, {fill:S.col.WATER});
    var my = 200 - h;
    g.poly([[-130,my],[-90,my-20],[-90,my+20]], {fill:S.col.TERRA});
    g.line(-90, my, 300, my, {stroke:S.col.TERRA, width:8, alpha:0.6});
    g.circle(300, my, 22, {fill:S.col.LEAF});
  },

  picture3: function (g, k) {
    // nothing to plug in: a sun-like power dot with no cable, a leaf-green drop sliding in from the side
    var dx = 200 - 200 * k;
    g.circle(-180, 0, 90, {fill:S.col.LEAF, alpha:0.2});
    g.circle(-180, 0, 60, {fill:S.col.LEAF});
    g.line(-90, 0, 120, 0, {stroke:S.col.INK, width:8, alpha:0.15});
    g.rect(120, -60, 60, 120, {fill:S.col.INK, alpha:0.15, r:10});
    g.circle(230 + dx * 0.0, 0, 34, {fill:S.col.WATER, alpha:k});
  }
};
