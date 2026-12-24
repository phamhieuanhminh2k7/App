globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  {name:'hook',  from:0,  to:3,  move:'pop'},
  {name:'p1',    from:3,  to:7,  move:'slide_left'},
  {name:'p2',    from:7,  to:11, move:'rise'},
  {name:'p3',    from:11, to:15, move:'slide_right'},
  {name:'price', from:15, to:17, move:'pop'},
  {name:'end',   from:17, to:20, move:'rise'}
];
// Every role: find the moment with from <= t < to (t=20 counts as end); u = t - from. Draw nothing in moments where you have no box.
S.moment = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
// Each owner stays inside S.box[moment][group] at EVERY instant, entrances included. No tweening between moments: switch at the boundary.
const B = (x,y,w,h) => ({x,y,w,h});
const head = B(60,100,960,220), sub = B(60,340,960,100), bg = B(0,0,1080,1920);
S.box = {
  hook:  { bg, headline:head, sub, product:B(290,600,500,750) },
  p1:    { bg, headline:head, sub, product:B(330,500,420,630), pic1:B(90,1200,900,580) },
  p2:    { bg, headline:head, sub, product:B(80,560,600,900), pic2:B(710,560,310,900) },
  p3:    { bg, headline:head, sub, product:B(330,500,420,630), pic3:B(90,1200,900,580) },
  price: { bg, product:B(320,220,440,660), price:B(90,1000,900,500) },
  end:   { bg, headline:head, product:B(330,380,420,630), price:B(90,1080,900,300), button:B(190,1460,700,240) }
};
// PRODUCT (pot only): local 400 x 600 units, drawn with g.at(b.x, b.y, b.w/400, ...). Identical in all moments.
S.prod = {
  w:400, h:600,
  // plant (LEAF): stem and leaves within x 80..320, y 10..250
  rim: B(30,240,340,60),                              // INK, r 14
  body: [[50,300],[350,300],[310,600],[90,600]],      // TERRA
  window: B(170,335,60,220),                          // INK frame, r 12
  glass: B(178,343,44,204)                            // CREAM; water (WATER) fills it from the bottom, height 204*level
};
// Water level 0..1. pot draws it; pic1 and pic2 may read it to stay in step.
S.level = t => {
  const m = S.moment(t), u = t - m.from;
  if (m.name === 'p1') return 1 - 0.8 * Math.min(1, Math.max(0, (u - 0.4) / 3));  // 30 days pass from u=0.4 to u=3.4
  if (m.name === 'p2') return 0.55;
  return 1;
};
// In p2 (product scale 1.5): glass spans screen x 347..413, y 1074.5..1380.5; water surface y = 1380.5 - 306*S.level(t). Product's right edge is x 680.
// WORDS. Headline: x 540, y 210, bold INK, size as given; on screen for the whole moment.
S.headline = {
  hook:{text:'SIPPO', size:160}, p1:{text:'Waters itself for 30 days', size:60},
  p2:{text:'A window shows the water', size:60}, p3:{text:'No battery, no plug', size:76},
  end:{text:'SIPPO', size:160}
};
// Headline move in the first 0.4 s (hook, p1, p2, p3): pop = size grows; slide_left = starts x+60, ends 540; rise = starts y+60; slide_right = starts x-60.
// In end the headline is still (the button makes the move, rising from y+60 within its box). In price the price itself pops.
// Sub: x 540, y 390, size 56, INK, still, whole moment.
S.sub = { hook:'Forgot to water again?', p1:'Fill it once. Relax.', p2:'Know when to refill.', p3:'Nothing to charge.' };
S.price = '$24';      // price: size 300 in price, 220 in end; TERRA bold, centred in its box
S.button = 'Get yours'; // TERRA rounded rect with CREAM bold words, size 76
// PICTURES: flat shapes in the palette, moving through the moment, inside their own box.
// pic1: 30 small day tiles (e.g. 6 x 5) filling one by one, u 0.4..3.4. No changing numbers or text.
// pic2: a pointer/marker and level marks beside the product reading the water surface; any words are still, size >= 44, whole moment.
// pic3: a plug with cord and a battery, each struck through (moving strokes); no words needed.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(t, g) {
  const tt = (typeof t === "number" && isFinite(t)) ? t : 0;
  const mom = S.moment(tt) || S.TL[0];
  const box = (S.box && S.box[mom.name]) || S.box.hook;
  const b = box.product || S.box.hook.product;
  const s = b.w / S.prod.w;
  const level = S.level(tt);

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: S.col.CREAM });
  });

  g.group("product", function () {
    g.at(b.x, b.y, s, function () {
      g.group("plant", function () {
        g.rect(196, 140, 8, 115, { fill: S.col.LEAF });
        g.ellipse(200, 70, 40, 60, { fill: S.col.LEAF });
        g.ellipse(140, 160, 55, 26, { fill: S.col.LEAF, turn: -25 });
        g.ellipse(262, 150, 55, 26, { fill: S.col.LEAF, turn: 25 });
      });

      g.group("body", function () {
        g.poly([[50, 300], [350, 300], [310, 600], [90, 600]], { fill: S.col.TERRA });
      });

      g.group("rim", function () {
        g.rect(30, 240, 340, 60, { fill: S.col.INK, r: 14 });
      });

      g.group("window", function () {
        g.rect(170, 335, 60, 220, { fill: S.col.INK, r: 12 });
        g.rect(178, 343, 44, 204, { fill: S.col.CREAM });
      });

      g.group("water", function () {
        if (level > 0) {
          const h = 204 * level;
          g.rect(178, 547 - h, 44, h, { fill: S.col.WATER });
        }
      });
    });
  });
}

