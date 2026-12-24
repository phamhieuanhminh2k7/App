function mot_clamp(v) {
  return Math.max(0, Math.min(1, v));
}

function mot_offsets(move, p) {
  var o = {dx: 0, dy: 0, s: 1, a: 1};
  if (move === "pop") o.s = 0.8 + 0.2 * p;
  else if (move === "slide_left") o.dx = 40 * (1 - p);
  else if (move === "slide_right") o.dx = -40 * (1 - p);
  else if (move === "rise") o.dy = 40 * (1 - p);
  else if (move === "drop") o.dy = -40 * (1 - p);
  else if (move === "fade") o.a = p;
  return o;
}

function mot_words(g, groupName, box, text, size, fill, o, bold) {
  g.group(groupName, function () {
    var cx = box.x + box.w / 2 + o.dx;
    var cy = box.y + box.h / 2 + o.dy;
    g.at(cx, cy, o.s, function () {
      g.text(text, 0, 0, size, {fill: fill, alpha: o.a, bold: bold});
    });
  });
}

function draw(t, g) {
  var tt = Math.min(Math.max(t, 0), 19.9999);
  var m = S.now(tt);
  if (!m) return;

  var name = m.name;
  var parts = S.on[name];
  var B = S.box[name];
  var W = S.words[name];
  var Z = S.size[name];
  var k = mot_clamp((tt - m.from) / (m.to - m.from));
  var p = mot_clamp(S.ease(tt, m.from, m.from + 0.4));
  var still = {dx: 0, dy: 0, s: 1, a: 1};
  var mv = mot_offsets(m.move, p);
  var headlineMo = (name === "end") ? still : mv;

  // water level per moment (the only thing that changes in the product)
  var level = 1;
  if (name === "p1") level = 1 - 0.7 * k;
  else if (name === "p2") level = 0.3 + 0.5 * k;
  else if (name === "p3") level = 0.8;

  // product: always on screen, same look everywhere
  g.group("product", function () {
    var P = B.product;
    var sc = P.w / S.potSize.w;
    g.at(P.x + P.w / 2, P.y + P.h, sc, function () {
      S.art.pot(g, level);
    });
  });

  // pictures: each stays on screen for its whole moment
  var picN = 0;
  if (name === "p1") picN = 1;
  else if (name === "p2") picN = 2;
  else if (name === "p3") picN = 3;

  if (picN > 0) {
    g.group("pic", function () {
      var P = B.pic;
      g.at(P.x + P.w / 2, P.y + P.h / 2, P.w / S.picSize.w, function () {
        g.rect(-375, -250, 750, 500, {fill: S.col.INK, alpha: 0.1, r: 30});
        S.art["picture" + picN](g, k);
      });
    });
  }

  if (parts.indexOf("headline") >= 0) {
    mot_words(g, "headline", B.headline, W.headline, Z.headline, S.col.INK, headlineMo, true);
  }

  if (parts.indexOf("sub") >= 0) {
    mot_words(g, "sub", B.sub, W.sub, Z.sub, S.col.INK, still, false);
  }

  if (parts.indexOf("price") >= 0) {
    // in price the words are an object {price:"$24"}; in end they are the string "$24"
    var priceText = (typeof W.price === "object") ? W.price.price : W.price;
    var pmo = (name === "end") ? still : mv;
    mot_words(g, "price", B.price, priceText, Z.price, S.col.TERRA, pmo, true);
  }

  if (parts.indexOf("button") >= 0) {
    g.group("button", function () {
      var Bx = B.button;
      g.rect(Bx.x + mv.dx, Bx.y + mv.dy, Bx.w, Bx.h, {fill: S.col.TERRA, r: 30, alpha: mv.a});
      g.text(W.button, Bx.x + Bx.w / 2 + mv.dx, Bx.y + Bx.h / 2 + mv.dy, Z.button,
        {fill: S.col.CREAM, alpha: mv.a, bold: true});
    });
  }
}
