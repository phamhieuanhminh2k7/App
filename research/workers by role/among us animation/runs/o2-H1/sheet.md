SHARED SHEET (manager; all times in seconds, world units)

1. Rooms: MESS (meeting room), LAB, POWER (in the left half of the map, centre x < 1000), ENGINE, STORE. Exact rectangles and vent spots come only from map.json.
2. Crew ids: red (impostor), blue, green, yellow, purple. Radius 40. Blue dies in POWER.
3. t 0.0-0.5: all five stand in MESS (separate spots, 80+ apart).
4. t 0.5-4.0: red and blue walk to POWER; green walks to LAB; yellow and purple walk to STORE.
5. t 4.0: blue stands still in POWER. Red stays within 150 of blue.
6. t 4.0-8.0: green does the task at the centre of LAB (events task x,y = LAB centre from map.json).
7. t 4.0 onward: yellow and purple stand in STORE about 100 apart. Purple stays 80-300 from yellow until the meeting.
8. t 9.0-13.0: red is on screen, zoom at least 0.8.
9. t 11.0 KILL: red kills blue in POWER. Nobody else alive is in POWER. Blue never moves again (his body lies at his t 11.0 spot).
10. t 11.0-15.5: DOOR (the corridor into POWER) is shut. No living crew touches it.
11. t 11.0-13.0: red walks to the POWER vent (map.json).
12. t 13.0: red jumps (jump:true) to the ENGINE vent and leaves POWER. Only red uses the vents.
13. t 13.0-16.5: red stays in ENGINE.
14. t 14.5: yellow and purple walk from STORE toward the POWER door and wait there.
15. t 15.5: DOOR opens.
16. t 16.0 REPORT: yellow walks into POWER, stands within 220 of blue's body, and reports it.
17. t 16.5 MEETING in MESS: red, green, yellow and purple all jump (jump:true) to separate MESS spots. Blue's body stays in POWER.
18. t 17.0 green votes for red. t 17.3 yellow votes for red. t 17.6 purple votes for red. t 17.9 red votes for green.
19. t 18.5 EJECT: red is removed from the screen. Red has 3 votes, the most.
20. Labels (text, t0-t1):
    - "BLUE WAS KILLED", 11.2-13.5 (starts within 1 s of the kill)
    - "BODY FOUND", 16.3-18.0 (starts within 0.7 s of the report)
    - "RED WAS THE IMPOSTOR", 18.6-20.0 (starts within 1 s of the ejection)
21. Camera: wide at t 0 (all rooms visible). Zoomed in for the task (middle at t 6.0), the kill (t 11.0), and the report (t 16.0). Meeting (t 16.5-18.5): all four living crew on screen.
22. Vent jumps and the meeting jump are jumps, so they are exempt from the 500 units/s rule. Each jump's start and end points are inside rooms.
23. Every other movement is a straight walk at 500 units/s or less, inside rooms and corridors, and the circle of radius 40 never touches a wall.
24. Format: all t values are exactly as above in events.json. Door: {"from":11.0,"to":15.5}. Eject: {"t":18.5,"who":"red"}.
25. Story owns events.json; movement owns paths.json, using these keys. Show owns camera.json, words.json and look.js, using these labels and times.