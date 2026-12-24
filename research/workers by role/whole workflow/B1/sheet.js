S.col = {bg:'#f6efe2', ground:'#c9b79c', bank:'#2f5fb3', bankDark:'#1d3d78', mia:'#e8543f', people:'#7a6f86', money:'#2e9e5b', paper:'#fffaf0', ink:'#1f1b24'};
// Layout, top to bottom: labels, then money in the sky, then bank and people on the ground.
S.ground = 1240;
S.zone = {
  labels: {x0:40, y0:90, x1:1040, y1:420},   // text only
  money:  {x0:40, y0:440, x1:1040, y1:720},  // sky band above the roof: loans, houses, shops, central bank, protection
  bank:   {x0:40, y0:730, x1:600, y1:1240},  // whole building, including roof
  people: {x0:610, y0:930, x1:1040, y1:1360} // Mia and the queue, right of the bank
};
S.door = {x:500, y:1240};                    // bottom centre of the door, on the right side of the facade
S.vault = {x:90, y:990, w:290, h:200};       // cash store: a cutaway window on the facade, left of the door
S.mia = {x:700, y:1240, h:260};              // y = feet; her home spot, nearest the door
// bank: draws the empty/filling store inside S.vault, including the stacks of cash that stay in it.
// money: draws only cash that travels or leaves. It may pass over the bank between S.vault and the sky band,
//        and between S.door / Mia's hands and the vault; it must not leave static art on the facade.
// money: the protection (shield, central bank) stays in the money band; do not cover Mia or the labels.
// people: the queue starts at S.door and runs right; extra rows go lower (y 1240..1360), never left over the bank.
// people: others are smaller or equal to Mia and use S.col.people; only Mia uses S.col.mia.
// people: Mia stays visible and unhidden at all times; when she deposits she may step to S.door.
// Coins and notes use S.col.money; no role except labels writes words or numbers (no signs on the bank).
