S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  {name:'hook',  from:0,  to:3,  move:'pop'},
  {name:'p1',    from:3,  to:7,  move:'slide_left'},
  {name:'p2',    from:7,  to:11, move:'rise'},
  {name:'p3',    from:11, to:15, move:'slide_right'},
  {name:'price', from:15, to:17, move:'pop'},
  {name:'end',   from:17, to:20, move:'rise'}
];
// Every role: find the moment with from <= t < to (t=20 counts as end); u = t - from. Draw nothing in moments where you have no box.
S.moment = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
// Each owner stays inside S.box[moment][group] at EVERY instant, entrances included. No tweening between moments: switch at the boundary.
const B = (x,y,w,h) => ({x,y,w,h});
const head = B(60,100,960,220), sub = B(60,340,960,100), bg = B(0,0,1080,1920);
S.box = {
  hook:  { bg, headline:head, sub, product:B(290,600,500,750) },
  p1:    { bg, headline:head, sub, product:B(330,500,420,630), pic1:B(90,1200,900,580) },
  p2:    { bg, headline:head, sub, product:B(80,560,600,900), pic2:B(710,560,310,900) },
  p3:    { bg, headline:head, sub, product:B(330,500,420,630), pic3:B(90,1200,900,580) },
  price: { bg, product:B(320,220,440,660), price:B(90,1000,900,500) },
  end:   { bg, headline:head, product:B(330,380,420,630), price:B(90,1080,900,300), button:B(190,1460,700,240) }
};
// PRODUCT (pot only): local 400 x 600 units, drawn with g.at(b.x, b.y, b.w/400, ...). Identical in all moments.
S.prod = {
  w:400, h:600,
  // plant (LEAF): stem and leaves within x 80..320, y 10..250
  rim: B(30,240,340,60),                              // INK, r 14
  body: [[50,300],[350,300],[310,600],[90,600]],      // TERRA
  window: B(170,335,60,220),                          // INK frame, r 12
  glass: B(178,343,44,204)                            // CREAM; water (WATER) fills it from the bottom, height 204*level
};
// Water level 0..1. pot draws it; pic1 and pic2 may read it to stay in step.
S.level = t => {
  const m = S.moment(t), u = t - m.from;
  if (m.name === 'p1') return 1 - 0.8 * Math.min(1, Math.max(0, (u - 0.4) / 3));  // 30 days pass from u=0.4 to u=3.4
  if (m.name === 'p2') return 0.55;
  return 1;
};
// In p2 (product scale 1.5): glass spans screen x 347..413, y 1074.5..1380.5; water surface y = 1380.5 - 306*S.level(t). Product's right edge is x 680.
// WORDS. Headline: x 540, y 210, bold INK, size as given; on screen for the whole moment.
S.headline = {
  hook:{text:'SIPPO', size:160}, p1:{text:'Waters itself for 30 days', size:60},
  p2:{text:'A window shows the water', size:60}, p3:{text:'No battery, no plug', size:76},
  end:{text:'SIPPO', size:160}
};
// Headline move in the first 0.4 s (hook, p1, p2, p3): pop = size grows; slide_left = starts x+60, ends 540; rise = starts y+60; slide_right = starts x-60.
// In end the headline is still (the button makes the move, rising from y+60 within its box). In price the price itself pops.
// Sub: x 540, y 390, size 56, INK, still, whole moment.
S.sub = { hook:'Forgot to water again?', p1:'Fill it once. Relax.', p2:'Know when to refill.', p3:'Nothing to charge.' };
S.price = '$24';      // price: size 300 in price, 220 in end; TERRA bold, centred in its box
S.button = 'Get yours'; // TERRA rounded rect with CREAM bold words, size 76
// PICTURES: flat shapes in the palette, moving through the moment, inside their own box.
// pic1: 30 small day tiles (e.g. 6 x 5) filling one by one, u 0.4..3.4. No changing numbers or text.
// pic2: a pointer/marker and level marks beside the product reading the water surface; any words are still, size >= 44, whole moment.
// pic3: a plug with cord and a battery, each struck through (moving strokes); no words needed.
