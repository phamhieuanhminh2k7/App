S.col = { CREAM:"#F6F1E7", INK:"#1F2A24", TERRA:"#C8643C", LEAF:"#3E8E55", WATER:"#3B86C8" };
S.moments = ["hook","p1","p2","p3","price","end"];   // exact timeline names, also the keys of S.box and S.words

// S.box[moment] has exactly these keys. "pic" is drawn as group pic1 / pic2 / pic3 in p1 / p2 / p3.
S.on = {
  hook:  ["product","headline","sub"],
  p1:    ["product","headline","sub","pic"],
  p2:    ["product","headline","sub","pic"],
  p3:    ["product","headline","sub","pic"],
  price: ["product","price"],                       // no headline: the price itself makes the move
  end:   ["product","headline","price","button"]    // the button (with its words) makes the move
};
// Every box is {x,y,w,h}, x,y = TOP LEFT, and is the RESTING place of everything that group draws.
// All boxes stay inside x 90..990, y 130..1790, at least 50 apart, leaving room for entrances.

// Zones for places (a box lies inside its zone):
S.zone = {
  hook:  { headline:{x:90,y:150,w:900,h:200}, sub:{x:90,y:420,w:900,h:100},  product:{x:90,y:620,w:900,h:1100} },
  point: { headline:{x:90,y:150,w:900,h:120}, sub:{x:90,y:320,w:900,h:90},   pic:{x:90,y:470,w:900,h:600},    product:{x:90,y:1130,w:900,h:640} }, // p1,p2,p3
  price: { product:{x:90,y:200,w:900,h:950},  price:{x:90,y:1240,w:900,h:340} },
  end:   { headline:{x:90,y:150,w:900,h:200}, product:{x:90,y:420,w:900,h:800}, price:{x:90,y:1290,w:900,h:220}, button:{x:190,y:1580,w:700,h:160} }
};

// Art sizes at scale 1. look copies these into S.artBox.{pot,picture1,picture2,picture3}.
S.potSize = { w:400, h:520 };   // whole pot WITH plant: x -200..200, y -520..0; 0,0 = bottom middle of body
S.picSize = { w:750, h:500 };   // each picture: x -375..375, y -250..250, for every k in 0..1
// places: product box keeps w/h = 400/520, h from 400 up. pic box keeps w/h = 750/500.
// motion: product drawn with g.at(box.x+box.w/2, box.y+box.h, box.w/S.potSize.w, ...)
//         picture drawn with g.at(box.x+box.w/2, box.y+box.h/2, box.w/S.picSize.w, ...)

// look: S.art.pot(g, level), level 0..1 = water height; it makes the groups body, rim, window, water, plant
// (not "product"; motion wraps that). picture1..3(g, k) make no groups. Ground is CREAM, so no shape relies on CREAM alone to show.
// picture1 = 30 days passing; picture2 = the water level being read; picture3 = nothing to plug in.
// Any words or numbers inside a picture must be at least 44 high after scaling; better draw none.

S.words = {
  hook:  { headline:"SIPPO",                sub:"Forgot to water again?" },
  p1:    { headline:"30 days of water",     sub:"It waters itself" },
  p2:    { headline:"A window on water",    sub:"See when to refill" },
  p3:    { headline:"No battery, no plug",  sub:"Just fill and go" },
  price: { price:"$24" },
  end:   { headline:"SIPPO", price:"$24", button:"Get yours" }
};
// Text size (places: box h >= size*1.2, box w >= 0.58*size*characters). Text is drawn at the box middle.
S.size = {
  hook:  { headline:170, sub:66 },
  p1:    { headline:78, sub:56 },
  p2:    { headline:78, sub:56 },
  p3:    { headline:78, sub:56 },
  price: { price:280 },
  end:   { headline:150, price:150, button:70 }
};
// Text is INK; price is TERRA; button is a TERRA rounded rect filling its box, with CREAM words.
// motion: entrance offsets are at most 40 px; "pop" grows from 0.8; words are fully shown by 0.4 s and stay until the moment ends.
