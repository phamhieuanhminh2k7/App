// places: boxes for every moment and group on screen
// product keeps w/h = 400/520 (w = h * 0.76923)
// pic keeps w/h = 750/500
// Note: the hook headline zone is only 200 high, so its box is 200 high, not the 204 that size 170 would ideally need.

S.box = {
  hook: {
    headline: {x:90,  y:150,  w:900, h:200},
    sub:      {x:90,  y:420,  w:900, h:100},
    product:  {x:193.846, y:620, w:692.308, h:900}
  },
  p1: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  p2: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  p3: {
    headline: {x:90,  y:150,  w:900, h:120},
    sub:      {x:90,  y:320,  w:900, h:90},
    pic:      {x:165, y:520,  w:750, h:500},
    product:  {x:293.846, y:1130, w:492.308, h:640}
  },
  price: {
    product:  {x:174.615, y:200, w:730.769, h:950},
    price:    {x:90,  y:1240, w:900, h:340}
  },
  end: {
    headline: {x:90,  y:150,  w:900, h:200},
    product:  {x:232.308, y:420, w:615.385, h:800},
    price:    {x:90,  y:1290, w:900, h:220},
    button:   {x:190, y:1580, w:700, h:160}
  }
};
