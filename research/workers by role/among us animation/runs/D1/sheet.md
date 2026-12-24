**SHARED SHEET** (every worker reads this; times are in seconds and fixed)

**Names**
1. Rooms: mess (meeting room), lab, power, engine, store. Crew: red (impostor), blue, green, yellow, purple.

**Map facts**

2. mess is central. power is wholly in the left half (x < 1000). engine is joined to power by a short direct corridor.
3. Walking distance from mess to the middle of power, lab, engine or store is at most 1600 units.
4. mess is at least 500 x 400, so five crew can stand at least 100 apart. power is at least 450 x 400.

**Who goes where**

5. 0.0–1.0: all five stand in mess, at least 100 apart, then leave.
6. blue → power, standing there by 7.0. red → power, arriving by 8.5.
7. green → lab. yellow → engine. purple → store. purple stays in store until the meeting.

**Timeline**

8. Task: green, t0 = 4.5, t1 = 8.5, standing still at the task spot in lab (middle = 6.5).
9. Kill: t = 9.5, in power. red and blue stand 90–120 apart. Nobody else alive is in power. blue stays at that spot for good.
10. red starts leaving at 10.0 and is wholly out of power by 11.2. red does not go back in.
11. yellow stays out of power until after 10.5, walks in, and stands 100–180 from the body by 12.3.
12. Report: t = 12.5, by yellow. yellow stands still until the meeting.
13. Meeting: t = 14.0, room mess. red, green, yellow and purple jump ("jump":true) to spots at least 100 apart, then stand still to 20.0.
14. Votes: green 15.0, yellow 15.6, purple 16.2 (each for red), red 16.8 (for green).
15. Ejection: t = 18.0, red. From 18.0 red is no longer shown in mess. red's path simply stays put.

**Camera**

16. 0.0–2.5: wide, all rooms on screen.
17. Close on green (zoom at least 0.9) from 5.5 to 7.5.
18. Close on the kill from 9.0 to 10.3. Close on the body and yellow from 12.0 to 12.8.
19. All of mess's living crew are on screen from 14.0 to 20.0. Glide there between 12.8 and 14.0.
20. The view centre moves at most 1500 units a second, including on the way to the meeting.
21. Whoever the moment is about stays between screen y 550 and 1500, so the labels above stay clear.

**Words**

22. Kill label: 9.6–11.2. "BODY FOUND": 12.6–13.9. "RED WAS THE IMPOSTOR": 18.2–20.0.
23. All labels sit at screen y = 280, and their times never overlap. Size must keep characters × size × 0.6 within 1040.

**Drawing**

24. Crew, body, task bar and vote marks are drawn in world units around the crew member's centre. Task bar and vote marks go above the head.