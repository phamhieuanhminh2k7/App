globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
// SHARED SHEET. All y values grow downward; frame-safe area is x 40..1040, y 80..1840.
S.col = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" }; // no other colours

// TIME: the plan role sets S.TL = [{name, from, to, move}, ...]. Read it only inside draw, never at file load.
// A moment is active when from <= t < to (the last one also at t = 20).
S.moment = function (t) { return S.TL.find(m => t >= m.from && t < m.to) || S.TL[S.TL.length - 1]; };

// AREAS. Every shape stays inside its own area at EVERY instant, entrances included.
// Nothing has an exit animation: it simply stops being drawn when its moment ends.
S.area = {
  headline: { x: 40, y: 100, w: 1000, h: 240 },
  sub:      { x: 40, y: 360, w: 1000, h: 120 },
  pic:      { x: 60, y: 520, w: 960, h: 520 },   // pic1, pic2, pic3 (only in p1, p2, p3)
  price:    { x: 120, y: 520, w: 840, h: 520 },  // used in price and end; same space as pic, never at the same time
  product:  { x: 40, y: 1080, w: 1000, h: 560 }, // p1, p2, p3, price, end
  button:   { x: 220, y: 1670, w: 640, h: 150 }  // only in end
};

// PRODUCT. The product role writes S.pot(g, level) and S.potBox.
// At scale 1 it is at most 440 wide and exactly 520 high (plant included):
// every shape inside x -220..220, y -520..0 (0,0 = bottom middle of the body).
// The stage role places it: g.at(540, 1620, s, ...), inside g.group("product", ...).
S.place = { x: 540, y: 1620, s: 1, hookS: 1.6 };
// In hook the product may be at scale hookS (nothing else is below the sub line then).
// It must be back to scale 1 by the END of hook, shrinking within the last 0.4 s of hook.
// From p1 to 20.0 it is at x, y, s exactly. If hook's move makes the product enter, it must not leave these limits.

// WATER LEVEL (stage passes this to S.pot). pic2 may call it to show the same reading.
S.levelAt = function (t) {
  const m = S.moment(t);
  if (m.name !== "p2") return 0.75;
  const k = Math.min(1, Math.max(0, (t - m.from) / (m.to - m.from)));
  return 0.85 - 0.55 * k;
};

// WORDS (words role only; pictures contain no text). "y" is the middle of the text.
// head = group headline, sub = group sub. Draw each as one line, exactly as written.
S.words = {
  hook:  { head: "SIPPO", headSize: 190, sub: "Forgot again?", subSize: 72 },
  p1:    { head: "Waters itself 30 days", headSize: 76, sub: "Fill it once.", subSize: 60 },
  p2:    { head: "A window on the water", headSize: 76, sub: "See when to refill.", subSize: 60 },
  p3:    { head: "No battery, no plug", headSize: 80, sub: "Nothing to charge.", subSize: 60 },
  price: { price: "$24", priceSize: 340 },          // no headline, no sub
  end:   { head: "SIPPO", headSize: 190, price: "$24", priceSize: 260, button: "Get your SIPPO", buttonSize: 60 }
};
S.textY = { headline: 220, sub: 420, price: 780, button: 1745 }; // all text centred on x 540
// The button shape is INK or TERRA, about 600 x 130, centred at (540, 1745); its label is CREAM, inside group button.

// MOVES: the leading element (hook..p3: headline; price: the price; end: the button) makes the moment's
// move during its first 0.4 s, and is visible from the first instant. Travel at most 16 px for
// rise/drop and 30 px for slides; pop grows from 0.7 to 1 with no overshoot. All other words just appear
// at the moment's start and stay until its end.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
// PLAN: moments and moves. Lengths: 3 + 3.5 + 3.5 + 3.5 + 2.5 + 4 = 20.0 s, no gaps, no overlaps.
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop"        },
  { name: "p1",    from: 3.0,  to: 6.5,  move: "rise"       },
  { name: "p2",    from: 6.5,  to: 10.0, move: "slide_left" },
  { name: "p3",    from: 10.0, to: 13.5, move: "drop"       },
  { name: "price", from: 13.5, to: 16.0, move: "pop"        },
  { name: "end",   from: 16.0, to: 20.0, move: "fade"       }
];

