globalThis.ROLE_ERRORS = {};
const S = { box: {}, col: {} }, __d = {};
S.ease = (t, a, b) => { const k = Math.max(0, Math.min(1, (t - a) / (b - a))); return k * k * (3 - 2 * k); };
S.now = t => { const L = S.TL || []; let i = L.findIndex(m => t >= m.from && t < m.to); if (i < 0) i = L.length - 1; return { ...L[i], i }; };
try {
S.col = { cream:"#F6F1E7", ink:"#1F2A24", terra:"#C8643C", leaf:"#3E8E55", water:"#3B86C8" };

// Areas {x,y,w,h}. Everything an owner draws stays inside its area at EVERY instant, entrances and overshoot included.
S.area = {
  headline: { x:40, y:100,  w:1000, h:300 },
  sub:      { x:40, y:420,  w:1000, h:100 },
  pic:      { x:60, y:560,  w:960,  h:480 },  // pic1, pic2, pic3
  price:    { x:60, y:560,  w:960,  h:480 },  // price moment and end only
  product:  { x:60, y:1080, w:960,  h:560 },  // all moments (hook exception below)
  button:   { x:190, y:1680, w:700, h:140 }
};
S.areaHookProduct = { x:60, y:560, w:960, h:1080 };  // hook only: no picture or price there

// Product: S.pot(g, level) draws inside x -200..200, y -560..0 (0,0 = bottom middle of body, nothing below y=0).
// The pot function has no position or scale of its own; stage does both with g.at.
S.potSize = { w:400, h:560 };                 // product sets S.potBox to this
S.potBase = { x:540, y:1630 };                // normal g.at point
S.potScale = { normal:1, min:0.7, hook:1.4 }; // hook may be bigger; switch back exactly at the hook's end

// Timeline: S.TL[i] = {name, from, to, move}; names hook,p1,p2,p3,price,end. Read it only inside draw, never at load.
S.moment = function (t) { return S.TL.find(m => t >= m.from && t < m.to) || S.TL[S.TL.length - 1]; };
S.IN = 0.4;  // every entrance lasts this long, starting at moment.from

// Words. Each array item is its own g.text line, centred on x=540. No other text anywhere (pictures and product have none).
S.words = {
  hook:  { headline:["SIPPO"], sub:"Forgot to water again?" },
  p1:    { headline:["Waters itself", "for 30 days"] },
  p2:    { headline:["A window shows", "the water"] },
  p3:    { headline:["No battery.", "No plug."] },
  price: { price:"$24" },                        // no headline or sub; the price itself makes the move
  end:   { headline:["SIPPO"], price:"$24", button:"Get yours" }  // the button makes the move
};
S.type = {
  name:   { size:180, y:250 },               // "SIPPO"
  head:   { size:96,  y:[190, 310] },        // two-line headlines
  sub:    { size:60,  y:470 },
  price:  { size:280, y:800 },
  button: { size:64,  x:540, y:1750, w:600, h:120 }
};
// Words: a moment's words are drawn only during that moment (hard cut at .to), and after S.IN they hold still.
// Moves: rise/drop/slide start at most 80 px off the final place (still inside the areas); pop grows from 0.5; fade changes alpha only.
// Text must be on screen from moment.from (alpha may start low).

// Pictures: pic1/2/3 only during p1/p2/p3, inside S.area.pic, flat shapes, no text or digits.
// pic2 shows its own enlarged level gauge; it draws no line or arrow down to the product.
// Stage may animate the water level (0..1) through S.pot; bg is one cream rect.

} catch (e) { ROLE_ERRORS.sheet = e.message; }
try { (() => {
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop" },
  { name: "p1",    from: 3.0,  to: 7.0,  move: "rise" },
  { name: "p2",    from: 7.0,  to: 11.0, move: "slide_left" },
  { name: "p3",    from: 11.0, to: 14.0, move: "drop" },
  { name: "price", from: 14.0, to: 16.5, move: "pop" },
  { name: "end",   from: 16.5, to: 20.0, move: "slide_right" }
];

if (typeof draw === 'function') __d["plan"] = draw;
})(); } catch (e) { ROLE_ERRORS["plan"] = e.message; }
try { (() => {
S.potBox = { w: 400, h: 560 };

S.pot = function (g, level) {
  const L = Math.max(0, Math.min(1, level));
  const innerH = 174;            // window interior height, from y -282 to y -108
  const waterH = innerH * L;

  // Drawn first so the stem's base sits behind the body.
  g.group("plant", () => {
    g.line(0, -300, 0, -470, { stroke: S.col.leaf, width: 12 });
    g.ellipse(-40, -440, 46, 22, { fill: S.col.leaf, turn: -30 });
    g.ellipse(40, -470, 46, 22, { fill: S.col.leaf, turn: 30 });
    g.ellipse(0, -500, 22, 36, { fill: S.col.leaf });
  });

  g.group("body", () => {
    g.rect(-150, -330, 300, 330, { fill: S.col.terra, r: 40 });
  });

  g.group("rim", () => {
    g.rect(-170, -370, 340, 40, { fill: S.col.ink, r: 16 });
  });

  g.group("window", () => {
    g.rect(-44, -290, 88, 190, { fill: S.col.ink, r: 12 });
    g.rect(-36, -282, 72, innerH, { fill: S.col.cream, r: 8 });
  });

  g.group("water", () => {
    if (waterH > 0) {
      g.rect(-36, -108 - waterH, 72, waterH, { fill: S.col.water });
    }
  });
};

if (typeof draw === 'function') __d["product"] = draw;
})(); } catch (e) { ROLE_ERRORS["product"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const ink = S.col.ink, terra = S.col.terra, leaf = S.col.leaf, cream = S.col.cream;
  const OFF = 40;
  const e = S.ease(t, m.from, m.from + S.IN);
  const k = 1 - e;

  // Entrance of a moment's leading words, driven by the moment's move.
  // Words stay at alpha 1 so they are on screen from moment.from.
  function motion(move) {
    const mo = { dx: 0, dy: 0, sc: 1, al: 1 };
    if (move === "rise") mo.dy = k * OFF;
    else if (move === "drop") mo.dy = -k * OFF;
    else if (move === "slide_left") mo.dx = k * OFF;
    else if (move === "slide_right") mo.dx = -k * OFF;
    else if (move === "pop") mo.sc = 0.5 + 0.5 * e;
    return mo;
  }
  const still = { dx: 0, dy: 0, sc: 1, al: 1 };

  // Headline: the name SIPPO in hook and end; two-line headlines in p1, p2, p3.
  if (["hook", "p1", "p2", "p3", "end"].includes(m.name)) {
    g.group("headline", () => {
      if (m.name === "hook") {
        // Leading words of hook: the name SIPPO, popping in.
        const mo = motion(m.move);
        g.at(540 + mo.dx, S.type.name.y + mo.dy, mo.sc, () => {
          g.text(S.words.hook.headline[0], 0, 0, S.type.name.size, { fill: ink, alpha: 1, bold: true });
        });
      } else if (m.name === "end") {
        // The name SIPPO holds still in end.
        g.at(540, S.type.name.y, 1, () => {
          g.text(S.words.end.headline[0], 0, 0, S.type.name.size, { fill: ink, alpha: 1, bold: true });
        });
      } else {
        const mo = motion(m.move);
        const lines = S.words[m.name].headline;
        lines.forEach((line, i) => {
          const y = S.type.head.y[i];
          g.at(540 + mo.dx, y + mo.dy, mo.sc, () => {
            g.text(line, 0, 0, S.type.head.size, { fill: ink, alpha: 1, bold: true });
          });
        });
      }
    });
  }

  // Sub line: only in hook, held still.
  if (m.name === "hook") {
    g.group("sub", () => {
      g.text(S.words.hook.sub, 540, S.type.sub.y, S.type.sub.size, { fill: ink, alpha: 1 });
    });
  }

  // Price: the price itself makes the move in price; it holds still in end.
  if (m.name === "price" || m.name === "end") {
    g.group("price", () => {
      const mo = m.name === "price" ? motion(m.move) : still;
      g.at(540 + mo.dx, S.type.price.y + mo.dy, mo.sc, () => {
        g.text(S.words[m.name].price, 0, 0, S.type.price.size, { fill: terra, alpha: 1, bold: true });
      });
    });
  }

  // Button: only in end; it makes the end's move.
  if (m.name === "end") {
    g.group("button", () => {
      const mo = motion(m.move);
      const b = S.type.button;
      g.rect(b.x - b.w / 2 + mo.dx, b.y - b.h / 2 + mo.dy, b.w, b.h, {
        fill: leaf, r: 60, alpha: 1
      });
      g.text(S.words.end.button, b.x + mo.dx, b.y + mo.dy, b.size, {
        fill: cream, alpha: 1, bold: true
      });
    });
  }
}

if (typeof draw === 'function') __d["words"] = draw;
})(); } catch (e) { ROLE_ERRORS["words"] = e.message; }
try { (() => {
// Pictures: pic1 (p1), pic2 (p2), pic3 (p3). Flat shapes only, no words, no digits.
// Each picture is drawn for its whole moment, from .from up to (not including) .to.

function momentOf(name) {
  return S.TL.find(m => m.name === name);
}

function inMoment(t, name) {
  const m = momentOf(name);
  return t >= m.from && t < m.to;
}

function draw(t, g) {
  // ---------- p1: 30 day dots that fill with water one by one ----------
  if (inMoment(t, "p1")) {
    const m = momentOf("p1");
    const filled = Math.floor(30 * S.ease(t, m.from + 0.4, m.from + 3.6));
    g.group("pic1", () => {
      // solid base panel so the picture is always clearly on screen
      g.rect(150, 600, 780, 420, { fill: S.col.ink, alpha: 0.08, r: 30 });
      for (let i = 0; i < 30; i++) {
        const c = i % 6;
        const r = Math.floor(i / 6);
        const x = 220 + c * 120;
        const y = 660 + r * 80;
        const on = i < filled;
        g.circle(x, y, 34, { fill: on ? S.col.water : S.col.ink });
      }
    });
  }

  // ---------- p2: enlarged level gauge; the water level rises and settles ----------
  if (inMoment(t, "p2")) {
    const m = momentOf("p2");
    const e = S.ease(t, m.from, m.from + 3.2);
    const L = 0.25 + 0.65 * e;
    const innerH = 380;
    const waterH = innerH * L;
    g.group("pic2", () => {
      g.rect(380, 600, 320, 420, { fill: S.col.ink, r: 20 });
      g.rect(400, 620, 280, 380, { fill: S.col.cream, r: 12 });
      g.rect(400, 1000 - waterH, 280, waterH, { fill: S.col.water });
      g.line(340, 700, 370, 700, { stroke: S.col.ink, width: 8 });
      g.line(340, 800, 370, 800, { stroke: S.col.ink, width: 8 });
      g.line(340, 900, 370, 900, { stroke: S.col.ink, width: 8 });
    });
  }

  // ---------- p3: battery and plug, both crossed out ----------
  if (inMoment(t, "p3")) {
    const m = momentOf("p3");
    const e1 = S.ease(t, m.from, m.from + 1.2);
    const e2 = S.ease(t, m.from + 0.2, m.from + 1.4);
    g.group("pic3", () => {
      // battery
      g.rect(200, 680, 200, 120, { fill: S.col.ink, r: 16 });
      g.rect(400, 710, 20, 60, { fill: S.col.ink });
      // plug
      g.rect(660, 690, 160, 120, { fill: S.col.leaf, r: 20 });
      g.rect(690, 620, 16, 70, { fill: S.col.ink });
      g.rect(754, 620, 16, 70, { fill: S.col.ink });
      // crossing lines
      g.line(180, 660, 180 + 240 * e1, 660 + 160 * e1, { stroke: S.col.terra, width: 16 });
      g.line(640, 600, 640 + 220 * e2, 600 + 240 * e2, { stroke: S.col.terra, width: 16 });
    });
  }
}

if (typeof draw === 'function') __d["pictures"] = draw;
})(); } catch (e) { ROLE_ERRORS["pictures"] = e.message; }
try { (() => {
function draw(t, g) {
  const m = S.moment(t);
  const e = S.ease(t, m.from, m.from + S.IN);

  // Pot anchor: the base sits at y 1620, so the whole pot stays inside the product area.
  const BX = 540;
  const BY = 1620;
  const AMP = 20; // entrance travel in px, kept small so the pot stays inside its area

  let s = S.potScale.normal;
  let dx = 0;
  let dy = 0;

  if (m.name === "hook") {
    s = S.potScale.hook;
  }

  if (m.move === "rise") {
    dy = (1 - e) * AMP;
  } else if (m.move === "drop") {
    dy = -(1 - e) * AMP;
  } else if (m.move === "slide_left") {
    dx = (1 - e) * 80;
  } else if (m.move === "slide_right") {
    dx = -(1 - e) * 80;
  } else if (m.move === "pop") {
    if (m.name === "hook") {
      s = S.potScale.hook * (0.5 + 0.5 * e);
    } else {
      s = S.potScale.normal * (0.8 + 0.2 * e);
    }
  }

  let level = 0.8;
  if (m.name === "hook") {
    level = 1.0;
  } else if (m.name === "p1") {
    level = 1.0 - 0.65 * S.ease(t, 3.0, 7.0);
  } else if (m.name === "p2") {
    level = 0.35 + 0.45 * S.ease(t, 7.0, 10.6);
  }

  g.group("bg", () => {
    g.rect(0, 0, 1080, 1920, { fill: S.col.cream });
  });

  g.group("product", () => {
    g.at(BX + dx, BY + dy, s, () => {
      S.pot(g, level);
    });
  });
}

if (typeof draw === 'function') __d["stage"] = draw;
})(); } catch (e) { ROLE_ERRORS["stage"] = e.message; }
video({ timeline: S.TL, draw: (t, g) => { for (const n of ["stage", "pictures", "words"]) if (__d[n]) { try { __d[n](t, g); } catch (e) { ROLE_ERRORS[n] = e.message; } } } });
