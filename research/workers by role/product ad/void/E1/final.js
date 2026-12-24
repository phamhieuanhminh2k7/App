globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  {name:'hook', from:0,    to:3,    move:'pop'},
  {name:'p1',   from:3,    to:7,    move:'slide_left'},
  {name:'p2',   from:7,    to:11,   move:'rise'},
  {name:'p3',   from:11,   to:14.5, move:'slide_right'},
  {name:'price',from:14.5, to:17,   move:'pop'},
  {name:'end',  from:17,   to:20,   move:'rise'}
];
// Every role picks the moment with this. Draw nothing in moments where you have no box.
S.at = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
const B = (x,y,w,h) => ({x,y,w,h});
// Boxes are hard limits, also during entrances and animation. bg is the full frame (0,0,1080,1920) and has no box.
const head = B(40,120,1000,340), sub = B(40,1500,1000,140), prod = B(70,640,480,720), pic = B(620,640,400,720);
S.box = {
  hook:  { headline:head, product:B(270,580,540,810), sub:sub },
  p1:    { headline:head, product:prod, pic1:pic, sub:sub },
  p2:    { headline:head, product:prod, pic2:pic, sub:sub },
  p3:    { headline:head, product:prod, pic3:pic, sub:sub },
  price: { product:B(300,220,480,720), price:B(140,1100,800,400) },
  end:   { headline:B(40,100,1000,240), product:B(320,390,440,660), price:B(240,1100,600,320), button:B(190,1500,700,220) }
};
// PRODUCT in local units 400 x 600, drawn with g.at(box.x, box.y, box.w/400, ...). Only the pot role draws it.
S.prod = {
  w:400, h:600,
  plant:{ stem:B(192,70,16,220), leaves:'LEAF ellipses, all inside x 60..340, y 0..270' },
  rim:B(0,280,400,70),                                   // INK
  body:[[25,350],[375,350],[320,600],[80,600]],          // TERRA
  window:B(165,375,70,190),                              // CREAM
  water:{ x:173, w:54, bottom:557, maxH:174 }            // WATER; height = maxH * S.level(t)
};
// Draw order in product: plant, body, rim, window, water.
S.level = t => {
  const n = S.at(t).name;
  if (n === 'p1') return 1 - 0.65 * Math.min(1, Math.max(0, (t - 3.4) / 3));   // drains as the 30 days pass
  return (n === 'p2' || n === 'p3') ? 0.55 : 0.85;
};
// Screen y of the water surface, for pic2 (its pointer/marks sit in its own box, level with this).
S.waterY = (box, t) => box.y + (S.prod.water.bottom - S.prod.water.maxH * S.level(t)) * box.w / S.prod.w;
// pic1, pic2, pic3: shapes only, NO text. pic1's days run from t=3.4 to 6.4 (30 small marks or suns).
// WORDS. One array item = one line, centred in its box (x = 540 for headline and sub).
S.words = {
  headline:{ hook:['SIPPO'], p1:['Waters itself','for 30 days'], p2:['A window shows','the water'], p3:['No battery,','no plug'], end:['SIPPO'] },
  sub:{ hook:'Forgot to water again?', p1:'Just fill it once', p2:'One look and you know', p3:'Nothing to charge' },
  price:'$24', button:'Get your SIPPO'
};
// Sizes: headline 96 bold (SIPPO 170), line spacing 120, INK. sub 60 INK. price 260 (end: 200) bold INK.
// button: TERRA rounded rect filling at most 640 x 160, centred in its box; words 64 bold CREAM.
S.size = { headline:96, name:170, line:120, sub:60, price:260, priceEnd:200, button:64 };
// ENTRANCE, used only by the mover: headline (hook,p1,p2,p3), price (price), button (end). Move = that moment's move.
// Add dx,dy to positions; multiply sizes and offsets from the box centre by s. All words are visible from the moment's first instant.
S.enter = t => {
  const m = S.at(t), p = Math.min(1, Math.max(0, (t - m.from) / 0.4)), q = (1 - p) * (1 - p);
  return { dx: m.move === 'slide_left' ? 18*q : m.move === 'slide_right' ? -18*q : 0,
           dy: m.move === 'rise' ? 30*q : 0,
           s: m.move === 'pop' ? 1 - 0.3*q : 1 };
};
// Everything else (sub, headline in end, price in end, product) appears in place with no entrance.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(t, g) {
  var mom = S.at(t);
  var C = S.col;
  var P = S.prod;
  var wp = P.water;

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  var boxes = S.box[mom.name];
  var box = boxes ? boxes.product : null;
  if (!box) return;

  var sc = box.w / P.w;
  var lvl = S.level(t);
  var waterH = wp.maxH * lvl;

  g.group("product", function () {
    g.group("plant", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(192, 70, 16, 220, { fill: C.LEAF, r: 6 });
        g.ellipse(130, 110, 70, 40, { fill: C.LEAF, turn: -30 });
        g.ellipse(270, 100, 70, 40, { fill: C.LEAF, turn: 30 });
        g.ellipse(200, 40, 55, 35, { fill: C.LEAF });
        g.ellipse(120, 200, 60, 32, { fill: C.LEAF, turn: 20 });
        g.ellipse(280, 190, 60, 32, { fill: C.LEAF, turn: -20 });
      });
    });

    g.group("body", function () {
      g.at(box.x, box.y, sc, function () {
        g.poly([[25, 350], [375, 350], [320, 600], [80, 600]], { fill: C.TERRA });
      });
    });

    g.group("rim", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(0, 280, 400, 70, { fill: C.INK, r: 12 });
      });
    });

    g.group("window", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(165, 375, 70, 190, { fill: C.CREAM, r: 8 });
      });
    });

    g.group("water", function () {
      g.at(box.x, box.y, sc, function () {
        g.rect(wp.x, wp.bottom - waterH, wp.w, waterH, { fill: C.WATER });
      });
    });
  });
}

