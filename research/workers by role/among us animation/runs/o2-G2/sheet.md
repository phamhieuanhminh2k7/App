**SHARED SHEET (all times in seconds; these are fixed, so change none of them)**

**Names:** rooms are `mess`, `lab`, `power`, `engine`, `store`. The crew are `red` (impostor), `blue`, `green`, `yellow`, `purple`.

**Map facts**
- `mess` is central. `power` is in the left half, at least 550x550.
- `power` is a dead end: its only way in is one corridor, id `door`. No route between other rooms passes through `power`.
- Walking distance between room middles: `store`–`power` at most 750, `mess`–`power` at most 1100, `mess`–`lab` at most 1100.
- The `power` vent is inside `power`, 180–250 from the room's middle, up and to the left. The `engine` vent is inside `engine`.
- Keep all rooms and corridors within x 100..1900 and y 200..2400.

**Timeline**

| Time | Event |
|---|---|
| 0.0 | All five are in `mess`. Wide view. |
| 0.8 | `green` leaves for `lab` and arrives by 3.2. |
| 1.0 | `red` and `blue` leave for `power` and arrive by 6.0. |
| 1.0 | `yellow` leaves for `store`; `purple` leaves about 0.35 later. Both arrive by 4.0. |
| 3.3–6.5 | `green`'s task. |
| 8.5–12.0 | Camera keeps `red` on screen at every moment, zoom at least 0.8. |
| 9.0–12.5 | Door shut. |
| 10.5 | `red` kills `blue` in `power`. |
| 10.9–11.6 | `red` walks to the `power` vent. |
| 12.0 | `red` jumps to the `engine` vent and stays in `engine`. |
| 12.5 | `yellow` leaves `store` for `power` and arrives at 14.3. |
| 12.85 | `purple` leaves for `power` and arrives at 14.65. |
| 14.8 | `yellow` reports the body. |
| 16.0 | Meeting in `mess`; code seats the four living (`red`, `green`, `yellow`, `purple`). |
| 16.6–17.8 | Votes: `green`, `yellow`, `purple` vote `red`; `red` votes `green`. |
| 18.5 | `red` is ejected. |

**Standing spots (dx, dy from the room's middle)**
- `power`: `blue` (0,0), `red` (110,0), `yellow` (-60,150), `purple` (90,170).
- `store`: `yellow` (-70,0), `purple` (70,0).
- `green` stays in `lab` until the meeting.
- `purple` stays 80–300 from `yellow` from 4.0 until the meeting, including while walking.

**Camera moments:** `green` at 4.9; `red` and `blue` at 10.5; `yellow` and `blue` (the body) at 14.8, each at zoom at least 0.9. All four living are on screen from 16.0. The view centre moves at most 1500 units a second.

**Labels**

| On screen | Text |
|---|---|
| 10.6–12.2 | `BLUE IS DOWN` |
| 14.9–16.3 | `BODY FOUND` |
| 18.6–20.0 | `RED WAS THE IMPOSTOR` |

Labels sit near the top edge (y about 150), so they stay clear of crew and body. The camera keeps those on screen out of the top 300 screen pixels.