**SHARED SHEET (all workers; times in seconds)**

**Names**
- Rooms: `mess`, `lab`, `power`, `engine`, `store`.
- Crew: `red` (impostor), `blue`, `green`, `yellow`, `purple`.

**Map agreements (map; route and camera rely on them)**
- `mess` is central. `power` is in the left half and is a dead end, so nobody passes through it to reach another room.
- Every room is at least 400x360, so the stopping offsets below fit.
- Walking distance, centre to centre along corridors, is at most 1200 for mess–each room and for engine–power.

**Timeline (story uses these exact seconds; everyone follows them)**

| t | What happens |
|---|---|
| 0–1.0 | All five stand in `mess` |
| 1.0 | All leave |
| by 4.5 | `blue` and `red` are in `power`, `green` in `lab`, `yellow` in `engine`, `purple` in `store` |
| 4.8–8.2 | `green` does the task in `lab` (middle 6.5) and stays in `lab` until the meeting |
| 9.4 | `red` kills `blue` in `power` |
| 9.6 | `yellow` leaves `engine` for `power`, arriving 12.4 |
| 10.0 | `red` leaves `power` for `engine`, arriving by 13.0 (must be out of `power` well before 12.6) |
| 12.6 | `yellow` reports the body |
| 14.4 | Meeting in `mess` |
| 15.2, 15.8, 16.4, 17.0 | Votes: `green`, `yellow`, `purple` vote `red`; `red` votes `green` (in that order) |
| 17.8 | `red` is ejected |

**Stopping offsets (route: dx,dy from room centre)**
- In `power`: `blue` (-60, 0), `red` (60, 0), `yellow` (60, 100).
- `purple` stays in `store` until the meeting.
- Allow walking time at no more than about 450 units a second. `blue` never moves after arriving in `power`.

**Camera (shot times)**
- 0 to 2.5: `all`.
- 4.8 to 7.0: `["green"]`, zoom 1.2.
- 8.8 to 10.2: `["red","blue"]`, zoom 1.2.
- 12.4 to 13.0: `["yellow","blue"]`, zoom 1.2.
- 14.4 to 20: `["green","yellow","purple","red"]`, zoom 1.1, held still (give the same shot at both ends).
- Each range means the same shot given at its start and end. The glides happen in the gaps between ranges.

**Words**
- Kill label: "RED STRIKES!", 9.5–11.3.
- Report label: "BODY FOUND", 12.7–14.2.
- Ejection label: "RED WAS THE IMPOSTOR", 18.0–20.0, size small enough to keep width at or under 1040 (80 or less).
- The camera centres its subjects on screen, so put labels near the top (y about 280), clear of the crew.