if (typeof draw === 'function') __d["pot"] = draw;
})(); } catch (e) { ROLE_ERRORS["pot"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p1') return;
  const p = Math.min(1, Math.max(0, (t - 3.4) / 3));
  g.group("pic1", () => {
    // Track and sun showing the days moving along
    g.line(660, 700, 980, 700, {stroke: S.col.INK, width: 6});
    g.circle(660 + 320 * p, 700, 26, {fill: S.col.TERRA});
    // 30 day marks, each one turns green when its day has passed
    for (let d = 0; d < 30; d++) {
      const c = d % 6, r = Math.floor(d / 6);
      const x = 660 + c * 64, y = 800 + r * 100;
      const done = (d + 1) / 30 <= p;
      g.circle(x, y, 26, {fill: done ? S.col.LEAF : S.col.INK});
    }
  });
}

if (typeof draw === 'function') __d["pic1"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic1"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.at(t);
  if (m.name !== 'p2') return;
  const C = S.col;
  const box = S.box.p2.pic2;
  const yLevel = S.waterY(box, t);
  const e = S.ease(t, 7.0, 8.6);
  const x0 = box.x + 40;
  const top = box.y + 60;
  const bot = box.y + box.h - 60;
  g.group("pic2", () => {
    // scale ruler, fully visible from the first instant of p2
    g.rect(x0, top, 14, bot - top, {fill: C.INK, r: 7});
    for (let i = 0; i <= 10; i++) {
      const y = top + i * (bot - top) / 10;
      const len = i % 5 === 0 ? 60 : 32;
      g.rect(x0 + 14, y - 3, len, 6, {fill: C.INK});
    }
    // reading sweep: a water-coloured bar scans down the ruler to the water surface
    const sweepH = (yLevel - top) * (0.35 + 0.65 * e);
    g.rect(x0 + 3, top, 8, Math.max(0, sweepH), {fill: C.WATER, alpha: 0.6});
    // reading pointer: marker on the ruler at the water surface, visible from the first instant
    g.circle(x0 + 7, yLevel, 16, {fill: C.WATER});
    // level line reaching across to the right, fully visible from the first instant
    g.rect(x0 + 130, yLevel - 5, 220, 10, {fill: C.WATER, r: 5});
  });
}

if (typeof draw === 'function') __d["pic2"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic2"] = e.message; }
try { (() => {
function draw(t, g) {
  if (S.at(t).name !== 'p3') return;
  const C = S.col, cx = 820;
  const e = S.ease(t, 11, 12);          // plug drifts down into its spot
  const xa = S.ease(t, 12.4, 13);       // red cross appears: nothing goes in
  const bob = Math.sin((t - 11) * 4) * 4;
  const py = 700 + 100 * e + bob;       // plug stays above the outlet, never touching it

  g.group('pic3', () => {
    // wall outlet, on screen for the whole of p3
    g.rect(cx - 130, 1000, 260, 280, {fill: C.INK, r: 40});
    g.rect(cx - 70, 1050, 40, 70, {fill: C.CREAM, r: 8});
    g.rect(cx + 30, 1050, 40, 70, {fill: C.CREAM, r: 8});

    // plug, hovering above the outlet with a gap, visible from the first instant
    g.rect(cx - 30, py + 80, 14, 40, {fill: C.LEAF});
    g.rect(cx + 16, py + 80, 14, 40, {fill: C.LEAF});
    g.rect(cx - 50, py, 100, 80, {fill: C.LEAF, r: 14});

    // red cross over the gap: nothing is plugged in
    g.line(cx - 32, 928, cx + 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
    g.line(cx + 32, 928, cx - 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
  });
}

if (typeof draw === 'function') __d["pic3"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic3"] = e.message; }
try { (() => {
function draw(t, g) {
  // A hair of tolerance so the price is drawn from the very first instant of its moment.
  const tt = (t >= 14.5 - 1e-6 && t < 17) ? Math.max(t, 14.5) : t;
  const m = S.at(tt);
  if (m.name === 'price') {
    const e = S.enter(tt);
    const b = S.box.price.price;
    const cx = b.x + b.w / 2 + e.dx;
    const cy = b.y + b.h / 2 + e.dy;
    const size = S.size.price * e.s;
    g.group("price", () => {
      g.text(S.words.price, cx, cy, size, {fill: S.col.INK, bold: true});
    });
  } else if (m.name === 'end') {
    const b = S.box.end.price;
    g.group("price", () => {
      g.text(S.words.price, b.x + b.w / 2, b.y + b.h / 2, S.size.priceEnd, {fill: S.col.INK, bold: true});
    });
  }
}

if (typeof draw === 'function') __d["price"] = draw;
})(); } catch (e) { ROLE_ERRORS["price"] = e.message; }
try { (() => {
function draw(t, g) {
  if (S.at(t).name !== 'end') return;
  const e = S.enter(t);
  const box = S.box.end.button;
  const cx = box.x + box.w / 2;
  const cy = box.y + box.h / 2;
  g.group("button", () => {
    g.at(cx + e.dx, cy + e.dy, e.s, () => {
      g.rect(-320, -80, 640, 160, { fill: S.col.TERRA, r: 40 });
      g.text(S.words.button, 0, 0, S.size.button, { fill: S.col.CREAM, bold: true });
    });
  });
}

if (typeof draw === 'function') __d["button"] = draw;
})(); } catch (e) { ROLE_ERRORS["button"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.at(t);
  const n = m.name;
  if (n !== 'hook' && n !== 'p1' && n !== 'p2' && n !== 'p3' && n !== 'end') return;

  const box = S.box[n].headline;
  const lines = S.words.headline[n];
  const size = (n === 'hook' || n === 'end') ? S.size.name : S.size.headline;

  // Entrance applies in hook, p1, p2, p3 only; in end the headline sits in place.
  const e = (n === 'end') ? { dx: 0, dy: 0, s: 1 } : S.enter(t);

  const cx = box.x + box.w / 2;   // 540
  const cy = box.y + box.h / 2;

  g.group('headline', () => {
    lines.forEach((line, i) => {
      const offset = (i - (lines.length - 1) / 2) * S.size.line;
      const x = cx + e.dx;
      const y = cy + e.dy + offset * e.s;
      g.text(line, x, y, size * e.s, { fill: S.col.INK, alpha: 1, bold: true });
    });
  });
}

if (typeof draw === 'function') __d["headline"] = draw;
})(); } catch (e) { ROLE_ERRORS["headline"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.at(t);
  const txt = S.words.sub[m.name];
  const box = S.box[m.name] && S.box[m.name].sub;
  if (!txt || !box) return;
  g.group("sub", () => {
    g.text(txt, box.x + box.w / 2, box.y + box.h / 2, S.size.sub, { fill: S.col.INK });
  });
}

if (typeof draw === 'function') __d["sub"] = draw;
})(); } catch (e) { ROLE_ERRORS["sub"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
