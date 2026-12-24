function draw(t, g) {
  var m = S.now(t);
  var name = m.name;
  var on = S.on[name];
  var B = S.box[name];
  var W = S.words[name];
  var Z = S.size[name];
  var k = Math.max(0, Math.min(1, (t - m.from) / (m.to - m.from)));
  var e = S.ease(t, m.from, m.from + 0.4);

  var still = {dx:0, dy:0, s:1, a:1};

  function motionOf(move, p) {
    var o = {dx:0, dy:0, s:1, a:1};
    if (move === "pop") o.s = 0.8 + 0.2 * p;
    else if (move === "slide_left") o.dx = 40 * (1 - p);
    else if (move === "slide_right") o.dx = -40 * (1 - p);
    else if (move === "rise") o.dy = 40 * (1 - p);
    else if (move === "drop") o.dy = -40 * (1 - p);
    else if (move === "fade") o.a = p;
    return o;
  }

  var mv = motionOf(m.move, e);
  var headlineMo = (name === "end") ? still : mv;

  // Fallback art, used only if the look part is missing (S.art undefined).
  var fbPot = function (gg, level) {
    gg.group("body", () => { gg.rect(-150, -400, 300, 400, {fill: S.col.TERRA, r: 20}); });
    gg.group("rim", () => { gg.rect(-180, -440, 360, 50, {fill: S.col.INK, r: 10}); });
    gg.group("window", () => { gg.rect(-70, -300, 140, 200, {fill: S.col.CREAM}); });
    gg.group("water", () => { gg.rect(-70, -100 - 200 * level, 140, 200 * level, {fill: S.col.WATER}); });
    gg.group("plant", () => {
      gg.line(0, -440, 0, -520, {stroke: S.col.LEAF, width: 10});
      gg.ellipse(-30, -500, 30, 15, {fill: S.col.LEAF, turn: -30});
      gg.ellipse(30, -505, 30, 15, {fill: S.col.LEAF, turn: 30});
    });
  };
  var fbPic1 = function (gg, kk) {
    var n = Math.round(30 * kk);
    for (var i = 0; i < 30; i++) {
      var col = i % 10, row = Math.floor(i / 10);
      gg.circle(-270 + col * 60, -100 + row * 60, 20,
        {fill: i < n ? S.col.LEAF : S.col.INK, alpha: i < n ? 1 : 0.2});
    }
  };
  var fbPic2 = function (gg, kk) {
    gg.rect(-300, -200, 80, 400, {fill: S.col.INK, alpha: 0.15});
    gg.rect(-300, 200 - 400 * kk, 80, 400 * kk, {fill: S.col.WATER});
  };
  var fbPic3 = function (gg, kk) {
    gg.rect(-40, -30, 80, 60, {fill: S.col.TERRA, r: 10});
    gg.line(-200, 0, -60, 0, {stroke: S.col.INK, width: 14});
    gg.line(120, -100, 240, 100, {stroke: S.col.TERRA, width: 20, alpha: 1});
    gg.line(240, -100, 120, 100, {stroke: S.col.TERRA, width: 20, alpha: 1});
  };

  var ART = S.art || {};
  var potFn = ART.pot || fbPot;
  var picFns = {
    1: ART.picture1 || fbPic1,
    2: ART.picture2 || fbPic2,
    3: ART.picture3 || fbPic3
  };

  function drawWords(group, box, text, size, fill, mo, bold) {
    g.group(group, () => {
      var cx = box.x + box.w / 2 + mo.dx;
      var cy = box.y + box.h / 2 + mo.dy;
      g.at(cx, cy, mo.s, () => {
        g.text(text, 0, 0, size, {fill: fill, alpha: mo.a, bold: bold});
      });
    });
  }

  // water level per moment (only this may change)
  var level = 1;
  if (name === "p1") level = 1 - 0.7 * k;
  else if (name === "p2") level = 0.3 + 0.5 * k;
  else if (name === "p3") level = 0.8;

  // product: always on screen, same look everywhere
  g.group("product", () => {
    var P = B.product;
    var sc = P.w / S.potSize.w;
    g.at(P.x + P.w / 2, P.y + P.h, sc, () => {
      potFn(g, level);
    });
  });

  // pictures: move in with the moment's entrance, and drift during the moment
  var picN = {p1:1, p2:2, p3:3}[name];
  if (picN) {
    g.group("pic" + picN, () => {
      var P = B.pic;
      var drift = 30 * k - 15;
      var pm = motionOf(m.move, e);
      var px = P.x + P.w / 2 + pm.dx + drift;
      var py = P.y + P.h / 2 + pm.dy;
      var ps = (P.w / S.picSize.w) * pm.s;
      g.at(px, py, ps, () => {
        picFns[picN](g, k);
      });
    });
  }

  if (on.indexOf("headline") >= 0) {
    drawWords("headline", B.headline, W.headline, Z.headline, S.col.INK, headlineMo, true);
  }
  if (on.indexOf("sub") >= 0) {
    drawWords("sub", B.sub, W.sub, Z.sub, S.col.INK, still, false);
  }
  if (on.indexOf("price") >= 0) {
    var pmo = (name === "end") ? still : mv;
    drawWords("price", B.price, W.price, Z.price, S.col.TERRA, pmo, true);
  }
  if (on.indexOf("button") >= 0) {
    g.group("button", () => {
      var Bx = B.button;
      g.rect(Bx.x + mv.dx, Bx.y + mv.dy, Bx.w, Bx.h, {fill: S.col.TERRA, r: 30, alpha: mv.a});
      g.text(W.button, Bx.x + Bx.w / 2 + mv.dx, Bx.y + Bx.h / 2 + mv.dy, Z.button, {fill: S.col.CREAM, alpha: mv.a, bold: true});
    });
  }
}
