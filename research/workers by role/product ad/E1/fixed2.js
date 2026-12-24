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
  const m = S.at(t);
  const box = S.box[m.name].product;
  const base = box.w / S.prod.w;
  const big = (m.name === 'p1' || m.name === 'p2' || m.name === 'p3') ? 1.4 : 1;
  const s = base * big;
  let ox = box.x, oy = box.y;
  if (big > 1) {
    // same bottom line as before, pot moved to stay inside the frame
    ox = 40;
    oy = box.y + S.prod.h * base - S.prod.h * s;
  }
  const C = S.col;
  const lvl = S.level(t);
  const wp = S.prod.water;
  const wh = wp.maxH * lvl;

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", () => {
    g.at(ox, oy, s, () => {
      g.group("plant", () => {
        g.rect(192, 70, 16, 220, { fill: C.LEAF, r: 6 });
        g.ellipse(130, 110, 70, 40, { fill: C.LEAF, turn: -30 });
        g.ellipse(270, 100, 70, 40, { fill: C.LEAF, turn: 30 });
        g.ellipse(200, 40, 55, 35, { fill: C.LEAF });
        g.ellipse(120, 200, 60, 32, { fill: C.LEAF, turn: 20 });
        g.ellipse(280, 190, 60, 32, { fill: C.LEAF, turn: -20 });
      });

      g.group("body", () => {
        g.poly([[25, 350], [375, 350], [320, 600], [80, 600]], { fill: C.TERRA });
      });

      g.group("rim", () => {
        g.rect(0, 280, 400, 70, { fill: C.INK, r: 12 });
      });

      g.group("window", () => {
        g.rect(165, 375, 70, 190, { fill: C.CREAM, r: 8 });
      });

      g.group("water", () => {
        g.rect(wp.x, wp.bottom - wh, wp.w, wh, { fill: C.WATER });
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
    g.line(760, 700, 1000, 700, {stroke: S.col.INK, width: 4, alpha: 0.3});
    g.circle(760 + 240 * p, 700, 26, {fill: S.col.TERRA});
    // 30 day marks, each one turns green when its day has passed
    for (let d = 0; d < 30; d++) {
      const c = d % 6, r = Math.floor(d / 6);
      const x = 760 + c * 50, y = 800 + r * 100;
      const done = (d + 1) / 30 <= p;
      g.circle(x, y, 22, done ? {fill: S.col.LEAF} : {fill: S.col.INK, alpha: 0.15});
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
  const e = S.ease(t, 7.2, 8.6);
  const x0 = box.x + 130;
  const top = box.y + 60;
  const bot = box.y + box.h - 60;
  g.group("pic2", () => {
    // scale ruler
    g.rect(x0, top, 14, bot - top, {fill: C.INK, r: 7, alpha: e});
    for (let i = 0; i <= 10; i++) {
      const y = top + i * (bot - top) / 10;
      const len = i % 5 === 0 ? 60 : 32;
      g.rect(x0 + 14, y - 3, len, 6, {fill: C.INK, alpha: e});
    }
    // reading pointer: marker on the ruler at the water surface
    g.circle(x0 + 7, yLevel, 16, {fill: C.WATER, alpha: e});
    // level line reaching across to the right, growing in (kept inside the box)
    g.rect(x0 + 110, yLevel - 5, 140 * e, 10, {fill: C.WATER, r: 5, alpha: e});
  });
}

if (typeof draw === 'function') __d["pic2"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic2"] = e.message; }
try { (() => {
function draw(t, g) {
  if (S.at(t).name !== 'p3') return;
  const C = S.col, cx = 820;
  const e = S.ease(t, 11, 12);          // plug drifts down into its spot
  const a = S.ease(t, 11, 11.4);        // picture fades in
  const xa = S.ease(t, 12.4, 13);       // red cross appears: nothing goes in
  const bob = Math.sin((t - 11) * 4) * 4 * e;
  const py = 700 + 100 * e + bob;       // plug stays above the outlet, never touching it

  g.group('pic3', () => {
    // wall outlet
    g.rect(cx - 130, 1000, 260, 280, {fill: C.INK, r: 40, alpha: a});
    g.rect(cx - 70, 1050, 40, 70, {fill: C.CREAM, r: 8, alpha: a});
    g.rect(cx + 30, 1050, 40, 70, {fill: C.CREAM, r: 8, alpha: a});

    // plug, hovering above the outlet with a gap
    g.rect(cx - 30, py + 80, 14, 40, {fill: C.LEAF, alpha: a});
    g.rect(cx + 16, py + 80, 14, 40, {fill: C.LEAF, alpha: a});
    g.rect(cx - 50, py, 100, 80, {fill: C.LEAF, r: 14, alpha: a});

    // red cross over the gap: nothing is plugged in
    g.line(cx - 32, 928, cx + 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
    g.line(cx + 32, 928, cx - 32, 992, {stroke: C.TERRA, width: 12, alpha: xa});
  });
}

if (typeof draw === 'function') __d["pic3"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic3"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.at(t);
  if (m.name === 'price') {
    const e = S.enter(t);
    const b = S.box.price.price;
    const cx = b.x + b.w / 2 + e.dx;
    const cy = b.y + b.h / 2 + e.dy;
    g.group("price", () => {
      g.text(S.words.price, cx, cy, S.size.price * e.s, {fill: S.col.INK, bold: true});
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
  const cx = 540, cy = 1610;
  g.group("button", () => {
    g.at(cx + e.dx, cy + e.dy, e.s, () => {
      g.rect(-320, -80, 640, 160, { fill: S.col.TERRA, r: 40 });
      g.text('Get your SIPPO', 0, 0, S.size.button, { fill: S.col.CREAM, bold: true });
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

  // The headline's entrance applies in hook, p1, p2, p3 only; in end it sits in place.
  const e = (n === 'end') ? { dx: 0, dy: 0, s: 1 } : S.enter(t);

  const cx = box.x + box.w / 2;   // 540

  // Two-line headlines sit higher so the lower line clears the product (top at y 360),
  // including the 30 px rise at the start of the entrance.
  // Single lines keep their original height.
  let cy;
  if (n === 'end') {
    cy = box.y + box.h / 2;
  } else if (lines.length > 1) {
    cy = 200;
  } else {
    cy = 240;
  }

  g.group('headline', () => {
    lines.forEach((line, i) => {
      const offset = (i - (lines.length - 1) / 2) * S.size.line;
      const x = cx + e.dx;
      const y = cy + e.dy + offset * e.s;
      g.text(line, x, y, size * e.s, { fill: S.col.INK, bold: true });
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
