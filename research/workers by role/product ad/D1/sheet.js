// SIPPO shared sheet. Screen is 1080x1920, x right, y down. Every box is {x, y, w, h} with x,y = TOP LEFT.
S.col = { CREAM: "#F6F1E7", INK: "#1F2A24", TERRA: "#C8643C", LEAF: "#3E8E55", WATER: "#3B86C8" };
S.moments = ["hook", "p1", "p2", "p3", "price", "end"]; // names only; the clock role sets S.TL = [{name, from, to, move}]

// PLACES: S.box[moment][key]. Exactly these keys per moment, no others. The key "pic" is drawn as group pic1 (p1), pic2 (p2), pic3 (p3).
S.onScreen = {
  hook:  ["product", "headline", "sub"],
  p1:    ["product", "headline", "sub", "pic"],
  p2:    ["product", "headline", "sub", "pic"],
  p3:    ["product", "headline", "sub", "pic"],
  price: ["product", "price"],
  end:   ["product", "headline", "price", "button"]
};
S.area = { x1: 130, y1: 170, x2: 950, y2: 1750 }; // every box stays wholly inside (leaves room for entrances)
S.gap = 90; // least empty space between any two boxes of one moment
S.minBox = { // least box sizes
  product: { w: 400, h: 560 }, headline: { w: 820, h: 110 }, sub: { w: 720, h: 80 },
  pic: { w: 600, h: 440 }, price: { w: 440, h: 250 }, button: { w: 600, h: 150 }
};
// In "end" the headline is the big name SIPPO: its box there (and in hook) is at least 170 high.

// LOOK: S.art and S.artBox = { pot:{w,h}, picture1:{w,h}, picture2:{w,h}, picture3:{w,h} }
S.potSize = { w: 400, h: 560 }; // artBox.pot. At scale 1 ALL of the pot (plant too) lies in x -200..200, y -560..0
S.picSize = { w: 600, h: 440 }; // artBox.picture1..3. ALL drawing lies in x -300..300, y -220..220, at every k
// pot(g, level): level 0..1. It makes the groups body, rim, window, water, plant, but NOT the outer "product" group.
// picture1..3(g, k): no outer pic group. No words or digits in any art. Art never draws outside its size.
// picture1 = 30 days passing; picture2 = the level in a window being read; picture3 = no plug and no battery needed.

// MOTION: fit art into its box: s = Math.min(box.w / artBox.w, box.h / artBox.h)
//   product: g.at(box.x + box.w/2, box.y + box.h, s, ...)   (bottom middle)
//   picture: g.at(box.x + box.w/2, box.y + box.h/2, s, ...) (middle)
//   words and price: centred on the box middle. Button: a rounded rect filling its box, label in its middle.
S.words = {
  hook:  { headline: "SIPPO", sub: "Plant dying again?" },
  p1:    { headline: "Water for 30 days", sub: "It waters itself" },
  p2:    { headline: "A window for water", sub: "See when to refill" },
  p3:    { headline: "No battery, no plug", sub: "Nothing to charge" },
  price: { price: "$24" },
  end:   { headline: "SIPPO", price: "$24", button: "Get your SIPPO" }
};
S.size = { name: 150, headline: 72, sub: 52, price: 220, button: 56 }; // name = the SIPPO headline
// Colours: ground CREAM; words INK; price TERRA; button fill LEAF with CREAM label.

// ENTRANCE: only ONE thing makes the moment's move: the headline; in "price" the price; in "end" the button.
// It moves during the first 0.4 s of the moment. Everything else stands still in place from the moment's start.
S.enter = { dur: 0.4, dist: 80, popFrom: 0.8 };
// rise: starts dist BELOW; drop: dist ABOVE; slide_left: dist to the RIGHT; slide_right: dist to the LEFT;
// pop: scale popFrom -> 1, no overshoot; fade: alpha 0 -> 1, no movement. Nothing else changes size or place on entry.
// Things of one moment are drawn only while that moment runs (the last moment includes t = 20).
