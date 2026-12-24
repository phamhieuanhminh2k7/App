globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };
S.frame = { w: 1080, h: 1920 };

// All S.box rects (x,y = top left) stay inside this. The margin left to the frame limits is room for entrances.
S.safe = { x: 140, y: 180, w: 800, h: 1560 };   // x 140..940, y 180..1740
S.gap = 100;          // minimum vertical space between two boxes of the same moment
S.moveDist = 80;      // largest entrance offset in px (rise/drop/slide); pop never overshoots 1.0
S.moveDur = 0.4;      // every entrance starts at the moment's "from" and lasts this long

S.moments = ["hook", "p1", "p2", "p3", "price", "end"];   // S.TL names, in this order
// Exactly these keys exist in S.box[moment]; nothing else is on screen in that moment. Moments hard cut, [from, to).
S.on = {
  hook:  ["headline", "sub", "product"],
  p1:    ["headline", "sub", "pic", "product"],     // "pic" is drawn as group pic1
  p2:    ["headline", "sub", "pic", "product"],     // pic2
  p3:    ["headline", "sub", "pic", "product"],     // pic3
  price: ["price", "product"],
  end:   ["headline", "price", "button", "product"]
};
// Top to bottom. hook/p1-p3: headline, sub, pic, product. price: price, product. end: headline, product, price, button.

// Words. size = font size; each line's box must be at least 0.6*size*characters wide and 1.2*size high.
S.words = {
  hook:  { headline: "SIPPO", sub: "Forgot to water again?" },
  p1:    { headline: "Waters itself 30 days", sub: "Fill it once." },
  p2:    { headline: "See it in the window", sub: "Know when to refill." },
  p3:    { headline: "No battery, no plug", sub: "Nothing to charge." },
  price: { price: "$24" },
  end:   { headline: "SIPPO", price: "$24", button: "Get yours" }
};
S.size = { name: 140, headline: 62, sub: 50, price: 220, endPrice: 140, button: 64 };  // "name" = the SIPPO headlines
// Clock: each moment should last at least 3 s, except price (at least 2 s).

// Product box: h at least 500 in every moment. Picture box: about 600 x 420.
S.productMin = { w: 360, h: 500 };
S.picSize = { w: 600, h: 420 };

// Look sets S.artBox = { pot:{w,h}, picture1:{w,h}, picture2:{w,h}, picture3:{w,h} }, unscaled, covering everything drawn at any level/k.
// pot(g, level): level 0..1 is the water level; 0,0 = bottom middle, nothing drawn below y=0 or outside +-w/2.
// pictureN(g, k): centred on 0,0, stays inside +-w/2, +-h/2; no text, no pot group names.
// Art functions draw no outer "product"/"picN" group; motion wraps them.
// Motion fits art into its box: s = Math.min(box.w / artBox.w, box.h / artBox.h).
//   pot: g.at(box.x + box.w/2, box.y + box.h, s, ...)   picture: g.at(box.x + box.w/2, box.y + box.h/2, s, ...)
// Text is centred in its box. The button is a rounded rect filling its box (TERRA) with CREAM words.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop" },
  { name: "p1",    from: 3.0,  to: 6.5,  move: "rise" },
  { name: "p2",    from: 6.5,  to: 10.0, move: "slide_left" },
  { name: "p3",    from: 10.0, to: 13.5, move: "drop" },
  { name: "price", from: 13.5, to: 16.0, move: "slide_right" },
  { name: "end",   from: 16.0, to: 20.0, move: "fade" }
];

if (typeof draw === 'function') __d["clock"] = draw;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
S.box = {
  hook: {
    headline: { x: 140, y: 300, w: 800, h: 180 },
    sub:      { x: 140, y: 580, w: 800, h: 70 },
    product:  { x: 340, y: 800, w: 400, h: 560 }
  },
  p1: {
    headline: { x: 140, y: 260, w: 800, h: 100 },
    sub:      { x: 140, y: 460, w: 800, h: 70 },
    pic:      { x: 240, y: 630, w: 600, h: 420 },
    product:  { x: 340, y: 1150, w: 400, h: 560 }
  },
  p2: {
    headline: { x: 140, y: 260, w: 800, h: 100 },
    sub:      { x: 140, y: 460, w: 800, h: 70 },
    pic:      { x: 240, y: 630, w: 600, h: 420 },
    product:  { x: 340, y: 1150, w: 400, h: 560 }
  },
  p3: {
    headline: { x: 140, y: 260, w: 800, h: 100 },
    sub:      { x: 140, y: 460, w: 800, h: 70 },
    pic:      { x: 240, y: 630, w: 600, h: 420 },
    product:  { x: 340, y: 1150, w: 400, h: 560 }
  },
  price: {
    price:    { x: 140, y: 300, w: 800, h: 300 },
    product:  { x: 340, y: 700, w: 400, h: 560 }
  },
  end: {
    headline: { x: 140, y: 220, w: 800, h: 180 },
    product:  { x: 340, y: 500, w: 400, h: 560 },
    price:    { x: 140, y: 1160, w: 800, h: 180 },
    button:   { x: 290, y: 1440, w: 500, h: 130 }
  }
};

