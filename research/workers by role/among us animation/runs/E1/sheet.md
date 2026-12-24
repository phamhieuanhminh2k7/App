**SHARED SHEET** (world 2000x2600, x right, y down, times in seconds, video 0..20; all coordinates are centres unless marked as rectangles)

1. Ids: rooms mess, lab, power, engine, store (names MESS, LAB, POWER, ENGINE, STORE). Crew red (impostor), blue, green, yellow, purple. Crew radius 40. `color` passed to drawing = the crew id.
2. ROOMS (x,y = top-left, w,h): mess 700,200,600,500 · power 150,1100,600,500 · lab 1250,1100,600,500 · engine 150,2000,600,450 · store 1250,2000,600,450
3. CORRIDORS (x,y,w,h): c1 930,610,140,1700 · c2 660,1280,360,140 · c3 980,1280,360,140 · c4 660,2170,360,140 · c5 980,2170,360,140
4. Walking lanes: vertical x=1000; side corridors y=1350 (power, lab) and y=2240 (engine, store). Turn only at these points. Walk at 450 units/s or less.
5. START, t=0 to 1.0, standing in mess: red (850,450), blue (940,450), green (1030,450), yellow (1120,450), purple (1000,330).
6. t=1.0: all leave, first to (1000,650), then down the c1 lane.
7. blue: (1000,1350) → (400,1350), arrives by 4.6, stands. He never moves again, including at the meeting (no jump). The body is at (400,1350).
8. red: (1000,1350) → (520,1350), arrives by 4.6, stands until 10.0.
9. green: (1000,1350) → (1300,1350) → (1600,1300), arrives by 4.8, then stands there until the meeting.
10. TASK: green at spot (1600,1300), t0=5.0, t1=8.2.
11. yellow: (1000,2240) → (450,2240) in engine, arrives by 6.6, stands until 7.8.
12. purple: (1000,2240) → (1600,2240) in store, arrives by 6.8, stands until the meeting.
13. KILL: t=9.4, red kills blue in power.
14. red: stands until 10.0, then → (1000,1350) → (1000,900), arrives by 12.4, stands there until the meeting.
15. yellow: leaves (450,2240) at 7.8 → (1000,2240) → (1000,1350) → (580,1350), arrives at 12.0, stands until the meeting. He must not reach x<800 before 10.8.
16. REPORT: t=12.2, by yellow.
17. MEETING: t=14.0, room mess. Living crew jump (`"jump":true` key at t=14.0) and stand to the end: red (850,420), green (1000,300), yellow (1150,420), purple (1000,560).
18. VOTES: green→red 15.0 · yellow→red 15.6 · purple→red 16.2 · red→green 16.8
19. EJECT: t=17.6, red. No path change for red.
20. CAMERA (x, y, zoom): hold (1000,1300,0.52) from 0 to 1.5 (all rooms visible).
21. Glide to (1600,1300,1.2) by 4.8, hold until 8.0 (task).
22. Glide to (460,1350,1.3) by 9.1, hold until 13.0 (kill and report).
23. Glide to (1000,450,1.2) by 14.0, hold to 20 (meeting).
24. LABELS (text, t0–t1, screen y, size): "BLUE WAS KILLED" 9.5–11.3, y 420, size 80
25. "BODY FOUND" 12.3–13.8, y 420, size 90
26. "RED WAS THE IMPOSTOR" 17.8–20.0, y 420, size 76
27. LOOK: the room name goes near the top inside each room. Vote marks sit above the crew member and fit within about 100 units wide. The task bar sits above the crew member. Labels must be readable on any background (outlined text) and stay within about 0.6 × size per character.