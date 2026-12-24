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
// Look: the pot and the three pictures. Draws only shapes, no text.
const clampL = (v) => Math.max(0, Math.min(1, v));

S.art = {
  pot: function (g, level) {
    const L = clampL(level);

    g.group("body", () => {
      g.rect(-100, -260, 200, 260, { fill: S.col.TERRA, r: 24 });
    });

    g.group("rim", () => {
      g.rect(-118, -292, 236, 40, { fill: S.col.INK, r: 12 });
    });

    g.group("window", () => {
      g.rect(-44, -204, 88, 104, { fill: S.col.INK, r: 10 });
      g.rect(-38, -198, 76, 92, { fill: S.col.CREAM, r: 6 });
    });

    g.group("water", () => {
      const h = 92 * L;
      if (h > 0) {
        g.rect(-38, -106 - h, 76, h, { fill: S.col.WATER });
      }
    });

    g.group("plant", () => {
      g.line(0, -292, 0, -380, { stroke: S.col.LEAF, width: 8 });
      g.ellipse(-30, -340, 40, 20, { fill: S.col.LEAF, turn: -30 });
      g.ellipse(30, -360, 40, 20, { fill: S.col.LEAF, turn: 30 });
    });
  },

  // 30 days: a grid of 30 day-dots that fill in as k runs 0..1
  picture1: function (g, k) {
    const K = clampL(k);
    const lit = Math.floor(K * 30);
    for (let i = 0; i < 30; i++) {
      const row = Math.floor(i / 6);
      const col = i % 6;
      const x = -210 + 84 * col;
      const y = -168 + 84 * row;
      if (i === lit - 1) {
        g.circle(x, y, 28, { fill: S.col.TERRA });
      } else if (i < lit) {
        g.circle(x, y, 28, { fill: S.col.LEAF });
      } else {
        g.circle(x, y, 28, { fill: S.col.INK, alpha: 0.15 });
      }
    }
  },

  // Reading the level: a tube that fills with water and a pointer that rises with k
  picture2: function (g, k) {
    const K = clampL(k);
    g.rect(-50, -190, 100, 380, { fill: S.col.INK, r: 20 });
    g.rect(-42, -182, 84, 364, { fill: S.col.CREAM, r: 8 });
    const h = 364 * K;
    if (h > 0) {
      g.rect(-42, 182 - h, 84, h, { fill: S.col.WATER });
    }
    for (let j = 0; j <= 4; j++) {
      const y = 182 - j * 91;
      g.line(42, y, 66, y, { stroke: S.col.INK, width: 4 });
    }
    const py = 182 - 364 * K;
    g.poly(
      [[70, py], [100, py - 14], [100, py + 14]],
      { fill: S.col.TERRA }
    );
  },

  // No battery, no plug: a battery and a plug with nothing joining them
  picture3: function (g, k) {
    const K = clampL(k);
    // battery
    g.rect(-270, -60, 170, 120, { fill: S.col.INK, r: 14 });
    g.rect(-100, -30, 14, 60, { fill: S.col.INK });
    g.rect(-256, -46, 142, 92, { fill: S.col.CREAM, r: 8 });
    // plug
    g.rect(110, -70, 120, 140, { fill: S.col.LEAF, r: 20 });
    g.rect(140, -120, 14, 50, { fill: S.col.INK });
    g.rect(190, -120, 14, 50, { fill: S.col.INK });
    // the gap between them
    g.line(-86, 0, 110, 0, { stroke: S.col.INK, width: 6, alpha: 0.3 });
    // a cross that grows in as k runs
    const a = 0.4 + 0.6 * K;
    g.line(-30, -30, 30, 30, { stroke: S.col.TERRA, width: 10, alpha: a });
    g.line(30, -30, -30, 30, { stroke: S.col.TERRA, width: 10, alpha: a });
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
// Look: the pot and the three pictures. Draws only shapes, no text.
const clampL = (v) => Math.max(0, Math.min(1, v));

function potArt(g, level) {
  g.group("body", () => {
    g.rect(-120, -220, 240, 220, { fill: S.col.TERRA, r: 18 });
  });
  g.group("rim", () => {
    g.rect(-140, -240, 280, 30, { fill: S.col.INK, r: 10 });
  });
  g.group("window", () => {
    g.rect(-40, -180, 80, 120, { fill: S.col.CREAM, r: 8 });
  });
  g.group("water", () => {
    g.rect(-40, -60 - 120 * level, 80, 120 * level, { fill: S.col.WATER });
  });
  g.group("plant", () => {
    g.line(0, -240, 0, -330, { stroke: S.col.LEAF, width: 8 });
    g.ellipse(-30, -290, 30, 14, { fill: S.col.LEAF, turn: -30 });
    g.ellipse(30, -310, 30, 14, { fill: S.col.LEAF, turn: 30 });
  });
}

function pic1Art(g, k) {
  for (let i = 0; i < 30; i++) {
    const col = i % 6;
    const row = Math.floor(i / 6);
    const x = -225 + col * 90;
    const y = -160 + row * 80;
    const on = i < k * 30;
    g.circle(x, y, 22, { fill: on ? S.col.LEAF : S.col.INK, alpha: on ? 1 : 0.2 });
  }
}

function pic2Art(g, k) {
  g.rect(-120, -180, 240, 360, { fill: S.col.INK, alpha: 0.15, r: 16 });
  g.rect(-120, 180 - 360 * k, 240, 360 * k, { fill: S.col.WATER, r: 16 });
  g.line(-150, 180 - 360 * k, 150, 180 - 360 * k, { stroke: S.col.INK, width: 6 });
}

function pic3Art(g, k) {
  g.rect(-150, -60, 300, 120, { fill: S.col.INK, alpha: 0.15, r: 20 });
  g.line(-170, -100, 170, 100, { stroke: S.col.TERRA, width: 16 });
}

const FALLBACK_BOX = {
  pot: { w: 280, h: 330 },
  picture1: { w: 600, h: 420 },
  picture2: { w: 600, h: 420 },
  picture3: { w: 600, h: 420 }
};

function draw(t, g) {
  const m = S.now(t);
  const name = m.name;
  const box = S.box[name];
  const words = S.words[name];
  const on = S.on[name];
  const INK = S.col.INK, TERRA = S.col.TERRA, CREAM = S.col.CREAM;

  const art = S.art || {};
  const artBox = S.artBox || FALLBACK_BOX;
  const potFn = art.pot || potArt;
  const picFn = n => art["picture" + n] || [pic1Art, pic2Art, pic3Art][n - 1];

  // entrance: 0..1 over the first S.moveDur seconds of the moment
  const e = S.ease(t, m.from, m.from + S.moveDur);
  // progress through the moment, 0..1
  const k = Math.max(0, Math.min(1, (t - m.from) / (m.to - m.from)));

  // move transform: text, pictures, price, button
  // pop: text never shrinks below 0.9 of its size (keeps words at least 44 high)
  const tr = (move, p) => {
    const d = (1 - p) * S.moveDist;
    switch (move) {
      case "rise":        return { dx: 0,  dy: d,  sc: 1, al: 1 };
      case "drop":        return { dx: 0,  dy: -d, sc: 1, al: 1 };
      case "slide_left":  return { dx: d,  dy: 0,  sc: 1, al: 1 };
      case "slide_right": return { dx: -d, dy: 0,  sc: 1, al: 1 };
      case "pop":         return { dx: 0,  dy: 0,  sc: 1, al: 1 };
      case "fade":        return { dx: 0,  dy: 0,  sc: 1, al: 0.15 + 0.85 * p };
      default:            return { dx: 0,  dy: 0,  sc: 1, al: 1 };
    }
  };
  const T = tr(m.move, e);
  // text scale: pop grows from 0.9 to 1.0 so no word goes under 44 high
  const tsc = m.move === "pop" ? 0.9 + 0.1 * e : 1;

  // hook headline: pops from 60% to 100% over 0.0..0.4 s, then holds still
  const hookHeadlineSc = 0.6 + 0.4 * e;

  // product: moves only by position where the move is positional; otherwise full size
  const pT = (m.move === "rise" || m.move === "drop" || m.move === "slide_left" || m.move === "slide_right")
    ? T : { dx: 0, dy: 0, sc: 1, al: 1 };

  // product
  const pb = box.product;
  const sPot = Math.min(pb.w / artBox.pot.w, pb.h / artBox.pot.h);
  let level;
  if (name === "p1") level = 0.9 - 0.6 * k;
  else if (name === "p2" || name === "p3") level = 0.3;
  else level = 0.9;

  g.group("product", () => {
    g.at(pb.x + pb.w / 2 + pT.dx, pb.y + pb.h + pT.dy, sPot, () => {
      potFn(g, level);
    });
  });

  // headline
  if (on.includes("headline")) {
    const hb = box.headline;
    const size = (name === "hook" || name === "end") ? S.size.name : S.size.headline;
    const hsc = name === "hook" ? hookHeadlineSc : tsc;
    g.group("headline", () => {
      g.at(hb.x + hb.w / 2 + T.dx, hb.y + hb.h / 2 + T.dy, hsc, () => {
        g.text(words.headline, 0, 0, size, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // sub line
  if (on.includes("sub")) {
    const sb = box.sub;
    g.group("sub", () => {
      g.at(sb.x + sb.w / 2 + T.dx, sb.y + sb.h / 2 + T.dy, tsc, () => {
        g.text(words.sub, 0, 0, S.size.sub, { fill: INK, alpha: T.al });
      });
    });
  }

  // picture (moving picture for p1, p2, p3)
  if (on.includes("pic")) {
    const n = name === "p1" ? 1 : name === "p2" ? 2 : 3;
    const pic = picFn(n);
    const pics = artBox["picture" + n];
    const pib = box.pic;
    const sPic = Math.min(pib.w / pics.w, pib.h / pics.h);
    // p3: the whole picture sways side to side so it visibly moves while the battery and plug stay unjoined
    const wob = name === "p3" ? 60 * Math.sin(k * Math.PI * 2) : 0;
    g.group("pic" + n, () => {
      g.at(pib.x + pib.w / 2 + T.dx + wob, pib.y + pib.h / 2 + T.dy, sPic, () => {
        pic(g, k);
      });
    });
  }

  // price
  if (on.includes("price")) {
    const prb = box.price;
    const size = name === "end" ? S.size.endPrice : S.size.price;
    g.group("price", () => {
      g.at(prb.x + prb.w / 2 + T.dx, prb.y + prb.h / 2 + T.dy, tsc, () => {
        g.text(words.price, 0, 0, size, { fill: INK, alpha: T.al, bold: true });
      });
    });
  }

  // button (end only)
  if (on.includes("button")) {
    const bb = box.button;
    g.group("button", () => {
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