if (typeof draw === 'function') __d["places"] = draw;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
S.art = {
  pot(g, level) {
    const L = Math.max(0, Math.min(1, level));
    const wh = L * 100;

    g.group("body", () => {
      g.rect(-100, -240, 200, 240, { fill: "#C8643C", r: 24 });
    });

    g.group("rim", () => {
      g.rect(-120, -276, 240, 36, { fill: "#1F2A24", r: 12 });
    });

    g.group("window", () => {
      g.rect(-34, -200, 68, 112, { fill: "#1F2A24", r: 10 });
      g.rect(-28, -194, 56, 100, { fill: "#F6F1E7", r: 6 });
    });

    g.group("water", () => {
      if (wh > 0) {
        g.rect(-28, -94 - wh, 56, wh, { fill: "#3B86C8" });
      }
    });

    g.group("plant", () => {
      g.line(0, -276, 0, -350, { stroke: "#3E8E55", width: 10 });
      g.ellipse(-34, -326, 36, 18, { fill: "#3E8E55", turn: -30 });
      g.ellipse(34, -352, 36, 18, { fill: "#3E8E55", turn: 30 });
    });
  },

  picture1(g, k) {
    const K = Math.max(0, Math.min(1, k));
    const n = Math.floor(K * 30);
    for (let i = 0; i < 30; i++) {
      const col = i % 6;
      const row = Math.floor(i / 6);
      const x = -227 + col * 78;
      const y = -188 + row * 78;
      if (i < n) {
        g.rect(x, y, 64, 64, { fill: "#3E8E55", r: 8 });
      } else {
        g.rect(x, y, 64, 64, { fill: "#1F2A24", r: 8, alpha: 0.15 });
      }
    }
  },

  picture2(g, k) {
    const K = Math.max(0, Math.min(1, k));
    const level = 0.9 - 0.6 * K;
    const H = level * 320;
    const py = 160 - H;

    g.rect(-70, -170, 140, 340, { fill: "#1F2A24", r: 20 });
    if (H > 0) {
      g.rect(-60, 160 - H, 120, H, { fill: "#3B86C8" });
    }
    [-160, -53, 53, 160].forEach((ty) => {
      g.line(62, ty, 68, ty, { stroke: "#F6F1E7", width: 3 });
    });
    g.poly([[84, py - 12], [112, py], [84, py + 12]], { fill: "#C8643C" });
  },

  picture3(g, k) {
    const K = Math.max(0, Math.min(1, k));

    // battery
    g.rect(-260, -60, 200, 120, { fill: "#1F2A24", r: 16 });
    g.rect(-60, -40, 20, 80, { fill: "#1F2A24" });

    // plug
    g.rect(120, -60, 120, 120, { fill: "#3E8E55", r: 20 });
    g.rect(150, -110, 14, 50, { fill: "#1F2A24" });
    g.rect(186, -110, 14, 50, { fill: "#1F2A24" });

    // loose cord ending in the open air
    g.line(180, 60, 180, 150, { stroke: "#1F2A24", width: 12, alpha: 0.6 });

    // cross over the battery, growing with k
    g.line(-250, -50, -70, 50, { stroke: "#C8643C", width: 16, alpha: K });
    g.line(-70, -50, -250, 50, { stroke: "#C8643C", width: 16, alpha: K });
  }
};

S.artBox = {
  pot: { w: 240, h: 420 },
  picture1: { w: 600, h: 420 },
  picture2: { w: 600, h: 420 },
  picture3: { w: 600, h: 420 }
};

if (typeof draw === 'function') __d["look"] = draw;
})(); } catch (e) { ROLE_ERRORS["look"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["motion"] = draw;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["motion"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
