**SHARED SHEET** (all seconds are fixed; keep to them exactly)

**Names and layout**
1. Rooms: mess, lab, power, engine, store. Crew: red (impostor), blue, green, yellow, purple. World is 2000x2600.
2. Hub layout: mess in the middle, power LEFT of it, lab above, store below, engine right. Each joins mess by a short corridor, width about 140, overlapping each end by 90-100. Rooms are at least 500x450.
3. The corridor id "door" is straight, joins mess and power, and is the ONLY way into power.
4. Power vent: inside power, at least 300 from the door rectangle. Engine vent: inside engine.
5. Keep routes short: mess centre to any room centre is at most 900 units.

**Timeline**

6. 0.0-1.0: all five stand in mess, at least 100 apart.
7. From 1.0: blue and red go to power (both well inside, clear of the door, by 7.0). Green goes to lab. Yellow and purple go together to store.
8. Task: green, lab, t0 = 4.0, t1 = 7.2.
9. Door shut: from 8.5 to 12.0. No living circle touches the door rectangle then, including the parts that overlap mess and power.
10. Kill: t = 9.5, red kills blue, deep in power, red about 100 from blue. Blue's last position is at or before 9.5, and he never moves again.
11. Red walks to the power vent and jumps (jump:true) to the engine vent at t = 11.0. He stays in engine until the meeting.
12. Yellow and purple walk back to mess and wait just outside the door (not touching it) by 12.0. After 12.0 yellow enters power.
13. Report: t = 13.0, by yellow, who is inside power within 180 of the body.
14. Meeting: t = 14.5 in mess. All four living jump there (jump:true at 14.5), stand at least 100 apart and stay still to 20.0.
15. Votes: green 15.2 for red; yellow 15.8 for red; purple 16.4 for red; red 17.0 for green.
16. Ejection: t = 18.0, red. He stays where he stands.

**Company and spacing**

17. From 4.0 to 14.5 purple stays 110-220 from yellow, including on corners and at the jump.
18. Two crew standing still are always at least 90 apart. Speed is at most 450, except jumps.

**Camera**

19. 0.0: wide, whole ship (zoom about 0.45).
20. Close on green (zoom at least 1.0) for 4.5-6.0. Then move to red.
21. From 7.5 to 11.0 red is on screen at every moment, zoom at least 0.9 (this covers the kill).
22. At 13.0: zoom at least 0.9, with yellow and the body on screen. Glide to mess from 13.3, arriving by 14.5. Show all four living until 20.0.
23. **Top band:** whenever a label is up (see 25), no living crew circle or body that is within the frame may reach above screen y = 360.

**Looks and words**

24. A crew member and body fit within radius 40. Room names are drawn inside their rooms.
25. Labels, all at y = 220, size 64:
    - "BLUE WAS KILLED", 9.6-11.2
    - "BODY FOUND", 13.1-14.6
    - "RED WAS THE IMPOSTOR", 18.2-20.0