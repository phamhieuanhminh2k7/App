**SHARED SHEET** (the order's rules and file formats still apply; this fixes what workers must agree on)

**Names:** rooms `mess` (meeting), `lab`, `power`, `engine`, `store`. Crew `red` (impostor), `blue`, `green`, `yellow`, `purple`.

**Map facts others rely on**
- POWER is wholly in the left half. LAB, ENGINE and STORE are separate rooms, joined to MESS by corridors.
- Walking route, centre to centre: mess→power, mess→lab and engine→power are each at most 1300 units.
- MESS has room for five crew standing at least 80 apart. POWER has room for body, killer and finder.

**Who goes where**
- `red`: mess → power → kill → leaves power, waits outside it until the meeting.
- `blue`: mess → power, stays; dies there and stays there for the rest of the video.
- `green`: mess → lab, does the task, stays in lab until the meeting.
- `yellow`: mess → engine → power (finds the body).
- `purple`: mess → store, stays until the meeting.

**Timeline (seconds)**
- 0.0–1.0: all five stand in mess. They start leaving at 1.0.
- By 4.0: `green` is at the task spot. By 5.0: `red` and `blue` are in power.
- 4.0–7.5: `green` does the task (middle 5.75). He stands on the task spot.
- 9.0: KILL. `red` is 80–150 from `blue`, both in power. No other living crew member is in power.
- 9.6: `red` starts to leave. He is fully out of power by 10.5 and does not return.
- `yellow` stays out of power until 10.6, then walks in.
- 12.0: REPORT. `yellow` stands in power, 80–200 from the body, still until 13.8.
- 13.8: MEETING. `red`, `green`, `yellow`, `purple` jump to mess (`"jump":true`) and stand still to the end. `blue` does not jump.
- Votes: `green` 15.0, `yellow` 15.5, `purple` 16.0, all for `red`; `red` 16.5 for `green`.
- 17.5: EJECT `red`. From this second the show stops drawing `red` in mess; his path stays there.
- 17.5–20.0: result shown.

**Screen moments**
- 0.0: wide, all rooms visible. Close (zoom ≥ 0.9) at 5.75 on `green`, at 9.0 on `red` and `blue`, at 12.0 on `yellow` and the body. From 13.8: all four living on screen.
- Labels: kill 9.1–10.8 (text: show's choice); `BODY FOUND` 12.1–13.7; `RED WAS THE IMPOSTOR` 17.8–19.9.

**Drawing:** the body (`blue`) is drawn from 9.0 where he died. It is not shown walking or standing after that.