if (typeof draw === 'function') __d["pot"] = draw;
})(); } catch (e) { ROLE_ERRORS["pot"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p1') return;
  const u = t - m.from;
  const cols = 6, tw = 120, th = 90, gx = 30, gy = 30;
  const ox = 105, oy = 1205;
  g.group("pic1", () => {
    g.rect(90, 1200, 900, 580, { fill: S.col.INK, r: 24 });
    for (let k = 0; k < 30; k++) {
      const c = k % cols, r = Math.floor(k / cols);
      const x = ox + c * (tw + gx), y = oy + r * (th + gy);
      const start = 0.4 + k * 0.1;
      const a = Math.min(1, Math.max(0, (u - start) / 0.2));
      g.rect(x, y, tw, th, { fill: S.col.CREAM, r: 14 });
      if (a > 0) {
        const w = tw * a, h = th * a;
        g.rect(x + (tw - w) / 2, y + (th - h) / 2, w, h, { fill: S.col.LEAF, r: 14 * a });
      }
    }
  });
}

if (typeof draw === 'function') __d["pic1"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic1"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p2') return;
  const c = S.col;
  const top = 1074.5, bot = 1380.5;          // glass top and bottom on screen in p2
  const yOf = k => bot - (bot - top) * k;    // height 0..1 -> screen y
  const L = S.level(t);
  const yS = bot - 306 * L;                  // water surface, read by the pointer
  const u = t - m.from;
  const e = S.ease(t, 7, 7.4);               // pointer slides in during the first 0.4 s
  const slide = 60 * (1 - e);                // only moves; always fully visible
  const px = 716 + slide;
  const pulse = 0.5 + 0.5 * Math.sin(2 * Math.PI * u / 1.0);   // keeps moving for the whole of p2
  const bob = 4 * Math.sin(2 * Math.PI * u / 2.0);             // gentle vertical sway of the reading marker

  g.group("pic2", () => {
    // scale spine beside the window, visible from the first instant of p2
    g.line(740, top, 740, bot, {stroke: c.INK, width: 6, alpha: 1});
    for (const k of [0, 0.25, 0.5, 0.75, 1]) {
      const y = yOf(k);
      g.line(740, y, 775, y, {stroke: c.INK, width: 6, alpha: 1});
    }
    // reading line from the pointer across to the right edge of the box
    g.line(px, yS, 1000, yS, {stroke: c.WATER, width: 4, alpha: 1});
    // pulsing ring at the pointer tip, moving for the whole moment
    g.circle(px, yS, 14 + 6 * pulse, {fill: c.WATER, alpha: 0.25 + 0.2 * pulse});
    // pointer that reads the water surface, with a gentle sway
    g.poly([[px, yS + bob], [px + 40, yS - 22 + bob], [px + 40, yS + 22 + bob]],
           {fill: c.WATER, alpha: 1});
  });
}

if (typeof draw === 'function') __d["pic2"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic2"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p3') return;
  const u = t - m.from;
  const a = S.ease(t, m.from, m.from + 0.5);
  const p1 = S.ease(t, m.from + 0.2, m.from + 1.0);
  const p2 = S.ease(t, m.from + 1.2, m.from + 2.0);
  const dx = (1 - a) * -40;
  const bob = Math.sin(u * 2) * 6;
  const strike = (x1, y1, x2, y2, p) => {
    const q = Math.max(0.15, p);
    g.line(x1, y1, x1 + (x2 - x1) * q, y1 + (y2 - y1) * q,
      { stroke: S.col.TERRA, width: 18, alpha: 1 });
  };
  g.group("pic3", () => {
    g.group("plug", () => {
      const px = 220 + dx, py = 1400 + bob;
      g.rect(px, py, 180, 150, { fill: S.col.INK, r: 20, alpha: 1 });
      g.rect(px + 30, py - 70, 20, 80, { fill: S.col.INK, alpha: 1 });
      g.rect(px + 110, py - 70, 20, 80, { fill: S.col.INK, alpha: 1 });
      const cord = [[px + 90, py + 150], [px + 110, py + 200], [px + 70, py + 250], [px + 130, py + 300]];
      for (let i = 0; i < cord.length - 1; i++) {
        g.line(cord[i][0], cord[i][1], cord[i + 1][0], cord[i + 1][1],
          { stroke: S.col.INK, width: 12, alpha: 1 });
      }
    });
    g.group("battery", () => {
      const bx = 620 + (1 - a) * 40, by = 1420 - bob;
      g.rect(bx, by, 200, 120, { fill: S.col.LEAF, r: 16, alpha: 1 });
      g.rect(bx + 200, by + 30, 24, 60, { fill: S.col.LEAF, alpha: 1 });
    });
    g.group("strikes", () => {
      strike(180, 1300, 470, 1600, p1);
      strike(560, 1380, 860, 1580, p2);
    });
  });
}

if (typeof draw === 'function') __d["pic3"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic3"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name === 'price') {
    // The price pops: it is already visible at 120 and grows to 300 over the first 0.4 s, then holds.
    const e = S.ease(t, m.from, m.from + 0.4);
    const size = 120 + (300 - 120) * e;
    g.group("price", () => {
      g.text(S.price, 540, 1250, size, {fill: S.col.TERRA, bold: true, alpha: 1});
    });
  } else if (m.name === 'end') {
    // Still, size 220, centred in its box (x 90..990, y 1080..1380).
    g.group("price", () => {
      g.text(S.price, 540, 1230, 220, {fill: S.col.TERRA, bold: true, alpha: 1});
    });
  }
}

