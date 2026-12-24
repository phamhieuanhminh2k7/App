globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
// SIPPO shared sheet. Screen is 1080x1920, x right, y down. Every box is {x, y, w, h} with x,y = TOP LEFT.
S.col = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };
S.moments = ["hook", "p1", "p2", "p3", "price", "end"]; // names only; the clock role sets S.TL = [{name, from, to, move}]

// PLACES: S.box[moment][key]. Exactly these keys per moment, no others. The key "pic" is drawn as group pic1 (p1), pic2 (p2), pic3 (p3).
S.onScreen = {
  hook:  ["product", "headline", "sub"],
  p1:    ["product", "headline", "sub", "pic"],
  p2:    ["product", "headline", "sub", "pic"],
  p3:    ["product", "headline", "sub", "pic"],
  price: ["product", "price"],
  end:   ["product", "headline", "price", "button"]
};
S.area = { x1: 130, y1: 170, x2: 950, y2: 1750 }; // every box stays wholly inside (leaves room for entrances)
S.gap = 90; // least empty space between any two boxes of one moment
S.minBox = { // least box sizes
  product: { w: 400, h: 560 }, headline: { w: 820, h: 110 }, sub: { w: 720, h: 80 },
  pic: { w: 600, h: 440 }, price: { w: 440, h: 250 }, button: { w: 600, h: 150 }
};
// In "end" the headline is the big name SIPPO: its box there (and in hook) is at least 170 high.

// LOOK: S.art and S.artBox = { pot:{w,h}, picture1:{w,h}, picture2:{w,h}, picture3:{w,h} }
S.potSize = { w: 400, h: 560 }; // artBox.pot. At scale 1 ALL of the pot (plant too) lies in x -200..200, y -560..0
S.picSize = { w: 600, h: 440 }; // artBox.picture1..3. ALL drawing lies in x -300..300, y -220..220, at every k
// pot(g, level): level 0..1. It makes the groups body, rim, window, water, plant, but NOT the outer "product" group.
// picture1..3(g, k): no outer pic group. No words or digits in any art. Art never draws outside its size.
// picture1 = 30 days passing; picture2 = the level in a window being read; picture3 = no plug and no battery needed.

// MOTION: fit art into its box: s = Math.min(box.w / artBox.w, box.h / artBox.h)
//   product: g.at(box.x + box.w/2, box.y + box.h, s, ...)   (bottom middle)
//   picture: g.at(box.x + box.w/2, box.y + box.h/2, s, ...) (middle)
//   words and price: centred on the box middle. Button: a rounded rect filling its box, label in its middle.
S.words = {
  hook:  { headline: "SIPPO", sub: "Plant dying again?" },
  p1:    { headline: "Water for 30 days", sub: "It waters itself" },
  p2:    { headline: "A window for water", sub: "See when to refill" },
  p3:    { headline: "No battery, no plug", sub: "Nothing to charge" },
  price: { price: "$24" },
  end:   { headline: "SIPPO", price: "$24", button: "Get your SIPPO" }
};
S.size = { name: 150, headline: 72, sub: 52, price: 220, button: 56 }; // name = the SIPPO headline
// Colours: ground CREAM; words INK; price TERRA; button fill LEAF with CREAM label.

// ENTRANCE: only ONE thing makes the moment's move: the headline; in "price" the price; in "end" the button.
// It moves during the first 0.4 s of the moment. Everything else stands still in place from the moment's start.
S.enter = { dur: 0.4, dist: 80, popFrom: 0.8 };
// rise: starts dist BELOW; drop: dist ABOVE; slide_left: dist to the RIGHT; slide_right: dist to the LEFT;
// pop: scale popFrom -> 1, no overshoot; fade: alpha 0 -> 1, no movement. Nothing else changes size or place on entry.
// Things of one moment are drawn only while that moment runs (the last moment includes t = 20).

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop" },
  { name: "p1",    from: 3.0,  to: 6.5,  move: "rise" },
  { name: "p2",    from: 6.5,  to: 10.0, move: "slide_left" },
  { name: "p3",    from: 10.0, to: 13.5, move: "drop" },
  { name: "price", from: 13.5, to: 16.5, move: "slide_right" },
  { name: "end",   from: 16.5, to: 20.0, move: "fade" }
];

if (typeof draw === 'function') __d["clock"] = draw;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
S.box = {
  hook: {
    headline: { x: 130, y: 180, w: 820, h: 180 },
    sub: { x: 180, y: 450, w: 720, h: 80 },
    product: { x: 260, y: 620, w: 560, h: 784 }
  },
  p1: {
    headline: { x: 130, y: 230, w: 820, h: 110 },
    sub: { x: 180, y: 430, w: 720, h: 80 },
    pic: { x: 240, y: 600, w: 600, h: 440 },
    product: { x: 260, y: 906, w: 560, h: 784 }
  },
  p2: {
    headline: { x: 130, y: 230, w: 820, h: 110 },
    sub: { x: 180, y: 430, w: 720, h: 80 },
    pic: { x: 240, y: 600, w: 600, h: 440 },
    product: { x: 260, y: 906, w: 560, h: 784 }
  },
  p3: {
    headline: { x: 130, y: 230, w: 820, h: 110 },
    sub: { x: 180, y: 430, w: 720, h: 80 },
    pic: { x: 240, y: 600, w: 600, h: 440 },
    product: { x: 260, y: 906, w: 560, h: 784 }
  },
  price: {
    product: { x: 340, y: 510, w: 400, h: 560 },
    price: { x: 320, y: 1160, w: 440, h: 250 }
  },
  end: {
    headline: { x: 130, y: 200, w: 820, h: 180 },
    product: { x: 340, y: 470, w: 400, h: 560 },
    price: { x: 320, y: 1120, w: 440, h: 250 },
    button: { x: 240, y: 1460, w: 600, h: 150 }
  }
};

if (typeof draw === 'function') __d["places"] = draw;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["look"] = draw;
})(); } catch (e) { ROLE_ERRORS["look"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["motion"] = draw;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["motion"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
