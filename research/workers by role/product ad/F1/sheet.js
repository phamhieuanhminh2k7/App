// SHARED SHEET: every box is {x,y,w,h} top-left. Boxes in one moment never overlap.
S.col = {CREAM:"#F6F1E7", INK:"#1F2A24", TERRA:"#C8643C", LEAF:"#3E8E55", WATER:"#3B86C8"};
S.area = {x0:40, x1:1040, y0:80, y1:1840};
S.product = {w:440, h:550}; // ratio 0.8, same in every moment (plant included in h)
S.size = {headline:64, sub:48, price:160, name:120, button:56}; // all words >= 44 high

// Timeline: 0.0 to 20.0, no gap, no overlap. Neighbours never share a move.
S.TL = [
  {name:"hook",  from:0,    to:3,    move:"pop"},
  {name:"p1",    from:3,    to:6.5,  move:"rise"},
  {name:"p2",    from:6.5,  to:10,   move:"slide_left"},
  {name:"p3",    from:10,   to:13.5, move:"drop"},
  {name:"price", from:13.5, to:16.5, move:"slide_right"},
  {name:"end",   from:16.5, to:20,   move:"fade"}
];

// Words (price is always $24, name always SIPPO, no other price numbers)
S.words = {
  hook:  {headline:"Forget to water?", sub:"SIPPO"},
  p1:    {headline:"waters itself for 30 days", sub:"Water is stored in the pot."},
  p2:    {headline:"a window shows the water", sub:"Read the level through the window."},
  p3:    {headline:"no battery, no plug", sub:"Nothing to charge or plug in."},
  price: {price:"$24"},
  end:   {headline:"SIPPO", price:"$24", button:"Buy now"}
};

// Boxes per moment. Only groups on screen in that moment are listed.
// Product (incl. body, rim, window, water, plant) lives inside its product box.
S.box = {
  hook: {
    product:  {x:320, y:260, w:440, h:550},
    headline: {x:60,  y:860, w:960, h:110},
    sub:      {x:340, y:1000, w:400, h:80}
  },
  p1: {
    product:  {x:60,  y:200, w:440, h:550},
    pic1:     {x:540, y:200, w:480, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80}
  },
  p2: {
    product:  {x:580, y:200, w:440, h:550},
    pic2:     {x:60,  y:200, w:480, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80}
  },
  p3: {
    product:  {x:320, y:200, w:440, h:550},
    headline: {x:60,  y:820, w:960, h:110},
    sub:      {x:60,  y:960, w:960, h:80},
    pic3:     {x:240, y:1060, w:600, h:500}
  },
  price: {
    product:  {x:60,  y:300, w:440, h:550},
    price:    {x:540, y:600, w:480, h:200}
  },
  end: {
    product:  {x:320, y:220, w:440, h:550},
    headline: {x:60,  y:800, w:960, h:130},
    price:    {x:340, y:960, w:400, h:200},
    button:   {x:280, y:1220, w:520, h:130}
  }
};
