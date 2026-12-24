S.col = {
  bg: "#F4EBD9", ground: "#C9B79A",
  bank: "#c8453c",      // bank building ONLY
  bankDark: "#8a2a25",  // bank's door, store frame, cracks
  mia: "#E4572E",       // Mia's clothes ONLY
  people: "#6B5B7B",    // everyone else
  money: "#2E9E5B",     // coins, notes, cash stacks
  paper: "#FFFDF7", ink: "#1E1B18"
};
S.zone = {
  bank:   { x0: 60,  y0: 440,  x1: 660,  y1: 1000 }, // left and middle
  money:  { x0: 690, y0: 440,  x1: 1040, y1: 1000 }, // right column: houses, business, protection, central cash
  people: { x0: 40,  y0: 1010, x1: 1040, y1: 1360 }, // pavement in front of the bank; heads stay below y 1010
  labels: { x0: 40,  y0: 90,   x1: 1040, y1: 420 }
};
// Only MOVING money may cross zones (Mia -> door -> store, store -> right column, right -> store).
S.mia = { x: 170, y: 1310, h: 280 };          // y = her feet; her starting place, left of the queue
S.door = { x: 360, y: 1000 };                 // bottom centre of the door; door about 100 wide, 110 high
S.vault = { x: 200, y: 680, w: 320, h: 190 }; // x,y = top left; cash store seen as a window above the door
S.ground = 1000;                              // base of bank and houses; pavement lies below it
// The queue starts just below the door and runs to the right along the pavement.
