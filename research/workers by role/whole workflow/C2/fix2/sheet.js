S.col = {bg:'#f4ecdc', ground:'#c9b99a', bank:'#c8453c', bankDark:'#8a2a25', mia:'#e8543f', people:'#6b6577', money:'#2e9e5b', paper:'#fffaf0', ink:'#1f1b2d'};
// Canvas 1080x1920. y grows downward. Zones are x 40..1040, y 90..1360.
S.zone = {
  labels: {x0:40,  y0:90,  x1:1040, y1:420},  // text only, drawTop; nobody else draws here
  money:  {x0:40,  y0:440, x1:1040, y1:700},  // sky band: loans, houses, central bank, protection
  bank:   {x0:40,  y0:720, x1:620,  y1:1140}, // building, door, cash store
  people: {x0:40,  y0:1150,x1:1040, y1:1360}  // Mia and queue, standing on the ground
};
S.ground = 1340;                              // ground line; feet of everyone; bank base sits at 1140 on a plinth down to here
S.door = {x:500, y:1140};                     // bottom centre of the door (bank draws it); queue heads here
S.vault = {x:110, y:920, w:260, h:180};       // top-left + size; cash store inside the bank facade
// bank: draws the vault frame and the cash stack in it (stored cash only). Plinth/steps may fill y 1140..1340 for x 40..620.
// money: draws coins/notes only when MOVING or outside the vault; they may fly over the bank to reach S.vault or S.door.
// money: houses, sold-off things and central bank go in the money band, or x 660..1040, y 720..1140 (free space beside the bank).
S.mia = {x:700, y:1340, h:190};               // y = her feet; Mia stays within the people zone, visible always
// people: others are no taller than 170; the queue runs from below S.door rightward (x 500..1040), skipping a gap around Mia.
// people: draw no money in hands; money role draws it (Mia's hand is about x 740, y 1240).
