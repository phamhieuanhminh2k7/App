globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
// SHARED SHEET: every box is {x,y,w,h} top-left. Boxes in one moment never overlap.
S.col = {CREAM:"#F6F1E7", INK:"#1F2A24", TERRA:"#C8643C", LEAF:"#3E8E55", WATER:"#3B86C8"};
S.area = {x0:40, x1:1040, y0:80, y1:1840};
S.product = {w:440, h:550}; // ratio 0.8, same in every moment (plant included in h)
S.size = {headline:64, sub:48, price:160, name:120, button:56}; // all words >= 44 high

// Timeline: 0.0 to 20.0, no gap, no overlap. Neighbours never share a move.
S.TL = [
  {name:"hook",  from:0,    to:3,    move:"pop"},
  {name:"p1",    from:3,    to:6.5,  move:"rise"},
  {name:"p2",    from:6.5,  to:10,   move:"slide_left"},
  {name:"p3",    from:10,   to:13.5, move:"drop"},
  {name:"price", from:13.5, to:16.5, move:"slide_right"},
  {name:"end",   from:16.5, to:20,   move:"fade"}
];

// Words (price is always $24, name always SIPPO, no other price numbers)
S.words = {
  hook:  {headline:"Forget to water?", sub:"SIPPO"},
  p1:    {headline:"waters itself for 30 days", sub:"Water is stored in the pot."},
  p2:    {headline:"a window shows the water", sub:"Read the level through the window."},
  p3:    {headline:"no battery, no plug", sub:"Nothing to charge or plug in."},
  price: {price:"$24"},
  end:   {headline:"SIPPO", price:"$24", button:"Buy now"}
};

// Boxes per moment. Only groups on screen in that moment are listed.
// Product (incl. body, rim, window, water, plant) lives inside its product box.
S.box = {
  hook: {
    product:  {x:320, y:260, w:440, h:550},
    headline: {x:60,  y:860, w:960, h:110},
    sub:      {x:340, y:1000, w:400, h:80}
  },
  p1: {
    product:  {x:60,  y:200, w:440, h:550},
    pic1:     {x:540, y:200, w:480, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80}
  },
  p2: {
    product:  {x:580, y:200, w:440, h:550},
    pic2:     {x:60,  y:200, w:480, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80}
  },
  p3: {
    product:  {x:320, y:200, w:440, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80},
    pic3:     {x:240, y:1060, w:600, h:500}
  },
  price: {
    product:  {x:60,  y:300, w:440, h:550},
    price:    {x:540, y:600, w:480, h:200}
  },
  end: {
    product:  {x:320, y:220, w:440, h:550},
    headline: {x:60,  y:800, w:960, h:130},
    price:    {x:340, y:960, w:400, h:200},
    button:   {x:280, y:1220, w:520, h:130}
  }
};

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
function draw(t, g) {
  const C = S.col;
  const m = S.now(t);
  const B = S.box[m.name].product;

  // Water level: the only thing that changes inside the pot.
  let L;
  if (m.name === "hook") L = 0.8;
  else if (m.name === "p1") L = 0.8 - 0.55 * S.ease(t, m.from, m.to);
  else if (m.name === "p2") L = 0.25;
  else L = 0.6;
  L = Math.min(1, Math.max(0, L));

  // Size: always 1, so the whole product (bounds local x 36..404, y 14..530)
  // fits inside its box of the sheet (440 x 550) in every moment.
  const K = 1;

  // Entrance: the move of this moment, done in its first 0.4 s.
  const p = S.ease(t, m.from, m.from + 0.4);
  let e = 1, dx = 0, dy = 0, A = 1;
  switch (m.move) {
    case "pop":         e = 0.7 + 0.3 * p; break;
    case "rise":        dy = (1 - p) * 120; break;
    case "slide_left":  dx = (1 - p) * 20; e = 0.85 + 0.15 * p; break;
    case "drop":        dy = -(1 - p) * 120; break;
    case "slide_right": dx = -(1 - p) * 20; e = 0.85 + 0.15 * p; break;
    case "fade":        A = 0.25 + 0.75 * p; break;
  }
  const s = K * e;

  // Centre the local bounds (x centre 220, y centre 272) on the centre of the
  // product box (x +220, y +275), then keep the whole product inside the frame.
  const ox = Math.min(Math.max(B.x + 220 - 220 * s + dx, 40 - 36 * s), 1040 - 404 * s);
  const oy = Math.min(Math.max(B.y + 275 - 272 * s + dy, 80 - 14 * s), 1840 - 530 * s);

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  g.group("product", () => {
    g.at(ox, oy, s, () => {
      g.group("plant", () => {
        g.rect(214, 60, 12, 110, { fill: C.LEAF, alpha: A });
        g.ellipse(166, 72, 62, 30, { fill: C.LEAF, alpha: A, turn: -25 });
        g.ellipse(274, 52, 62, 30, { fill: C.LEAF, alpha: A, turn: 25 });
      });

      g.group("body", () => {
        g.rect(50, 190, 340, 340, { fill: C.TERRA, r: 30, alpha: A });
      });

      g.group("rim", () => {
        g.rect(36, 160, 368, 40, { fill: C.INK, r: 14, alpha: A });
      });

      g.group("window", () => {
        g.rect(170, 250, 100, 230, { fill: C.INK, r: 16, alpha: A });
        g.rect(180, 260, 80, 210, { fill: C.CREAM, r: 8, alpha: A });
      });

      g.group("water", () => {
        const h = L * 200;
        if (h > 0) {
          g.rect(180, 460 - h, 80, h, { fill: C.WATER, r: Math.min(8, h / 2), alpha: A });
        }
      });
    });
  });
}

