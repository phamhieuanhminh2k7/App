S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  {name:'hook', from:0,    to:3,    move:'pop'},
  {name:'p1',   from:3,    to:7,    move:'slide_left'},
  {name:'p2',   from:7,    to:11,   move:'rise'},
  {name:'p3',   from:11,   to:14.5, move:'slide_right'},
  {name:'price',from:14.5, to:17,   move:'pop'},
  {name:'end',  from:17,   to:20,   move:'rise'}
];
// Every role picks the moment with this. Draw nothing in moments where you have no box.
S.at = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
const B = (x,y,w,h) => ({x,y,w,h});
// Boxes are hard limits, also during entrances and animation. bg is the full frame (0,0,1080,1920) and has no box.
const head = B(40,120,1000,340), sub = B(40,1500,1000,140), prod = B(70,640,480,720), pic = B(620,640,400,720);
S.box = {
  hook:  { headline:head, product:B(270,580,540,810), sub:sub },
  p1:    { headline:head, product:prod, pic1:pic, sub:sub },
  p2:    { headline:head, product:prod, pic2:pic, sub:sub },
  p3:    { headline:head, product:prod, pic3:pic, sub:sub },
  price: { product:B(300,220,480,720), price:B(140,1100,800,400) },
  end:   { headline:B(40,100,1000,240), product:B(320,390,440,660), price:B(240,1100,600,320), button:B(190,1500,700,220) }
};
// PRODUCT in local units 400 x 600, drawn with g.at(box.x, box.y, box.w/400, ...). Only the pot role draws it.
S.prod = {
  w:400, h:600,
  plant:{ stem:B(192,70,16,220), leaves:'LEAF ellipses, all inside x 60..340, y 0..270' },
  rim:B(0,280,400,70),                                   // INK
  body:[[25,350],[375,350],[320,600],[80,600]],          // TERRA
  window:B(165,375,70,190),                              // CREAM
  water:{ x:173, w:54, bottom:557, maxH:174 }            // WATER; height = maxH * S.level(t)
};
// Draw order in product: plant, body, rim, window, water.
S.level = t => {
  const n = S.at(t).name;
  if (n === 'p1') return 1 - 0.65 * Math.min(1, Math.max(0, (t - 3.4) / 3));   // drains as the 30 days pass
  return (n === 'p2' || n === 'p3') ? 0.55 : 0.85;
};
// Screen y of the water surface, for pic2 (its pointer/marks sit in its own box, level with this).
S.waterY = (box, t) => box.y + (S.prod.water.bottom - S.prod.water.maxH * S.level(t)) * box.w / S.prod.w;
// pic1, pic2, pic3: shapes only, NO text. pic1's days run from t=3.4 to 6.4 (30 small marks or suns).
// WORDS. One array item = one line, centred in its box (x = 540 for headline and sub).
S.words = {
  headline:{ hook:['SIPPO'], p1:['Waters itself','for 30 days'], p2:['A window shows','the water'], p3:['No battery,','no plug'], end:['SIPPO'] },
  sub:{ hook:'Forgot to water again?', p1:'Just fill it once', p2:'One look and you know', p3:'Nothing to charge' },
  price:'$24', button:'Get your SIPPO'
};
// Sizes: headline 96 bold (SIPPO 170), line spacing 120, INK. sub 60 INK. price 260 (end: 200) bold INK.
// button: TERRA rounded rect filling at most 640 x 160, centred in its box; words 64 bold CREAM.
S.size = { headline:96, name:170, line:120, sub:60, price:260, priceEnd:200, button:64 };
// ENTRANCE, used only by the mover: headline (hook,p1,p2,p3), price (price), button (end). Move = that moment's move.
// Add dx,dy to positions; multiply sizes and offsets from the box centre by s. All words are visible from the moment's first instant.
S.enter = t => {
  const m = S.at(t), p = Math.min(1, Math.max(0, (t - m.from) / 0.4)), q = (1 - p) * (1 - p);
  return { dx: m.move === 'slide_left' ? 18*q : m.move === 'slide_right' ? -18*q : 0,
           dy: m.move === 'rise' ? 30*q : 0,
           s: m.move === 'pop' ? 1 - 0.3*q : 1 };
};
// Everything else (sub, headline in end, price in end, product) appears in place with no entrance.
