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