if (typeof draw === 'function') __d["price"] = draw;
})(); } catch (e) { ROLE_ERRORS["price"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const b = S.box.end.button;
  const e = Math.min(1, Math.max(0, S.ease(t, m.from, m.from + 0.5)));
  const top = b.y + 60 * (1 - e);
  g.group("button", () => {
    g.rect(b.x, top, b.w, b.h, {fill: S.col.TERRA, r: 40, alpha: 1});
    g.text(S.button, b.x + b.w / 2, top + b.h / 2, 76, {fill: S.col.CREAM, bold: true, alpha: 1});
  });
}

if (typeof draw === 'function') __d["button"] = draw;
})(); } catch (e) { ROLE_ERRORS["button"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const H = S.headline[m.name];
  if (!H) return;
  const k = S.ease(t, m.from, m.from + 0.4);
  let x = 540, y = 210, size = H.size;
  if (m.name === 'hook') {
    // SIPPO is already on screen at full legibility from the first frame (size 96, well above 44), then grows to full size in the first 0.4 s
    size = 96 + (H.size - 96) * k;
  } else if (m.name === 'p1') {
    // starts left of centre and slides to 540; start offset kept at 45 so the 870-wide line stays inside the box
    x = 540 + 45 * (1 - k);
  } else if (m.name === 'p2') {
    y = 210 + 60 * (1 - k);
  } else if (m.name === 'p3') {
    x = 540 - 60 * (1 - k);
  }
  g.group("headline", () => {
    g.text(H.text, x, y, size, { fill: S.col.INK, bold: true });
  });
}

if (typeof draw === 'function') __d["headline"] = draw;
})(); } catch (e) { ROLE_ERRORS["headline"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const txt = S.sub[m.name];
  if (!txt || !S.box[m.name] || !S.box[m.name].sub) return;
  g.group("sub", () => {
    g.text(txt, 540, 390, 56, {fill: S.col.INK});
  });
}

if (typeof draw === 'function') __d["sub"] = draw;
})(); } catch (e) { ROLE_ERRORS["sub"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
