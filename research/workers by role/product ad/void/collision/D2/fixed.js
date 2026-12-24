globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM:"#F6F1E7", INK:"#1F2A24", TERRA:"#C8643C", LEAF:"#3E8E55", WATER:"#3B86C8" };
S.moments = ["hook","p1","p2","p3","price","end"];   // exact timeline names, also the keys of S.box and S.words

// S.box[moment] has exactly these keys. "pic" is drawn as group pic1 / pic2 / pic3 in p1 / p2 / p3.
S.on = {
  hook:  ["product","headline","sub"],
  p1:    ["product","headline","sub","pic"],
  p2:    ["product","headline","sub","pic"],
  p3:    ["product","headline","sub","pic"],
  price: ["product","price"],                       // no headline: the price itself makes the move
  end:   ["product","headline","price","button"]    // the button (with its words) makes the move
};
// Every box is {x,y,w,h}, x,y = TOP LEFT, and is the RESTING place of everything that group draws.
// All boxes stay inside x 90..990, y 130..1790, at least 50 apart, leaving room for entrances.

// Zones for places (a box lies inside its zone):
S.zone = {
  hook:  { headline:{x:90,y:150,w:900,h:200}, sub:{x:90,y:420,w:900,h:100},  product:{x:90,y:620,w:900,h:1100} },
  point: { headline:{x:90,y:150,w:900,h:120}, sub:{x:90,y:320,w:900,h:90},   pic:{x:90,y:470,w:900,h:600},    product:{x:90,y:1130,w:900,h:640} }, // p1,p2,p3
  price: { product:{x:90,y:200,w:900,h:950},  price:{x:90,y:1240,w:900,h:340} },
  end:   { headline:{x:90,y:150,w:900,h:200}, product:{x:90,y:420,w:900,h:800}, price:{x:90,y:1290,w:900,h:220}, button:{x:190,y:1580,w:700,h:160} }
};

// Art sizes at scale 1. look copies these into S.artBox.{pot,picture1,picture2,picture3}.
S.potSize = { w:400, h:520 };   // whole pot WITH plant: x -200..200, y -520..0; 0,0 = bottom middle of body
S.picSize = { w:750, h:500 };   // each picture: x -375..375, y -250..250, for every k in 0..1
// places: product box keeps w/h = 400/520, h from 400 up. pic box keeps w/h = 750/500.
// motion: product drawn with g.at(box.x+box.w/2, box.y+box.h, box.w/S.potSize.w, ...)
//         picture drawn with g.at(box.x+box.w/2, box.y+box.h/2, box.w/S.picSize.w, ...)

// look: S.art.pot(g, level), level 0..1 = water height; it makes the groups body, rim, window, water, plant
// (not "product"; motion wraps that). picture1..3(g, k) make no groups. Ground is CREAM, so no shape relies on CREAM alone to show.
// picture1 = 30 days passing; picture2 = the water level being read; picture3 = nothing to plug in.
// Any words or numbers inside a picture must be at least 44 high after scaling; better draw none.

S.words = {
  hook:  { headline:"SIPPO",                sub:"Forgot to water again?" },
  p1:    { headline:"30 days of water",     sub:"It waters itself" },
  p2:    { headline:"A window on water",    sub:"See when to refill" },
  p3:    { headline:"No battery, no plug",  sub:"Just fill and go" },
  price: { price:"$24" },
  end:   { headline:"SIPPO", price:"$24", button:"Get yours" }
};
// Text size (places: box h >= size*1.2, box w >= 0.58*size*characters). Text is drawn at the box middle.
S.size = {
  hook:  { headline:170, sub:66 },
  p1:    { headline:78, sub:56 },
  p2:    { headline:78, sub:56 },
  p3:    { headline:78, sub:56 },
  price: { price:280 },
  end:   { headline:150, price:150, button:70 }
};
// Text is INK; price is TERRA; button is a TERRA rounded rect filling its box, with CREAM words.
// motion: entrance offsets are at most 40 px; "pop" grows from 0.8; words are fully shown by 0.4 s and stay until the moment ends.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.TL = [
  {name:"hook",  from:0.0,  to:3.0,  move:"pop"},
  {name:"p1",    from:3.0,  to:6.5,  move:"slide_left"},
  {name:"p2",    from:6.5,  to:10.0, move:"rise"},
  {name:"p3",    from:10.0, to:13.5, move:"slide_right"},
  {name:"price", from:13.5, to:16.0, move:"drop"},
  {name:"end",   from:16.0, to:20.0, move:"fade"}
];

if (typeof draw === 'function') __d["clock"] = draw;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
// places: boxes for every moment and group on screen
// product keeps w/h = 400/520 (w = h * 0.76923)
// pic keeps w/h = 750/500
// Note: the hook headline zone is only 200 high, so its box is 200 high, not the 204 that size 170 would ideally need.

S.box = {
  hook: {
    headline: {x:90,  y:150,  w:900, h:200},
    sub:      {x:90,  y:420,  w:900, h:100},
    product:  {x:193.846, y:620, w:692.308, h:900}
  },
  p1: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  p2: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  p3: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  price: {
    product:  {x:174.615, y:200, w:730.769, h:950},
    price:    {x:90,  y:1240, w:900, h:340}
  },
  end: {
    headline: {x:90,  y:150,  w:900, h:200},
    product:  {x:232.308, y:420, w:615.385, h:800},
    price:    {x:90,  y:1290, w:900, h:220},
    button:   {x:190, y:1580, w:700, h:160}
  }
};

if (typeof draw === 'function') __d["places"] = draw;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
S.art = {
  pot: function (g, level) {
    var L = Math.max(0, Math.min(1, level));
    g.group("body", function () {
      g.rect(-212.5, -380, 425, 380, { fill: S.col.TERRA, r: 30 });
    });
    g.group("rim", function () {
      g.rect(-242.5, -440, 485, 60, { fill: S.col.INK, r: 14 });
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

if (typeof draw === 'function') __d["look"] = draw;
})(); } catch (e) { ROLE_ERRORS["look"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["motion"] = draw;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["motion"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
