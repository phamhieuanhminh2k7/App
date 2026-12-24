function draw(t, g) {
  var m = S.now(t) || S.TL[S.TL.length - 1];
  if (!m) return;

  var name = m.name;
  var box = S.box[name];
  var words = S.words[name];
  var on = S.on[name];
  var INK = S.col.INK;
  var TERRA = S.col.TERRA;
  var CREAM = S.col.CREAM;

  var span = m.to - m.from;
  if (span <= 0) span = 1;

  // entrance progress 0..1 over the first S.moveDur seconds of the moment
  var easeRaw = (t - m.from) / S.moveDur;
  var e = Math.max(0, Math.min(1, easeRaw));
  e = e * e * (3 - 2 * e);

  // progress through the moment 0..1
  var k = Math.max(0, Math.min(1, (t - m.from) / span));

  // move transform; pop grows from 0.8 up to 1.0
  var tr = function (move, p) {
    var dd = (1 - p) * S.moveDist;
    if (move === "rise")        return { dx: 0,  dy: dd,  sc: 1, al: 1 };
    if (move === "drop")        return { dx: 0,  dy: -dd, sc: 1, al: 1 };
    if (move === "slide_left")  return { dx: dd, dy: 0,   sc: 1, al: 1 };
    if (move === "slide_right") return { dx: -dd, dy: 0,  sc: 1, al: 1 };
    if (move === "pop")         return { dx: 0,  dy: 0,   sc: 0.8 + 0.2 * p, al: 1 };
    if (move === "fade")        return { dx: 0,  dy: 0,   sc: 1, al: 0.1 + 0.9 * p };
    return { dx: 0, dy: 0, sc: 1, al: 1 };
  };
  var T = tr(m.move, e);

  // product only moves by position for the position moves; otherwise static full size
  var positionMove =
    m.move === "rise" || m.move === "drop" ||
    m.move === "slide_left" || m.move === "slide_right";
  var pT = positionMove ? T : { dx: 0, dy: 0, sc: 1, al: 1 };

  // product
  var pb = box.product;
  var sPot = Math.min(pb.w / S.artBox.pot.w, pb.h / S.artBox.pot.h);
  var level;
  if (name === "p1") level = 0.9 - 0.6 * k;
  else if (name === "p2" || name === "p3") level = 0.3;
  else level = 0.9;

  g.group("product", function () {
    g.at(pb.x + pb.w / 2 + pT.dx, pb.y + pb.h + pT.dy, sPot, function () {
      S.art.pot(g, level);
    });
  });

  // headline
  if (on.indexOf("headline") >= 0) {
    var hb = box.headline;
    var hsize = (name === "hook" || name === "end") ? S.size.name : S.size.headline;
    g.group("headline", function () {
      g.at(hb.x + hb.w / 2 + T.dx, hb.y + hb.h / 2 + T.dy, T.sc, function () {
        g.text(words.headline, 0, 0, hsize, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // sub line
  if (on.indexOf("sub") >= 0) {
    var sb = box.sub;
    g.group("sub", function () {
      g.at(sb.x + sb.w / 2 + T.dx, sb.y + sb.h / 2 + T.dy, 1, function () {
        g.text(words.sub, 0, 0, S.size.sub, { fill: INK, alpha: T.al });
      });
    });
  }

  // moving picture for p1, p2, p3 (static position, the picture itself moves)
  if (on.indexOf("pic") >= 0) {
    var n = name === "p1" ? 1 : (name === "p2" ? 2 : 3);
    var picFn = S.art["picture" + n];
    var picBox = S.artBox["picture" + n];
    var pib = box.pic;
    var sPic = Math.min(pib.w / picBox.w, pib.h / picBox.h);
    g.group("pic" + n, function () {
      g.at(pib.x + pib.w / 2, pib.y + pib.h / 2, sPic, function () {
        picFn(g, k);
      });
    });
  }

  // price
  if (on.indexOf("price") >= 0) {
    var prb = box.price;
    var psize = name === "end" ? S.size.endPrice : S.size.price;
    g.group("price", function () {
      g.at(prb.x + prb.w / 2 + T.dx, prb.y + prb.h / 2 + T.dy, T.sc, function () {
        g.text(words.price, 0, 0, psize, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // button (end only)
  if (on.indexOf("button") >= 0) {
    var bb = box.button;
    g.group("button", function () {
      g.rect(bb.x + T.dx, bb.y + T.dy, bb.w, bb.h, { fill: TERRA, r: 28, alpha: T.al });
      g.text(words.button, bb.x + bb.w / 2 + T.dx, bb.y + bb.h / 2 + T.dy, S.size.button, {
        fill: CREAM, alpha: T.al, bold: true
      });
    });
  }
}
