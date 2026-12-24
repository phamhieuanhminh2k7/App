**SHARED SHEET (times in seconds; everyone uses these exactly)**

**Names:** rooms `mess lab power engine store`, door corridor `door`. Crew `red blue green yellow purple`; red is the impostor.

**Map facts**
- `power` is wholly in the left half. `door` is the corridor on yellow and purple's route from `store` into `power`.
- Corridors are at least 120 wide and overlap what they join by at least 90. `power` is large enough (about 500x450 or more) for the kill spot and vent to be well clear of `door`.
- Keep `store` close to `power`. Keep `lab` and `power` near enough for the camera to travel between them in 0.8 s (centres at most 1100 apart).
- `mess` holds five crew spaced at least 110 apart, with free space above them for words and vote marks.

**Timeline**

| t | What happens |
|---|---|
| 0–0.8 | All five stand in `mess`. Camera is wide, whole ship visible. |
| 0.8 | They leave. `blue` and `red` go to `power`, `green` to `lab`, `yellow` and `purple` together to `store`. |
| by 7.5 | `blue` and `red` are inside `power`. |
| 4.0–7.2 | `green` does the task in `lab`. Close camera, middle at 5.6. |
| 8.0–11.8 | Camera follows `red`, zoom at least 0.9. |
| 8.9–12.2 | `door` is shut. |
| 10.0 | **Kill**: `red` kills `blue` in `power`, about 100 apart. `blue` never moves again. |
| 10.2 | Kill label starts. |
| 10.6–11.8 | `red` walks to the `power` vent. |
| 11.8 | `red` jumps to the `engine` vent (`"jump":true`) and stays in `engine` until the meeting. |
| 12.2 | `yellow`, waiting on the `store` side of the door, walks in. `purple` follows. |
| 13.6 | **Report**: `yellow`, inside `power`, within 200 of the body. Close camera. |
| 13.7 | "BODY FOUND" starts and lasts until 15.0. |
| 15.0 | **Meeting**: `red green yellow purple` jump into `mess` and stand still. The body stays in `power`. |
| 15.8, 16.3, 16.8, 17.3 | Votes by `green`, `yellow`, `purple`, `red`. The first three vote `red`; `red` votes `green`. |
| 17.9 | **Ejection** of `red`. |
| 18.1–20 | "RED WAS THE IMPOSTOR". |

**Rules that cross files**
- `purple` is 80–300 from `yellow` at every moment from 4.0 to 15.0 (aim for 100–200).
- From 8.9 to 12.2 no living circle touches any part of the `door` rectangle, including the ends that reach into rooms.
- Move at 450 units/s or less. Crew standing still are at least 90 apart.
- No label ever covers any crew member, including `red` after the ejection, and labels never overlap each other.