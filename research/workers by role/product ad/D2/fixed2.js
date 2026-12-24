globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };

S.moments = ["hook", "p1", "p2", "p3", "price", "end"]; // timeline names, in this order
// Exactly these groups are on screen in each moment. places makes boxes for these only; motion draws these only (plus bg).
S.on = {
  hook:  ["headline", "sub", "product"],
  p1:    ["headline", "product", "pic"],   // group "pic" is drawn as "pic1" with S.art.picture1
  p2:    ["headline", "product", "pic"],   // "pic2", S.art.picture2
  p3:    ["headline", "product", "pic"],   // "pic3", S.art.picture3
  price: ["product", "price"],
  end:   ["headline", "product", "price", "button"]
};

S.words = {
  hook:  { headline: "SIPPO", sub: "Forgot to water again?" },
  p1:    { headline: "30 days of water" },
  p2:    { headline: "A window shows water" },
  p3:    { headline: "No battery, no plug" },
  price: { price: "$24" },
  end:   { headline: "SIPPO", price: "$24", button: "Get yours" }
};

// All boxes are {x, y, w, h} with x,y = TOP LEFT, in screen units, at the resting position.
S.safe = { x: 100, y: 160, w: 880, h: 1600 }; // every box stays inside this
S.gap = 70;                                   // least clear space between two boxes of one moment
// Suggested bands (places may adjust within S.safe and S.gap):
S.band = {
  headline: { y: 180, h: 160 },
  sub:      { y: 420, h: 90 },                // hook only
  product:  { y: 430, h: 660 },               // hook: start at y 590. product box h is at least 520 in EVERY moment
  pic:      { y: 1180, h: 540 },
  price:    { y: 1240, h: 260 },              // end: h 200
  button:   { y: 1580, h: 160 }
};
S.minW = { headline: 880, sub: 800, pic: 760, price: 600, button: 560, product: 400 };

// look sets S.artBox = { pot, picture1, picture2, picture3 } with exactly these sizes (at scale 1).
// pot: all of it, plant included, lies in x -200..200, y -600..0 and fills that height.
// pictures: all of each lies in x -380..380, y -250..250, at every k. Shapes only, NO text.
S.size = { pot: { w: 400, h: 600 }, picture1: { w: 760, h: 500 }, picture2: { w: 760, h: 500 }, picture3: { w: 760, h: 500 } };
// picture1: 30 day marks filling one by one. picture2: a large window gauge with a pointer reading the water line.
// picture3: a plug and a battery, each crossed out, with the plug pulling away from a socket.
// look: pot(g, level) has level 0..1 and makes the inner groups body, rim, window, water, plant. It does not make the "product" group; motion does.

// motion: s = Math.min(box.w / S.artBox.X.w, box.h / S.artBox.X.h).
// Pot is drawn at (box.x + box.w/2, box.y + box.h); pictures at the box middle.
// Text is centred in its box, size = Math.min(S.textSize[group], box.w / (0.58 * words.length), box.h).
S.textSize = { headline: 130, sub: 64, price: 240, button: 72 };
S.button = { fill: S.col.TERRA, text: S.col.CREAM, r: 60 }; // button rect fills its box, words in its middle
S.textCol = { headline: S.col.INK, sub: S.col.INK, price: S.col.TERRA };

// Entrances: finish within 0.4 s. rise/drop/slide offset is at most 60; pop goes from 0.85 to 1 with no overshoot; fade changes alpha only.
S.enter = { dur: 0.4, shift: 60, popFrom: 0.85 };
// Nothing has an exit animation: everything stays fully on screen until its moment ends.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop" },
  { name: "p1",    from: 3.0,  to: 6.5,  move: "rise" },
  { name: "p2",    from: 6.5,  to: 10.0, move: "slide_left" },
  { name: "p3",    from: 10.0, to: 13.5, move: "drop" },
  { name: "price", from: 13.5, to: 16.0, move: "pop" },
  { name: "end",   from: 16.0, to: 20.0, move: "fade" }
];

