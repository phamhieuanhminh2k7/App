S.col = {
  bg: "#F6EFE2", ground: "#C9BBA3",
  bank: "#c8453c",      // bank building ONLY; nobody else uses this blue
  bankDark: "#8a2a25",  // bank's door, roof edge, cash store frame
  mia: "#E4572E",       // Mia only
  people: "#6B6F7B",    // everyone else
  money: "#2E9E5B",     // notes, coins, cash
  paper: "#FFFDF7", ink: "#1E2229"
};
S.zone = {
  bank:   { x0: 60,  y0: 440,  x1: 660,  y1: 1045 },
  money:  { x0: 690, y0: 440,  x1: 1040, y1: 1045 }, // resting place of houses, shield, central bank
  people: { x0: 40,  y0: 1055, x1: 1040, y1: 1360 }, // street in front of the bank
  labels: { x0: 40,  y0: 90,   x1: 1040, y1: 420 }
};
// Only moving money may cross zones (Mia <-> store <-> loans). It must not stop on a face or on the store's contents.
S.ground = 1045; // foot of the bank and houses; the street runs below it
S.mia = { x: 170, y: 1340, h: 270 };   // start spot, y = feet; the queue forms to the right of the door
S.door = { x: 360, y: 1045 };          // bottom centre of the door; door at most 180 wide, 130 high
S.vault = { x: 180, y: 660, w: 360, h: 230 }; // window into the cash store on the bank front, above the door
