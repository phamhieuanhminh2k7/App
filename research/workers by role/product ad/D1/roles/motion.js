// ===== your file, corrected: product kept clear of the picture in p1, p2, p3 =====
function draw(t, g) {
  var m = S.now(t);
  var name = m.name;
  var box = S.box[name];
  var p = S.ease(t, m.from, m.from + S.enter.dur);
  var k = S.ease(t, m.from, m.to);
  var zero = { dx: 0, dy: 0, sc: 1, al: 1 };

  function entr(move, pr) {
    var d = S.enter.dist * (1 - pr);
    var r = { dx: 0, dy: 0, sc: 1, al: 1 };
    if (move === "rise") r.dy = d;
    else if (move === "drop") r.dy = -d;
    else if (move === "slide_left") r.dx = d;
    else if (move === "slide_right") r.dx = -d;
    else if (move === "pop") r.sc = S.enter.popFrom + (1 - S.enter.popFrom) * pr;
    else if (move === "fade") r.al = pr;
    return r;
  }

  function fitS(bx, art) {
    return Math.min(bx.w / art.w, bx.h / art.h);
  }

  // PRODUCT (stands still on entry)
  var level = 0.8;
  if (name === "p1") level = 1 - 0.5 * k;
  if (name === "p2") level = 0.5;
  if (name === "p3") level = 0.8;
  var pb0 = box.product;
  var sideMoment = (name === "p1" || name === "p2" || name === "p3");
  // In p1..p3 the pot is drawn at scale 1 (560 high, top at y 1130), so it clears the picture (bottom y 1040).
  var productScale = sideMoment ? 1 : fitS(pb0, S.artBox.pot);
  g.group("product", () => {
    g.at(pb0.x + pb0.w / 2, pb0.y + pb0.h, productScale, () => {
      S.art.pot(g, level);
    });
  });

  // PICTURES (stand still on entry)
  if (sideMoment) {
    var picFn = name === "p1" ? S.art.picture1 : (name === "p2" ? S.art.picture2 : S.art.picture3);
    var picName = name === "p1" ? "pic1" : (name === "p2" ? "pic2" : "pic3");
    var pb = box.pic;
    var pss = fitS(pb, S.artBox.picture1);
    g.group(picName, () => {
      g.at(pb.x + pb.w / 2, pb.y + pb.h / 2, pss, () => {
        picFn(g, k);
      });
    });
  }

  // HEADLINE (moves on entry for hook, p1, p2, p3; the name stands still in end)
  var headE = (name === "hook" || name === "p1" || name === "p2" || name === "p3") ? entr(m.move, p) : zero;
  if (S.words[name].headline && box.headline) {
    var hb = box.headline;
    var hs = (name === "hook" || name === "end") ? S.size.name : S.size.headline;
    g.group("headline", () => {
      g.at(hb.x + hb.w / 2 + headE.dx, hb.y + hb.h / 2 + headE.dy, headE.sc, () => {
        g.text(S.words[name].headline, 0, 0, hs, { fill: S.col.INK, bold: true, alpha: headE.al });
      });
    });
  }

  // SUB LINE (stands still)
  if (S.words[name].sub && box.sub) {
    var sb = box.sub;
    g.group("sub", () => {
      g.text(S.words[name].sub, sb.x + sb.w / 2, sb.y + sb.h / 2, S.size.sub, { fill: S.col.INK });
    });
  }

  // PRICE (slides on entry in price; stands still in end)
  if (S.words[name].price && box.price) {
    var pe = (name === "price") ? entr(m.move, p) : zero;
    var pr2 = box.price;
    g.group("price", () => {
      g.text(S.words[name].price, pr2.x + pr2.w / 2 + pe.dx, pr2.y + pr2.h / 2 + pe.dy, S.size.price, { fill: S.col.TERRA, bold: true, alpha: pe.al });
    });
  }

  // BUTTON (fades on entry in end)
  if (S.words[name].button && box.button) {
    var be = entr(m.move, p);
    var bb = box.button;
    g.group("button", () => {
      g.rect(bb.x, bb.y, bb.w, bb.h, { fill: S.col.LEAF, r: 20, alpha: be.al });
      g.text(S.words[name].button, bb.x + bb.w / 2, bb.y + bb.h / 2, S.size.button, { fill: S.col.CREAM, bold: true, alpha: be.al });
    });
  }
}