if (typeof draw === 'function') __d["clock"] = draw;
})(); } catch (e) { ROLE_ERRORS["clock"] = e.message; }
try { (() => {
S.box = {
  hook: {
    headline: { x: 100, y: 180, w: 880, h: 160 },
    sub:      { x: 140, y: 420, w: 800, h: 90 },
    product:  { x: 300, y: 590, w: 480, h: 720 }
  },
  p1: {
    headline: { x: 100, y: 180, w: 880, h: 160 },
    product:  { x: 260, y: 190, w: 560, h: 840 },
    pic:      { x: 160, y: 1180, w: 760, h: 540 }
  },
  p2: {
    headline: { x: 100, y: 180, w: 880, h: 160 },
    product:  { x: 260, y: 190, w: 560, h: 840 },
    pic:      { x: 160, y: 1180, w: 760, h: 540 }
  },
  p3: {
    headline: { x: 100, y: 180, w: 880, h: 160 },
    product:  { x: 260, y: 190, w: 560, h: 840 },
    pic:      { x: 160, y: 1180, w: 760, h: 540 }
  },
  price: {
    product:  { x: 240, y: 220, w: 600, h: 900 },
    price:    { x: 240, y: 1240, w: 600, h: 260 }
  },
  end: {
    headline: { x: 100, y: 180, w: 880, h: 160 },
    product:  { x: 320, y: 450, w: 440, h: 660 },
    price:    { x: 240, y: 1240, w: 600, h: 200 },
    button:   { x: 260, y: 1580, w: 560, h: 160 }
  }
};

if (typeof draw === 'function') __d["places"] = draw;
})(); } catch (e) { ROLE_ERRORS["places"] = e.message; }
try { (() => {
const C = S.col;
const clamp01 = (v) => Math.max(0, Math.min(1, v));

S.art = {
  pot: (g, level) => {
    const L = clamp01(level);

    g.group("body", () => {
      g.rect(-160, -400, 320, 400, { fill: C.TERRA, r: 24 });
    });

    g.group("plant", () => {
      g.line(0, -440, 0, -575, { stroke: C.LEAF, width: 12 });
      g.ellipse(-55, -510, 58, 26, { fill: C.LEAF, turn: -25 });
      g.ellipse(55, -550, 58, 26, { fill: C.LEAF, turn: 25 });
      g.ellipse(0, -578, 36, 22, { fill: C.LEAF });
    });

    g.group("rim", () => {
      g.rect(-200, -440, 400, 56, { fill: C.INK, r: 20 });
    });

    g.group("window", () => {
      g.rect(-64, -326, 128, 204, { fill: C.INK, r: 18 });
      g.rect(-56, -318, 112, 188, { fill: C.CREAM, r: 0 });
    });

    g.group("water", () => {
      const h = 188 * L;
      if (h > 0) {
        g.rect(-56, -130 - h, 112, h, { fill: C.WATER, r: 0 });
      }
    });
  },

  picture1: (g, k) => {
    const n = Math.floor(clamp01(k) * 30 + 1e-6);
    for (let i = 0; i < 30; i++) {
      const col = i % 10;
      const row = Math.floor(i / 10);
      const x = -324 + col * 72;
      const y = -110 + row * 110;
      if (i < n) {
        g.rect(x - 26, y - 26, 52, 52, { fill: C.WATER, r: 12 });
      } else {
        g.rect(x - 26, y - 26, 52, 52, { fill: C.INK, r: 12, alpha: 0.15 });
      }
    }
  },

  picture2: (g, k) => {
    const lvl = 0.3 + 0.5 * clamp01(k);
    const h = 428 * lvl;
    const py = 214 - h;

    g.rect(-110, -230, 220, 460, { fill: C.INK, r: 40 });
    g.rect(-94, -214, 188, 428, { fill: C.CREAM, r: 0 });
    g.rect(-94, 214 - h, 188, h, { fill: C.WATER, r: 0 });
    g.line(94, py, 118, py, { stroke: C.TERRA, width: 8 });
    g.poly([[118, py], [172, py - 18], [172, py + 18]], { fill: C.TERRA });
  },

  picture3: (g, k) => {
    const p = clamp01(k);
    const px = 60 - 120 * p;

    // battery, crossed out
    g.rect(-290, -70, 120, 140, { fill: C.INK, r: 12 });
    g.rect(-260, -92, 40, 24, { fill: C.INK, r: 6 });
    g.line(-275, -55, -185, 35, { stroke: C.TERRA, width: 16 });
    g.line(-185, -55, -275, 35, { stroke: C.TERRA, width: 16 });

    // socket
    g.rect(140, -80, 100, 140, { fill: C.INK, r: 14 });
    g.circle(170, -20, 9, { fill: C.CREAM });
    g.circle(210, -20, 9, { fill: C.CREAM });

    // plug, pulling away from the socket, crossed out
    g.rect(px, -45, 80, 90, { fill: C.TERRA, r: 14 });
    g.rect(px + 80, -30, 30, 14, { fill: C.CREAM });
    g.rect(px + 80, 16, 30, 14, { fill: C.CREAM });
    g.line(px + 10, -36, px + 70, 36, { stroke: C.INK, width: 12 });
    g.line(px + 70, -36, px + 10, 36, { stroke: C.INK, width: 12 });
  }
};

S.artBox = {
  pot: { w: 400, h: 600 },
  picture1: { w: 760, h: 500 },
  picture2: { w: 760, h: 500 },
  picture3: { w: 760, h: 500 }
};

if (typeof draw === 'function') __d["look"] = draw;
})(); } catch (e) { ROLE_ERRORS["look"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.now(t);
  const name = m.name;
  const on = S.on[name];
  const W = S.words[name];
  const B = S.box[name];
  const TC = S.textCol;

  // Entrance of this moment: its move, over the first 0.4 s.
  const p = S.ease(t, m.from, m.from + S.enter.dur);
  const sh = S.enter.shift;
  const ent = { dx: 0, dy: 0, sc: 1, al: 1 };
  if (m.move === "rise") ent.dy = sh * (1 - p);
  else if (m.move === "drop") ent.dy = -sh * (1 - p);
  else if (m.move === "slide_left") ent.dx = sh * (1 - p);
  else if (m.move === "slide_right") ent.dx = -sh * (1 - p);
  else if (m.move === "pop") ent.sc = S.enter.popFrom + (1 - S.enter.popFrom) * p;
  else if (m.move === "fade") ent.al = p;

  // Progress inside the moment (pictures and water level).
  const k = S.ease(t, m.from + 0.4, m.to - 0.3);

  const drawText = (grp, box, words, fill) => {
    const size = Math.min(S.textSize[grp], box.w / (0.58 * words.length), box.h) * ent.sc;
    g.text(words, box.x + ent.dx + box.w / 2, box.y + ent.dy + box.h / 2, size, {
      fill: fill,
      alpha: ent.al,
      bold: true
    });
  };

  // Product: same shapes everywhere; only the water level changes.
  g.group("product", () => {
    // In p1, p2, p3 the product sits under the headline (gap 70) and above the picture (gap 70).
    const underHeadline = (name === "p1" || name === "p2" || name === "p3");
    const pb = underHeadline
      ? { x: B.product.x, y: 410, w: B.product.w, h: 660 }
      : B.product;
    const sp = name === "hook" ? ent.sc : 1;
    let level = 0.7;
    if (name === "hook") level = 0.8;
    if (name === "p1") level = 0.9 - 0.4 * k;
    if (name === "p2") level = 0.3 + 0.5 * k;
    if (name === "p3") level = 0.6;
    const s = Math.min(pb.w / S.artBox.pot.w, pb.h / S.artBox.pot.h) * sp;
    g.at(pb.x + pb.w / 2, pb.y + pb.h, s, () => {
      S.art.pot(g, level);
    });
  });

  if (on.indexOf("headline") >= 0) {
    g.group("headline", () => {
      drawText("headline", B.headline, W.headline, TC.headline);
    });
  }

  if (on.indexOf("sub") >= 0) {
    g.group("sub", () => {
      drawText("sub", B.sub, W.sub, TC.sub);
    });
  }

  if (on.indexOf("pic") >= 0) {
    const idx = name === "p1" ? 1 : (name === "p2" ? 2 : 3);
    const art = "picture" + idx;
    const pb = B.pic;
    const s = Math.min(pb.w / S.artBox[art].w, pb.h / S.artBox[art].h);
    g.group("pic" + idx, () => {
      g.at(pb.x + pb.w / 2 + ent.dx, pb.y + pb.h / 2 + ent.dy, s, () => {
        S.art[art](g, k);
      });
    });
  }

  if (on.indexOf("price") >= 0) {
    g.group("price", () => {
      drawText("price", B.price, W.price, TC.price);
    });
  }

  if (on.indexOf("button") >= 0) {
    g.group("button", () => {
      const bb = B.button;
      g.rect(bb.x + ent.dx, bb.y + ent.dy, bb.w, bb.h, {
        fill: S.button.fill,
        r: S.button.r,
        alpha: ent.al
      });
      drawText("button", bb, W.button, S.button.text);
    });
  }
}

if (typeof draw === 'function') __d["motion"] = draw;
})(); } catch (e) { ROLE_ERRORS["motion"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["motion"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
