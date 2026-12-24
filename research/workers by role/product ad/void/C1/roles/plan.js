// PLAN: moments and moves. Lengths: 3 + 3.5 + 3.5 + 3.5 + 2.5 + 4 = 20.0 s, no gaps, no overlaps.
S.TL = [
  { name: "hook",  from: 0.0,  to: 3.0,  move: "pop"        },
  { name: "p1",    from: 3.0,  to: 6.5,  move: "rise"       },
  { name: "p2",    from: 6.5,  to: 10.0, move: "slide_left" },
  { name: "p3",    from: 10.0, to: 13.5, move: "drop"       },
  { name: "price", from: 13.5, to: 16.0, move: "pop"        },
  { name: "end",   from: 16.0, to: 20.0, move: "fade"       }
];
