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
