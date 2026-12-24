S.col = {
  bg: '#FFF4E0', ground: '#D9C4A0',
  bank: '#c8453c',      // bank building's main fill; nobody else uses this blue
  bankDark: '#8a2a25',
  mia: '#E8503A',       // Mia only
  people: '#6B5B8A',    // the others only
  money: '#2FA66A',     // coins, notes, cash in the vault
  paper: '#FFFFFF', ink: '#1E1E28'
};
S.ground = 1120;        // bank base, Mia's feet and the queue all stand on this line
S.zone = {
  bank:   {x0: 40,  y0: 440, x1: 600,  y1: 1120}, // whole building, roof to ground
  people: {x0: 560, y0: 830, x1: 1040, y1: 1140}, // Mia and the queue
  money:  {x0: 620, y0: 440, x1: 1040, y1: 800},  // loans, house, business, central bank, protection
  labels: {x0: 40,  y0: 90,  x1: 1040, y1: 420}   // text and numbers only here
};
S.door = {x: 510, y: 1120};   // x = door centre, y = door bottom; door about 110 wide, 210 high
S.vault = {x: 90, y: 800, w: 310, h: 260};  // top-left corner; a window into the bank's cash
S.mia = {x: 640, y: 1120, h: 270};  // x = centre, y = feet; home spot and head of the queue
// Queue: starts at Mia's spot by the door and grows RIGHT, feet on S.ground, others h 210..250,
// all inside x <= 1040. When Mia "joins the line" she may stand a few places back.
// Cash IN the vault (filling, emptying): bank role only. Money role never draws inside S.vault.
// Money in flight may leave its zone: Mia <-> door <-> vault, vault -> loan house/business,
// central bank -> vault. It starts or ends at the vault's right edge (x 400, y 930).
// Flying money stays below y 440 and clear of Mia's face. Resting objects stay in zone.money.
// Below y 1140 to 1360: plain ground; money role may show assets sold off there.
// No role except labels writes words or digits (coins and notes carry none).
