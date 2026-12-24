**SHARED SHEET (facts all workers must agree on)**

**Times (seconds)**
1. 0.0: all five stand in MESS (room id `mess`, centre of the mess rectangle).
2. 0.0-5.0: everyone leaves MESS. Red and blue are in POWER by 5.0. Green is in LAB by 4.0. Yellow goes to ENGINE. Purple goes to STORE.
3. 4.0-8.0: green does the task in LAB. Task spot = centre of the LAB rectangle. Green stands within 60 of it from 4.0 to 8.0. Task length is 4.0 s.
4. 10.0: KILL. Red kills blue in POWER. Kill spot P = centre of the POWER rectangle. Red and blue are both within 150 of P. Nobody else is in POWER.
5. 10.0 onward: blue stands still at P forever (the body). Blue never moves again.
6. By 11.5: red has left POWER (out through the corridor to the rest of the ship).
7. 13.0: REPORT. Yellow is inside POWER, within 220 of P, and is reporting. report.by = yellow.
8. 15.0: MEETING. Red, green, yellow and purple (the four living) jump into MESS at this second. They stand at points at least 80 apart inside MESS.
9. 16.0, 16.5, 17.0, 17.5: votes in this order: yellow for red, purple for red, green for red, red for green.
10. 18.5: EJECT. Red is ejected. He is not drawn after 18.5.
11. 20.0: end.

**Labels (start times, for show)**
- Kill label starts 10.5 (within 1 s of kill). Place it away from blue and red.
- "BODY FOUND" starts 13.2 (within 0.7 s of report).
- "RED WAS THE IMPOSTOR" starts 18.7 (within 1 s of eject).

**Camera (for show)**
- 0.0: wide shot of whole ship (zoom 0.3 to 0.5 range).
- Around 6.0: zoom at least 0.9 with green and the LAB task visible.
- Around 10.0: zoom at least 0.9 with red and blue (at P) visible.
- Around 13.0: zoom at least 0.9 with yellow and the body visible.
- 15.0 to 18.5: all four living crew visible in MESS.

**Names and ids**
- Rooms: mess, lab, power, engine, store. Display names: MESS, LAB, POWER, ENGINE, STORE.
- POWER is in the left half of the map (x less than 1000).
- Crew ids: red (impostor), blue (killed at 10.0), green, yellow, purple.
- Crew radius 40. Red and blue are both inside POWER at the kill.