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

if (typeof draw === 'function') __d["look"] = draw;
})(); } catch (e) { ROLE_ERRORS["look"] = e.message; }
try { (() => {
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

if (typeof draw === 'function') __d["motion"] = draw;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["motion"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
