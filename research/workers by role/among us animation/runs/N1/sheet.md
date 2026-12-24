**SHARED SHEET (all times in seconds)**

**Names**
- Rooms: `mess` (meeting), `lab`, `power` (left half of map), `engine`, `store`.
- Crew: `red` (impostor), `blue`, `green`, `yellow`, `purple`. Crew radius is 40.

**Where each one goes**
- All start in `mess` at t=0 and set off between t=0.5 and t=1.0.
- `blue` and `red` go to `power`.
- `green` goes to `lab` and stays there until the meeting.
- `yellow` goes to `store`, then later walks to `power`.
- `purple` goes to `engine` and stays there until the meeting.

**Map facts others rely on**
- Walking routes mess→power, mess→lab, mess→engine and mess→store are each at most 1500 units.
- The route store→power is at most 900 units and does not require passing through mess.
- If it fits, `power` has two entrances, so red can leave by one and yellow can enter by the other.
- `mess` has room for five crew standing at least 100 apart.

**Timeline**
- **Task:** `green` in `lab`, t0=4.0 to t1=7.5, standing still (middle is 5.75).
- **Kill:** t=9.0 in `power`.
  - `blue` is standing still by 9.0 and never moves again. The body is where blue stood.
  - `red` is 80–150 from blue at 9.0.
  - `yellow`, `green` and `purple` are not in `power`.
- **Red leaves:** `red` is completely out of `power` by 10.5 and does not return.
- **Report:** t=12.0 by `yellow`, who is inside `power`, 80–200 from the body. Yellow does not enter `power` before 10.5.
- **Meeting:** t=13.5 in `mess`.
  - `red`, `green`, `yellow` and `purple` use a `"jump":true` key at 13.5 to spots at least 100 apart.
  - They stand still there until the end. `blue` does not jump.
- **Votes:** `green`→`red` at 14.3, `yellow`→`red` at 14.9, `purple`→`red` at 15.5, `red`→`green` at 16.1.
- **Ejection:** `red` at t=17.0. The video ends at 20.0.

**Camera and label windows**
- **Wide shot:** all rooms visible at t=0.
- **Close shots** (zoom at least 0.9): task around 4.5–7.0, kill around 8.5–10.0, finding around 11.3–12.8.
- **Meeting shot:** the camera is already on `mess`, with all four living visible, from 13.5 to 17.0.
- **Labels:** kill label 9.2–10.8; `BODY FOUND` 12.2–13.5; `RED WAS THE IMPOSTOR` 17.2–19.8.
- Labels sit near the top or bottom of the screen, clear of the crew or body concerned.