if (typeof draw === 'function') __d["pot"] = draw;
})(); } catch (e) { ROLE_ERRORS["pot"] = e.message; }
try { (() => {
function draw(t, g) {
  if (S.now(t).name !== "p1") return;
  if (t < 3.6) return; // picture waits until the product has moved in clear of it
  const col = S.col;
  const bx = S.box.p1.pic1;               // {x:540, y:200, w:480, h:550}
  const u = S.ease(t, 3.3, 6.2);           // 0..1 progress through the 30 days
  const vis = S.ease(t, 3.6, 3.9);         // 0..1 picture fades in
  const done = Math.round(u * 30);         // days passed, 0..30
  const cell = 60, gap = 20;
  const ox = bx.x + 50, oy = bx.y + 45;    // grid stays inside the box

  g.group("pic1", () => {
    g.rect(bx.x, bx.y, bx.w, bx.h, {fill: col.INK, alpha: 0.06 * vis, r: 30});
    for (let i = 0; i < 30; i++) {
      const c = i % 5, r = Math.floor(i / 5);
      const x = ox + c * (cell + gap);
      const y = oy + r * (cell + gap);
      if (i === done && done < 30) {
        g.rect(x, y, cell, cell, {fill: col.TERRA, r: 12, alpha: vis});
      } else if (i < done) {
        g.rect(x, y, cell, cell, {fill: col.LEAF, r: 12, alpha: vis});
      } else {
        g.rect(x, y, cell, cell, {fill: col.INK, alpha: 0.15 * vis, r: 12});
      }
    }
  });
}

if (typeof draw === 'function') __d["pic1"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic1"] = e.message; }
try { (() => {
function draw(t, g) {
  // pic2 is only on screen during p2 (6.5 to 10 s); draw nothing otherwise
  if (t < 6.5 || t >= 10) return;

  g.group("pic2", () => {
    // Water level rises, then falls, while the reader's pointer follows it.
    const f = 0.35 + 0.4 * S.ease(t, 6.8, 8.6) - 0.25 * S.ease(t, 8.8, 10);
    const lv = Math.max(0.1, Math.min(0.9, f));
    const top = 248, bot = 672, H = bot - top;
    const wy = bot - lv * H;

    // Window frame, inner glass, water, and base
    g.rect(250, 240, 100, 440, {fill: S.col.INK, r: 12});
    g.rect(258, 248, 84, 424, {fill: S.col.CREAM, r: 6});
    g.rect(258, wy, 84, bot - wy, {fill: S.col.WATER});
    g.rect(220, 680, 140, 18, {fill: S.col.INK, r: 6});

    // Scale ticks beside the window
    for (let k = 1; k <= 3; k++) {
      const y = bot - k * H / 4;
      g.line(362, y, 382, y, {stroke: S.col.INK, width: 4});
    }

    // Reading pointer at the current level
    g.poly([[392, wy], [366, wy - 14], [366, wy + 14]], {fill: S.col.TERRA});
  });
}

if (typeof draw === 'function') __d["pic2"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic2"] = e.message; }
try { (() => {
function draw(t, g) {
  var m = S.now(t);
  if (m.name !== "p3") return;

  var p = S.ease(t, 10.5, 12.5);
  var px = 280 + 250 * p;
  var xa = S.ease(t, 12.6, 13.0);

  g.group("pic3", function () {
    // cord trailing from the plug, back to the left
    g.line(260, 1300, px, 1300, {stroke: S.col.INK, width: 12});

    // plug: body and two prongs pointing right toward the socket
    g.rect(px, 1240, 120, 120, {fill: S.col.INK, r: 14});
    g.rect(px + 120, 1278, 40, 14, {fill: S.col.INK});
    g.rect(px + 120, 1308, 40, 14, {fill: S.col.INK});

    // wall socket, empty, with two holes
    g.rect(740, 1220, 70, 160, {fill: S.col.INK, r: 12});
    g.rect(752, 1232, 46, 136, {fill: S.col.CREAM, r: 8});
    g.rect(762, 1270, 26, 10, {fill: S.col.INK});
    g.rect(762, 1316, 26, 10, {fill: S.col.INK});

    // battery icon, low on the picture
    g.rect(470, 1430, 140, 70, {fill: S.col.INK, r: 10});
    g.rect(610, 1452, 12, 26, {fill: S.col.INK});

    // red cross over the battery: "no battery"
    g.group("cross", function () {
      g.line(440, 1400, 640, 1530, {stroke: S.col.TERRA, width: 14, alpha: xa});
      g.line(640, 1400, 440, 1530, {stroke: S.col.TERRA, width: 14, alpha: xa});
    });
  });
}

if (typeof draw === 'function') __d["pic3"] = draw;
})(); } catch (e) { ROLE_ERRORS["pic3"] = e.message; }
try { (() => {
function draw(t, g) {
  const inPrice = t >= 13.5 && t < 16.5;
  const inEnd = t >= 16.5 && t <= 20;

  if (inPrice) {
    const p = S.ease(t, 13.5, 13.9);
    const dx = -180 * (1 - p);
    g.group("price", () => {
      g.text("$24", 780 + dx, 700, S.size.price, {fill: S.col.INK, bold: true});
    });
  } else if (inEnd) {
    g.group("price", () => {
      g.text("$24", 540, 1060, S.size.price, {fill: S.col.INK, bold: true});
    });
  }
}

if (typeof draw === 'function') __d["price"] = draw;
})(); } catch (e) { ROLE_ERRORS["price"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.now(t);
  if (!m || m.name !== "end") return;
  const a = S.ease(t, 16.5, 16.9);
  const c = S.col;
  const b = S.box.end.button;
  g.group("button", () => {
    g.rect(b.x, b.y, b.w, b.h, {fill: c.TERRA, r: 24, alpha: a});
    g.text("Buy now", b.x + b.w / 2, b.y + b.h / 2, S.size.button, {fill: c.CREAM, alpha: a, bold: true});
  });
}

if (typeof draw === 'function') __d["button"] = draw;
})(); } catch (e) { ROLE_ERRORS["button"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.now(t);
  const names = ["hook", "p1", "p2", "p3", "end"];
  if (names.indexOf(m.name) < 0) return;

  const b = S.box[m.name].headline;
  const text = S.words[m.name].headline;
  const size = S.size.headline;
  const cx = b.x + b.w / 2;
  const cy = b.y + b.h / 2;

  // k goes 0..1 over the first 0.4 s of the moment
  const k = S.ease(t, m.from, m.from + 0.4);

  let x = cx, y = cy, s = 1, alpha = 1;

  if (m.name === "hook") {
    // pop: grows from 0.7 to full size, so the words are never below 44 high (64 * 0.7 = 44.8)
    s = 0.7 + 0.3 * k;
  } else if (m.name === "p1") {
    // rise: comes up from just below its place
    y = cy + (1 - k) * 30;
  } else if (m.name === "p2") {
    // slide_left: moves leftward into place, starting inside the frame
    x = cx + (1 - k) * 40;
  } else if (m.name === "p3") {
    // drop: comes down from just above its place
    y = cy - (1 - k) * 40;
  } else if (m.name === "end") {
    // fade: only gets visible
    alpha = k;
  }

  g.group("headline", () => {
    g.at(x, y, s, () => {
      g.text(text, 0, 0, size, { fill: S.col.INK, alpha: alpha, bold: true });
    });
  });
}

if (typeof draw === 'function') __d["headline"] = draw;
})(); } catch (e) { ROLE_ERRORS["headline"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.now(t);
  const words = S.words[m.name];
  const box = S.box[m.name] && S.box[m.name].sub;
  if (!words || !words.sub || !box) return;
  g.group("sub", () => {
    g.text(words.sub, box.x + box.w / 2, box.y + box.h / 2, S.size.sub, {fill: S.col.INK});
  });
}

if (typeof draw === 'function') __d["sub"] = draw;
})(); } catch (e) { ROLE_ERRORS["sub"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["pot", "pic1", "pic2", "pic3", "price", "button", "headline", "sub"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
