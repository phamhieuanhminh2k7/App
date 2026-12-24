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
