**SHARED SHEET** (all times in seconds; if you need another number, stay consistent with these)

**Names**
- Rooms: `mess` MESS, `lab` LAB, `power` POWER, `engine` ENGINE, `store` STORE.
- Crew: red (impostor), blue, green, yellow, purple. Radius 40.

**Layout agreement** (map picks the exact numbers)
- mess is top middle, power middle left, lab middle right, engine bottom left, store bottom right.
- Corridors: mess–power, mess–lab, power–engine, engine–store, lab–store.
- power is wholly in the left half, with two separate doors (up to mess, down to engine).
- Every room is at least 450×400. mess is big enough for five crew spaced well over 80 apart.
- Walking distances: mess to power, lab or store (via lab) must be walkable in the times below at 500 units/s or less.

**Timeline**

| t | What happens |
|---|---|
| 0.0 | All five stand in mess |
| 0.5 | All leave |
| by 4.0 | green at the task spot in lab |
| 4.0–7.5 | green does the task (middle 5.75) and stands still |
| by 7.5 | red and blue are in power; yellow is in engine; purple is in store |
| 9.0 | **Kill** in power. red stands 90–120 from blue. blue never moves again |
| 9.4–11.0 | red leaves by the **upper** door (toward mess), fully out of power by 11.0 |
| 12.0 | **Report**: yellow, coming from engine by the **lower** door, is inside power, 90–200 from the body |
| 13.5 | **Meeting**: red, green, yellow and purple jump (`"jump":true`) to spots in mess and stand still until 20. blue's body stays in power |
| 14.5, 15.0, 15.5, 16.0 | Votes: green→red, yellow→red, purple→red, red→green |
| 17.5 | **Ejection** of red (he stays standing at his spot) |

**Who is where**
- Only red and blue are ever in power before 11.0. yellow enters it no earlier than 11.0. green and purple never enter it.
- Any two crew standing still (the body included) are at least 80 apart.

**Camera and words**
- 0.0: wide, all rooms on screen.
- About 4.5–7.0: close on green in lab (zoom ≥ 0.9).
- About 8.4–12.5: close on power for the kill and the finding (zoom ≥ 0.9).
- 13.5–20: mess, with all four living on screen.
- The view centre moves at most 1500 units/s.
- Labels: kill 9.2–10.8; "BODY FOUND" 12.1–13.4; "RED WAS THE IMPOSTOR" 17.8–20.0. None may cover the crew or body concerned.