S.col = {
  bg: "#F6EFE2",       // sky / page
  ground: "#D9C7A3",   // pavement from S.ground downward
  bank: "#2F6BD8",     // main bank building fill only
  bankDark: "#173A7A", // bank roof, columns, door, vault frame
  mia: "#E4572E",      // Mia only, nobody else wears it
  people: "#6B6F7B",   // all other people
  money: "#2E9E5B",    // coins, notes, cash
  paper: "#FFFFFF",    // label cards, vault inside
  ink: "#1C1F2A"       // outlines and text
};
S.zone = {
  bank:   {x0: 440, y0: 440, x1: 1040, y1: 1040}, // building, roof to base
  money:  {x0: 40,  y0: 440, x1: 410,  y1: 1020}, // left side: borrowers, sold things, central bank, protection
  people: {x0: 40,  y0: 1055, x1: 1040, y1: 1360}, // Mia and queue, in front of the bank
  labels: {x0: 40,  y0: 90,  x1: 1040, y1: 420}
};
// Mia's starting spot, left of the queue. h = feet to top of head. Others stay shorter or equal.
S.mia = {x: 220, y: 1340, h: 270};
// Bottom centre of the bank door. Queue starts just below it and trails down and to the left.
S.door = {x: 740, y: 1040};
// Cash store (x,y = top left): a cutaway on the bank front, left of the door. "bank" draws the store and its cash pile.
S.vault = {x: 490, y: 780, w: 170, h: 200};
S.ground = 1040; // bank base and horizon; people's feet are lower (nearer the viewer)
// "money" draws only moving or outside money, never the pile inside S.vault.
// Money paths may cross zones while moving: start or end at S.vault (centre), S.door, or Mia's hand
// (about S.mia.x + 60, S.mia.y - 120, if she is at her starting spot). Nothing moving rises above y 440.
// Things that stay still remain inside their own zone.
