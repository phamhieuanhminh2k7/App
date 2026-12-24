# SHARED SHEET (seconds are fixed; do not shift them)

**Names:** rooms `mess, lab, power, engine, store`. Crew `red` (impostor), `blue, green, yellow, purple`.

**Layout the others rely on (map builds it)**
- `mess` top middle, at least 600 x 450. `power` left half, `store` below or near `power`, `lab` and `engine` on the right.
- `power` has exactly ONE entrance, the corridor `door`. A crew circle can be wholly inside `power`, or wait outside, without touching `door`.
- Walking lengths, at most: mess to power 2200, mess to lab 1000, mess to store 2000, store to power 1300.
- `lab` centre to `power` centre: at most 1700 straight (the camera must travel it).
- Each vent is at least 60 inside its room's walls.

**Timeline**
| t | what happens |
|---|---|
| 0 | all five stand in `mess`, at least 90 apart |
| 0.8 | they leave: red and blue to `power`, green to `lab`, yellow and purple together to `store` |
| 3.0 to 6.1 | green's task in `lab` (stands still at the task spot) |
| by 8.4 | red and blue are wholly inside `power`, clear of `door` |
| 8.8 to 12.2 | `door` shut: no living crew circle touches it |
| 9.4 | red kills blue (red 80 to 150 from blue, both in `power`) |
| 9.4 to 10.6 | red walks to the `power` vent |
| 10.6 | red jumps (`"jump":true`) to the `engine` vent and stays in `engine` |
| 12.2 | door opens; yellow walks in (purple with him) |
| 13.2 | yellow reports, inside `power`, 80 to 220 from the body |
| 14.8 | meeting: the four living jump to `mess` and stand still to the end |
| 15.6, 16.1, 16.6, 17.1 | votes: green→red, yellow→red, purple→red, red→green |
| 17.8 | red is ejected (stays drawn where he stands unless the drawing hides him) |

**Always**
- Purple is 80 to 300 from yellow from second 4 until 14.8. Both wait outside the shut door, not touching it.
- Yellow and purple never enter `engine`. Only red uses the vents. Blue never moves after 9.4.
- Meeting seats: a compact group in the middle of `mess`, at least 110 apart, with free room above for vote marks.

**Camera and words**
- Camera: whole ship at 0; green close (zoom ≥0.9) around 4.55; on red, zoom ≥0.8, on screen every moment from 7.4 to 10.6; kill close (≥0.9) at 9.4; report close (≥0.9) at 13.2; all four living on screen from 14.8.
- Labels: a kill label 9.6 to 11.0; `BODY FOUND` 13.4 to 14.7; `RED WAS THE IMPOSTOR` 18.0 to 20.0. No label covers any living crew member, or the body during its moment.