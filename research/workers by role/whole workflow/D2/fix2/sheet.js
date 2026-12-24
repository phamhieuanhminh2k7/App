S.col = {bg:'#FFF4E0', ground:'#C9B08A', bank:'#c8453c', bankDark:'#8a2a25', mia:'#E8553D', people:'#7A6C8F', money:'#2FA36B', paper:'#FFFFFF', ink:'#1F2233'};
S.ground = 1180; // ground line: bank, Mia and queue stand on it
S.zone = {
  labels: {x0:40,  y0:90,   x1:1040, y1:420},  // only labels draw here
  bank:   {x0:40,  y0:560,  x1:560,  y1:1180}, // building, door, cash store; all stay inside
  people: {x0:420, y0:930,  x1:1040, y1:1360}, // Mia and queue; x<560 only at the door, below y 930
  money:  {x0:40,  y0:430,  x1:1040, y1:1360}  // money flies; see notes below
};
// Money zone use, so it does not cover others:
//  - loans, houses, businesses, central bank, protection: x 600..1040, y 430..900 (free sky, right of bank)
//  - coins/notes may cross the bank to reach S.vault or S.door, but do not rest on faces
//  - sold-off items and losses: x 40..400, y 1200..1360 (below ground, left)
//  - the protection shield sits in the right sky; it never covers the bank or people
S.door = {x:460, y:1180};  // x = centre of door, y = its bottom; door about 110 wide, 190 tall
S.vault = {x:90, y:930, w:270, h:220}; // cash store, top-left x,y; seen as a cutaway on the bank front
// bank draws the store and the cash stack INSIDE S.vault (how full it is); money draws only moving coins/notes
S.mia = {x:900, y:1180, h:240}; // her home spot and size; y = feet. She may walk left to the queue
// Queue: starts just right of S.door (x about 540) and grows rightward, feet on y 1180..1300
// Others are smaller than or equal to Mia (h 190..230) and never use the mia colour
// Money given to or by Mia starts/ends at (S.mia.x, S.mia.y - S.mia.h*0.5)
// bank: its biggest filled form is in S.col.bank; no text or numbers (labels draws all of them)