if (typeof draw === 'function') __d["plan"] = draw;
})(); } catch (e) { ROLE_ERRORS["plan"] = e.message; }
try { (() => {
// PRODUCT (look only). Drawn around 0,0 = bottom middle of the body.
// Every shape lies inside x -220..220, y -520..0. Top of the plant is at y -520.
S.col = S.col || { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };

S.potBox = { w: 340, h: 520 };

// Window glass area (inside the frame) and its bottom edge
const WIN = { x: -40, w: 80, top: -250, bottom: -130 };

S.pot = function (g, level) {
  const C = S.col;
  const lv = Math.min(1, Math.max(0, level));
  const innerH = WIN.bottom - WIN.top; // 120

  g.group("body", () => {
    g.rect(-150, -340, 300, 340, { fill: C.TERRA, r: 30 });
  });

  g.group("rim", () => {
    g.rect(-170, -370, 340, 30, { fill: C.INK, r: 12 });
  });

  g.group("plant", () => {
    g.line(0, -370, 0, -480, { stroke: C.LEAF, width: 14 });
    g.ellipse(-45, -430, 55, 26, { fill: C.LEAF, turn: -30 });
    g.ellipse(45, -455, 55, 26, { fill: C.LEAF, turn: 30 });
    g.ellipse(0, -490, 26, 30, { fill: C.LEAF });
  });

  g.group("window", () => {
    // frame (INK) then glass (CREAM) on top
    g.rect(WIN.x - 10, WIN.top - 10, WIN.w + 20, innerH + 20, { fill: C.INK, r: 14 });
    g.rect(WIN.x, WIN.top, WIN.w, innerH, { fill: C.CREAM, r: 6 });
  });

  g.group("water", () => {
    const wh = innerH * lv;
    g.rect(WIN.x, WIN.bottom - wh, WIN.w, wh, { fill: C.WATER });
  });
};

if (typeof draw === 'function') __d["product"] = draw;
})(); } catch (e) { ROLE_ERRORS["product"] = e.message; }
try { (() => {
// WORDS (words role only). Draws the groups headline, sub, price and button.
// The leading words of each moment make its move in the first 0.4 s.
function draw(t, g) {
  const C = S.col;
  const T = S.textY;
  const m = S.moment(t);
  const name = m.name;
  const w = S.words[name] || {};
  const k = Math.min(1, Math.max(0, S.ease(t, m.from, m.from + 0.4)));

  // HEADLINE: hook pop (0.7 -> 1), p1 rise, p2 slide_left, p3 drop.
  // The name SIPPO is drawn from the very first instant of hook.
  if (w.head) {
    let size = w.headSize;
    let x = 540;
    let y = T.headline;
    if (name === "hook") size = w.headSize * (0.7 + 0.3 * k);   // pop: 0.7 -> 1
    if (name === "p1") y += 16 * (1 - k);                       // rise: comes up from below
    if (name === "p2") x += 30 * (1 - k);                       // slide_left: moves into place
    if (name === "p3") y -= 16 * (1 - k);                       // drop: comes down from above
    g.group("headline", () => {
      g.text(w.head, x, y, size, { fill: C.INK, bold: true });
    });
  }

  // SUB: appears at the moment's start, no move.
  if (w.sub) {
    g.group("sub", () => {
      g.text(w.sub, 540, T.sub, w.subSize, { fill: C.INK });
    });
  }

  // PRICE: pops in the price moment (0.7 -> 1), and is shown at full size in end.
  if (name === "price" && w.price) {
    const size = w.priceSize * (0.7 + 0.3 * k);                 // pop: 0.7 -> 1
    g.group("price", () => {
      g.text(w.price, 540, T.price, size, { fill: C.INK, bold: true });
    });
  } else if (name === "end" && S.words.end.price) {
    g.group("price", () => {
      g.text(S.words.end.price, 540, T.price, S.words.end.priceSize, { fill: C.INK, bold: true });
    });
  }

  // BUTTON: only in end. Its words are fully opaque at every instant from the start;
  // the shape fades in over 0.4 s.
  if (name === "end") {
    const a = 0.5 + 0.5 * k;
    g.group("button", () => {
      g.rect(240, 1680, 600, 130, { fill: C.TERRA, r: 65, alpha: a });
      g.text(S.words.end.button, 540, T.button, S.words.end.buttonSize, { fill: C.CREAM, bold: true });
    });
  }
}

if (typeof draw === 'function') __d["words"] = draw;
})(); } catch (e) { ROLE_ERRORS["words"] = e.message; }
try { (() => {
function draw(t, g) {
  const C = S.col;
  const m = S.moment(t);

  // Shared backing panel for each picture: a framed CREAM card inside the pic area (x 60..1020, y 520..1040).
  const panel = (gr) => {
    gr.rect(60, 520, 960, 520, { fill: C.INK, r: 30 });
    gr.rect(72, 532, 936, 496, { fill: C.CREAM, r: 24 });
  };

  if (m.name === "p1") {
    g.group("pic1", () => {
      panel(g);
      const cols = 6, tile = 80, gap = 18, step = tile + gap;
      const x0 = 255, y0 = 544;
      const p = S.ease(t, m.from + 0.3, m.to - 0.3);
      const filled = Math.floor(p * 30);
      for (let i = 0; i < 30; i++) {
        const c = i % cols, r = Math.floor(i / cols);
        const x = x0 + c * step, y = y0 + r * step;
        if (i < filled) {
          g.rect(x, y, tile, tile, { fill: C.LEAF, r: 14 });
        } else if (i === filled) {
          g.rect(x, y, tile, tile, { fill: C.TERRA, r: 14 });
        } else {
          g.rect(x, y, tile, tile, { fill: C.INK, r: 14 });
          g.rect(x + 6, y + 6, tile - 12, tile - 12, { fill: C.CREAM, r: 9 });
        }
      }
    });
  }

  if (m.name === "p2") {
    g.group("pic2", () => {
      panel(g);
      const gx = 480, gy = 560, gw = 120, gh = 440;
      const bottom = gy + gh;
      const lv = S.levelAt(t);
      const wh = gh * lv;
      const ly = bottom - wh;
      g.rect(gx - 10, gy - 10, gw + 20, gh + 20, { fill: C.INK, r: 20 });
      g.rect(gx, gy, gw, gh, { fill: C.CREAM, r: 10 });
      g.rect(gx, ly, gw, wh, { fill: C.WATER });
      [0.25, 0.5, 0.75].forEach(k => {
        const y = bottom - gh * k;
        g.line(gx - 40, y, gx - 12, y, { stroke: C.INK, width: 6 });
      });
      g.poly([[gx + gw + 16, ly], [gx + gw + 52, ly - 20], [gx + gw + 52, ly + 20]], { fill: C.TERRA });
    });
  }

  if (m.name === "p3") {
    g.group("pic3", () => {
      panel(g);
      const p = S.ease(t, m.from + 0.3, m.from + 1.2);
      const slash = (x1, y1, x2, y2) => {
        g.line(x1, y1, x1 + (x2 - x1) * p, y1 + (y2 - y1) * p, { stroke: C.TERRA, width: 22 });
      };
      // battery
      g.rect(240, 720, 180, 120, { fill: C.INK, r: 16 });
      g.rect(420, 750, 18, 60, { fill: C.INK, r: 6 });
      slash(240, 700, 438, 860);
      // plug
      g.rect(680, 730, 140, 120, { fill: C.INK, r: 18 });
      g.rect(700, 680, 18, 60, { fill: C.INK, r: 6 });
      g.rect(762, 680, 18, 60, { fill: C.INK, r: 6 });
      slash(664, 664, 836, 876);
    });
  }
}

if (typeof draw === 'function') __d["pictures"] = draw;
})(); } catch (e) { ROLE_ERRORS["pictures"] = e.message; }
try { (() => {
// STAGE: ground and product placement. Only bg and product are drawn here.
function draw(t, g) {
  const C = S.col;
  const P = S.place;

  // Smooth 0..1 ramp between a and b, defined locally.
  const stageRamp = function (v, a, b) {
    const q = Math.min(1, Math.max(0, (v - a) / (b - a)));
    return q * q * (3 - 2 * q);
  };

  g.group("bg", function () {
    g.rect(0, 0, 1080, 1920, { fill: C.CREAM });
  });

  // Default placement from p1 onward (exact values from S.place).
  let px = P.x;
  let py = P.y;
  let ps = P.s;

  // Hook: product starts large at the bottom (scale hookS, base y 1800),
  // then shrinks into place during the last 0.4 s of hook.
  const cur = S.moment(t);
  if (cur && cur.name === "hook") {
    const k = stageRamp(t, 2.6, 3.0);   // 0 until 2.6 s, 1 at 3.0 s
    ps = P.hookS - (P.hookS - P.s) * k;
    py = 1800 - (1800 - P.y) * k;       // at 0.5 s: scale 1.6, base 1800, top at 968
    px = P.x;
  }

  const level = S.levelAt(t);

  g.group("product", function () {
    g.at(px, py, ps, function () {
      S.pot(g, level);
    });
  });
}

if (typeof draw === 'function') __d["stage"] = draw;
})(); } catch (e) { ROLE_ERRORS["stage"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["stage", "pictures", "words"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
