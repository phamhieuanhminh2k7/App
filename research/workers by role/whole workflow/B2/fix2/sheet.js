S.col = {bg:'#f4efe4', ground:'#c9b994', bank:'#c8453c', bankDark:'#8a2a25', mia:'#e2553d', people:'#6b6f7b', money:'#2e9e5b', paper:'#fffaf0', ink:'#1b1b22'};

S.ground = 1180; // street line; bank, Mia, the queue and houses stand on it

S.zone = {
  labels: {x0:40,  y0:90,   x1:1040, y1:420},  // text only; nobody else draws here
  bank:   {x0:40,  y0:440,  x1:620,  y1:1180}, // building, door and cash store, left side
  money:  {x0:640, y0:440,  x1:1040, y1:940},  // right side, above people: bakery, loans, sold assets, central bank, protection
  people: {x0:40,  y0:950,  x1:1040, y1:1360}  // Mia and queue, in front of the bank's base; heads stay below y 950
};
// Money may also travel across the bank zone (deposit: Mia to vault or door; payouts: vault to door to people; loan: vault to bakery).
// Houses and the bakery are drawn by money, inside zone.money, with their base at y 940.

S.door = {x:500, y:1180}; // bottom centre of the door, 140 wide x 220 high; queue head stands here

S.vault = {x:90, y:760, w:300, h:220}; // top-left and size: a window into the cash store, drawn by bank
// bank draws the cash inside the vault (10 of 100 kept, emptying, refilling); money draws only cash outside or in transit.
// People pass in front of the vault's lower edge at most: keep vault content readable above y 950.

S.mia = {x:760, y:1330, h:330}; // home spot; feet at y. She may walk to the door or queue and return.
// The queue starts at S.door.x and runs rightward, feet y 1210..1300; others are shorter than or equal to Mia (h 260..320).
// Draw order: bank, money, people, then labels (drawTop) on top.
// Keep the far right x 660..1040, y 950..1010 clear of tall money shapes: heads are there.
