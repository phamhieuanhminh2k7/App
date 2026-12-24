**SHARED SHEET (all seconds are fixed; do not shift them)**

**Names**
- Rooms: `mess`, `lab`, `power`, `engine`, `store`. Crew: `red` (impostor), `blue`, `green`, `yellow`, `purple`.

**Layout the map and route must agree on**
- `mess` top middle, `power` left middle, `engine` bottom left, `lab` right middle, `store` bottom right.
- Corridors: mess–power, mess–lab, power–engine, engine–store, lab–store.
- Every room is at least 500 wide and 450 high.
- Walking distance, room middle to room middle: mess–power, mess–lab and power–engine each at most 1100. mess–power–engine and mess–lab–store each at most 2100.

**Timeline and positions** (offsets are dx,dy from the room middle)

| Second | What happens |
|---|---|
| 0–0.8 | All five stand in mess. |
| 0.8 | Everyone leaves mess. |
| by 3.8 | blue is in power at (-100,0) and stays. red is in power at (+130,0). green is in lab. |
| by 5.8 | yellow is in engine and waits. purple is in store and waits there until the meeting. |
| 4.0–7.6 | green does the task in lab, standing still. |
| 7.9–8.4 | red steps to (0,0) in power, 100 from blue. |
| **8.6** | **KILL.** blue never moves again. The body is at power (-100,0). |
| 8.9–11.0 | red leaves power up the mess–power corridor to mess. He is out of power by 10.0. |
| 9.4–11.3 | yellow walks from engine to power and stops at (+60,0). He is not inside power before 10.0. |
| **11.5** | **REPORT** by yellow. |
| **13.0** | **MEETING** in mess. Code seats the four living, so no route moves for it. Nobody moves after this. |
| 14.2–16.4 | Votes: green, yellow and purple vote red. red votes green. |
| **17.6** | **EJECT** red. |
| 20.0 | End. |

**Camera beats**
- 0: all.
- About 4.4–7.2: close on green. The middle of the task is 5.8.
- About 8.0–9.4: close on red and blue in power.
- About 11.0–12.6: close on yellow and blue (the body).
- 13.6 to the end: the meeting, with all living on screen.
- Every close shot has zoom 0.9 or more. Allow glide time between shots (view centre at most 1500 units a second).

**Label beats**
- Kill label: 8.7–10.3.
- `BODY FOUND`: 11.6–13.0.
- `RED WAS THE IMPOSTOR`: 17.8–20.0.
- All labels go near the top (y about 300), because the people concerned sit around the middle of the screen.