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
