globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  { name:'hook',  from:0,    to:3.2,  move:'drop' },
  { name:'p1',    from:3.2,  to:7.2,  move:'slide_left' },
  { name:'p2',    from:7.2,  to:11.2, move:'rise' },
  { name:'p3',    from:11.2, to:14.6, move:'slide_right' },
  { name:'price', from:14.6, to:17,   move:'pop' },
  { name:'end',   from:17,   to:20,   move:'rise' }
];
// Current moment at t (includes from, excludes to; t=20 is end). Use this in every file.
S.moment = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
// The one entrance move: over the first 0.4 s of a moment. Add dx,dy to positions, multiply sizes by k.
// Used by headline (hook,p1,p2,p3), price (moment price), button (moment end). No alpha change needed.
S.enter = t => {
  const m = S.moment(t), p = Math.max(0, Math.min(1, (t - m.from) / 0.4)), q = Math.pow(1 - p, 3);
  return {
    dx: m.move === 'slide_left' ? 60*q : m.move === 'slide_right' ? -60*q : 0,
    dy: m.move === 'rise' ? (m.name === 'end' ? 24 : 45)*q : m.move === 'drop' ? -45*q : 0,
    k: m.move === 'pop' ? 1 - 0.4*q : 1
  };
};
const head = {x:40,y:100,w:1000,h:260}, sub = {x:40,y:390,w:1000,h:120};
const left = {x:80,y:700,w:500,h:750}, right = {x:620,y:700,w:420,h:750};
// Every shape and word stays inside its owner's box at every t, animation included.
S.box = {
  hook:  { headline:head, sub:sub, product:{x:240,y:640,w:600,h:900} },
  p1:    { headline:head, sub:sub, product:left, pic1:right },
  p2:    { headline:head, sub:sub, product:left, pic2:right },
  p3:    { headline:head, sub:sub, product:left, pic3:right },
  price: { product:{x:290,y:180,w:500,h:750}, price:{x:40,y:1080,w:1000,h:440} },
  end:   { headline:head, product:{x:340,y:400,w:400,h:600}, price:{x:40,y:1060,w:1000,h:280}, button:{x:190,y:1420,w:700,h:220} }
};
for (const k in S.box) S.box[k].bg = {x:0,y:0,w:1080,h:1920};
// Product is drawn in local units 400 x 600: g.at(box.x, box.y, box.w/400, ...).
// Plant y 0..300, rim y 290..345, body y 345..600. Body and rim TERRA, plant LEAF, window CREAM with INK edge.
S.product = { w:400, h:600, window:{x:170,y:380,w:60,h:180} };
// Water level 0..1: water fills the window from its bottom, height = window.h * level. pot and pic2 both use this.
S.level = t => {
  const m = S.moment(t);
  if (m.name === 'p1') return 0.95 - 0.7 * Math.max(0, Math.min(1, (t - m.from - 0.4) / 3));
  return m.name === 'p2' ? 0.6 : 0.85;
};
// Words: bold, x = box middle, y = box middle (plus dx,dy). headline and sub in INK.
// headline draws nothing in price; sub draws only in hook, p1, p2, p3, static for the whole moment.
S.words = {
  headline: { hook:'SIPPO', p1:'30 days', p2:'A window', p3:'No battery', end:'SIPPO' },
  headSize: 150,  // end headline is static (no move)
  sub: { hook:'Forgot to water again?', p1:'It waters itself', p2:'It shows the water', p3:'No plug. No wires.' },
  subSize: 68,
  price: '$24',
  priceSize: { price:300, end:200 },  // price in TERRA; static in end
  button: 'Get yours',
  buttonSize: 80  // button rect 640 x 160 TERRA, r 80, centred in its box; words CREAM
};
// Pictures: no words. pic1: 30 day squares (5 x 6) filling one by one during p1.
// pic2: enlarged gauge showing S.level(t), with a marker pointing at the water line.
// pic3: unplugged plug and cord, crossed out. pic2 and pic3 stay inside box "right".

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(t, g) {
  var col = S.col;
  var mom = S.moment(t);
  var boxes = S.box[mom.name] || S.box.hook;
  var pb = boxes.product;
  var scl = pb.w / S.product.w;
  var win = S.product.window;
  var lev = S.level(t);
  var waterH = win.h * Math.max(0, Math.min(1, lev));

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: col.CREAM });
  });

  g.group("product", function () {
    g.at(pb.x, pb.y, scl, function () {
      g.group("body", function () {
        g.rect(60, 345, 280, 255, { fill: col.TERRA, r: 28 });
      });

      g.group("rim", function () {
        g.rect(40, 290, 320, 55, { fill: col.TERRA, r: 14 });
      });

      g.group("window", function () {
        g.rect(win.x - 4, win.y - 4, win.w + 8, win.h + 8, { fill: col.INK, r: 8 });
        g.rect(win.x, win.y, win.w, win.h, { fill: col.CREAM, r: 4 });
      });

      g.group("water", function () {
        if (waterH > 0) {
          g.rect(win.x, win.y + win.h - waterH, win.w, waterH, { fill: col.WATER });
        }
      });

      g.group("plant", function () {
        g.rect(196, 120, 8, 172, { fill: col.LEAF });
        g.ellipse(160, 130, 50, 22, { fill: col.LEAF, turn: -30 });
        g.ellipse(240, 95, 50, 22, { fill: col.LEAF, turn: 30 });
        g.ellipse(190, 40, 35, 18, { fill: col.LEAF, turn: -10 });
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
  // Days fill one by one from 0.4 s to 3.4 s of p1, then all 30 stay on screen until p1 ends.
  // The grid is drawn on every frame of p1 at full opacity, so the picture is on screen the whole moment.
  const p = S.ease(t, m.from + 0.4, m.from + 3.4);
  const count = Math.round(30 * p);
  g.group("pic1", () => {
    for (let i = 0; i < 30; i++) {
      const col = i % 5, row = Math.floor(i / 5);
      const x = 640 + col * 80, y = 760 + row * 80;
      let fill, alpha;
      if (i < count - 1) { fill = S.col.LEAF; alpha = 1; }
      else if (i === count - 1) { fill = S.col.TERRA; alpha = 1; }
      else { fill = S.col.INK; alpha = 0.35; }
      g.rect(x, y, 70, 70, { fill, r: 8, alpha });
    }
  });
}

if (typeof draw === 'function') __d["pic1"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic1"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (!m || m.name !== 'p2') return;

  const L = Math.max(0, Math.min(1, S.level(t)));
  const innerTop = 70, innerH = 500, innerX = 120, innerW = 180;
  const innerBottom = innerTop + innerH;
  const yW = innerBottom - innerH * L;

  g.group("pic2", () => {
    g.at(620, 700, 1, () => {
      // gauge outline (INK edge)
      g.rect(100, 50, 220, 540, {fill: S.col.INK, r: 36});
      // gauge window (CREAM)
      g.rect(innerX, innerTop, innerW, innerH, {fill: S.col.CREAM, r: 16});
      // water from the bottom, height = innerH * level
      g.rect(innerX, yW, innerW, innerH * L, {fill: S.col.WATER});
      // base
      g.rect(90, 600, 240, 40, {fill: S.col.TERRA, r: 12});
      // marker pointing at the water line
      g.poly([[332, yW], [356, yW - 14], [356, yW + 14]], {fill: S.col.INK});
      g.line(356, yW, 400, yW, {stroke: S.col.INK, width: 8});
    });
  });
}

if (typeof draw === 'function') __d["pic2"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic2"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'p3') return;
  const C = S.col;
  const box = S.box.p3.pic3;
  // entrance: slide_right, same move as the p3 headline
  const en = S.enter(t);
  // 0..1 progress of the plug being pulled out of the socket
  const p = S.ease(t, m.from + 0.4, m.from + 2.0);
  // 0..1 progress of the crossing-out mark
  const c = S.ease(t, m.from + 2.0, m.from + 2.4);
  const px = 130 + 170 * p;   // plug body x (local units, box is 0..420 wide)
  const py = 360 + 120 * p;   // plug body y (box is 0..750 high)
  const ex = px + 90, ey = py + 30;   // cord start, kept inside the box

  g.group("pic3", () => {
    g.at(box.x + en.dx, box.y, 1, () => {
      // wall socket plate
      g.rect(60, 200, 300, 300, { fill: C.INK, r: 30 });
      g.rect(120, 260, 26, 90, { fill: C.CREAM, r: 6 });
      g.rect(274, 260, 26, 90, { fill: C.CREAM, r: 6 });
      g.circle(210, 430, 22, { fill: C.CREAM });

      // cord from the plug down to the floor (stays inside x 0..420)
      g.line(ex, ey, ex - 30, ey + 30, { stroke: C.INK, width: 10 });
      g.line(ex - 30, ey + 30, ex - 30, ey + 160, { stroke: C.INK, width: 10 });
      g.line(ex - 30, ey + 160, ex - 70, ey + 200, { stroke: C.INK, width: 10 });

      // plug prongs and body
      g.rect(px - 40, py + 12, 44, 10, { fill: C.INK, r: 3 });
      g.rect(px - 40, py + 38, 44, 10, { fill: C.INK, r: 3 });
      g.rect(px, py, 90, 60, { fill: C.WATER, r: 12 });

      // crossed out mark
      if (c > 0) {
        g.line(90, 260, 330, 500, { stroke: C.TERRA, width: 28, alpha: c });
        g.line(330, 260, 90, 500, { stroke: C.TERRA, width: 28, alpha: c });
      }
    });
  });
}

if (typeof draw === 'function') __d["pic3"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic3"] = e.message; }
try { (() => {
function draw(t, g) {
  const tt = Math.round(t * 1000) / 1000;
  const probe = tt + 0.0005;
  const m = S.TL.find(x => probe >= x.from && probe < x.to) || S.TL[5];
  if (m.name !== 'price' && m.name !== 'end') return;
  const b = S.box[m.name].price;
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;
  g.group("price", () => {
    if (m.name === 'price') {
      const e = S.enter(probe);
      g.text(S.words.price, cx + e.dx, cy + e.dy, S.words.priceSize.price * e.k,
        { fill: S.col.TERRA, bold: true });
    } else {
      g.text(S.words.price, cx, cy, S.words.priceSize.end,
        { fill: S.col.TERRA, bold: true });
    }
  });
}

if (typeof draw === 'function') __d["price"] = draw;
})(); } catch (e) { ROLE_ERRORS["price"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  if (m.name !== 'end') return;
  const e = S.enter(t);
  const b = S.box.end.button;
  const cx = b.x + b.w / 2 + e.dx;
  const cy = b.y + b.h / 2 + e.dy;
  g.group("button", () => {
    g.rect(cx - 320, cy - 80, 640, 160, { fill: S.col.TERRA, r: 80, alpha: 1 });
    g.text(S.words.button, cx, cy, S.words.buttonSize, { fill: S.col.CREAM, bold: true, alpha: 1 });
  });
}

if (typeof draw === 'function') __d["button"] = draw;
})(); } catch (e) { ROLE_ERRORS["button"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const word = S.words.headline[m.name];
  if (!word) return; // price: the headline draws nothing

  // end headline is static (no move); hook, p1, p2, p3 use the moment's entrance move
  const e = m.name === 'end' ? { dx: 0, dy: 0, k: 1 } : S.enter(t);
  const k = Math.max(0.6, Math.min(1, e.k));
  const size = S.words.headSize * k;

  // Centre of the headline box, kept inside the box at every t
  const cx = Math.max(540 - 460, Math.min(540 + 460, 540 + e.dx));
  const cy = Math.max(100 + size / 2, Math.min(360 - size / 2, 230 + e.dy));

  // The word is drawn from the first frame of its moment
  g.group("headline", () => {
    g.text(word, cx, cy, size, { fill: S.col.INK, bold: true });
  });
}

if (typeof draw === 'function') __d["headline"] = draw;
})(); } catch (e) { ROLE_ERRORS["headline"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const txt = S.words.sub[m.name];
  if (!txt) return;
  const b = S.box[m.name].sub;
  g.group("sub", () => {
    g.text(txt, b.x + b.w / 2, b.y + b.h / 2, S.words.subSize, { fill: S.col.INK, bold: true });
  });
}

if (typeof draw === 'function') __d["sub"] = draw;
})(); } catch (e) { ROLE_ERRORS["sub"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
