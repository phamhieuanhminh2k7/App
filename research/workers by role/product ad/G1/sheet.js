S.col = { CREAM:'#F6F1E7', INK:'#1F2A24', TERRA:'#C8643C', LEAF:'#3E8E55', WATER:'#3B86C8' };
S.TL = [
  { name:'hook',  from:0,    to:3.2,  move:'drop' },
  { name:'p1',    from:3.2,  to:7.2,  move:'slide_left' },
  { name:'p2',    from:7.2,  to:11.2, move:'rise' },
  { name:'p3',    from:11.2, to:14.6, move:'slide_right' },
  { name:'price', from:14.6, to:17,   move:'pop' },
  { name:'end',   from:17,   to:20,   move:'rise' }
];
// Current moment at t (includes from, excludes to; t=20 is end). Use this in every file.
S.moment = t => S.TL.find(m => t >= m.from && t < m.to) || S.TL[5];
// The one entrance move: over the first 0.4 s of a moment. Add dx,dy to positions, multiply sizes by k.
// Used by headline (hook,p1,p2,p3), price (moment price), button (moment end). No alpha change needed.
S.enter = t => {
  const m = S.moment(t), p = Math.max(0, Math.min(1, (t - m.from) / 0.4)), q = Math.pow(1 - p, 3);
  return {
    dx: m.move === 'slide_left' ? 60*q : m.move === 'slide_right' ? -60*q : 0,
    dy: m.move === 'rise' ? (m.name === 'end' ? 24 : 45)*q : m.move === 'drop' ? -45*q : 0,
    k: m.move === 'pop' ? 1 - 0.4*q : 1
  };
};
const head = {x:40,y:100,w:1000,h:260}, sub = {x:40,y:390,w:1000,h:120};
const left = {x:80,y:700,w:500,h:750}, right = {x:620,y:700,w:420,h:750};
// Every shape and word stays inside its owner's box at every t, animation included.
S.box = {
  hook:  { headline:head, sub:sub, product:{x:240,y:640,w:600,h:900} },
  p1:    { headline:head, sub:sub, product:left, pic1:right },
  p2:    { headline:head, sub:sub, product:left, pic2:right },
  p3:    { headline:head, sub:sub, product:left, pic3:right },
  price: { product:{x:290,y:180,w:500,h:750}, price:{x:40,y:1080,w:1000,h:440} },
  end:   { headline:head, product:{x:340,y:400,w:400,h:600}, price:{x:40,y:1060,w:1000,h:280}, button:{x:190,y:1420,w:700,h:220} }
};
for (const k in S.box) S.box[k].bg = {x:0,y:0,w:1080,h:1920};
// Product is drawn in local units 400 x 600: g.at(box.x, box.y, box.w/400, ...).
// Plant y 0..300, rim y 290..345, body y 345..600. Body and rim TERRA, plant LEAF, window CREAM with INK edge.
S.product = { w:400, h:600, window:{x:170,y:380,w:60,h:180} };
// Water level 0..1: water fills the window from its bottom, height = window.h * level. pot and pic2 both use this.
S.level = t => {
  const m = S.moment(t);
  if (m.name === 'p1') return 0.95 - 0.7 * Math.max(0, Math.min(1, (t - m.from - 0.4) / 3));
  return m.name === 'p2' ? 0.6 : 0.85;
};
// Words: bold, x = box middle, y = box middle (plus dx,dy). headline and sub in INK.
// headline draws nothing in price; sub draws only in hook, p1, p2, p3, static for the whole moment.
S.words = {
  headline: { hook:'SIPPO', p1:'30 days', p2:'A window', p3:'No battery', end:'SIPPO' },
  headSize: 150,  // end headline is static (no move)
  sub: { hook:'Forgot to water again?', p1:'It waters itself', p2:'It shows the water', p3:'No plug. No wires.' },
  subSize: 68,
  price: '$24',
  priceSize: { price:300, end:200 },  // price in TERRA; static in end
  button: 'Get yours',
  buttonSize: 80  // button rect 640 x 160 TERRA, r 80, centred in its box; words CREAM
};
// Pictures: no words. pic1: 30 day squares (5 x 6) filling one by one during p1.
// pic2: enlarged gauge showing S.level(t), with a marker pointing at the water line.
// pic3: unplugged plug and cord, crossed out. pic2 and pic3 stay inside box "right".
