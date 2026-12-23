# Camera (23 December 2026)
Movement is measured, stills were looked at; nobody watched a clip. Films silent, seconds estimated.

## Works
**1. Letters.** Size in the picture = page px x 1016 / stage width.

| page | 26 px (floor) | 28 (aim) | 34 (easy) |
|---|---|---|---|
| 14 px | stage 547 | 508 | 418 |
| 15 px | 586 | 544 | 448 |
| 16 px | 625 | 580 | 478 |

`stages at phone size.png`: 29/27 px (stage 520) reads at once; 25/24 (600) with care; 22/20 (700) is grey texture; 18 is gone. **Use `"stage": [520, 578]`**.

**2. Calm?** `python "<this folder>/smooth.py" <film.mp4> [...]` reads only the mp4. Against the tool's plan (`against_plan.py`) its typical error is 0.03 to 0.24 px. Three films spoiled on purpose were caught at the right place.

| film (`measured.txt`) | moves | fastest, % of width a picture | faults |
|---|---|---|---|
| first | 3 | 3.4 | 0 |
| few | 2 | 6.3 | 0 |
| auto (stage 760, tool chooses) | 6 | 7.8 | in and out within 0.8 s |
| many (2.2 and back) | 8 | 10.5 | too fast 6 times, in and out 3 |
| calm, narrow | 0 | 0 | 0 |

No jump or repeat: the easing is clean. The unrest is the size and number of moves; each takes 22 pictures however far.

**3. Zoom or whole page?** `side by side.png`, best first: `narrow` (whole page, stage 520, dark surround: all readable, place never lost); `few` (one group zoomed 1.7: good there, other steps 20 px); `auto` (readable, but the new page lies outside the view); `many` (results 20 px, place lost); `calm` at 760 (unreadable).
Rule: narrow the stage first. Zoom only for a page that cannot be narrow or a small group: at most 1.8, two or three in 30 s.

## Does not work / traps (`hidden.png`)
- Wide row: the pointer rests at 72% of the box, in empty space; `near` cuts the words.
- Pointer and halo cover the clicked word's last letters.
- The label covers the line below.
- The opening drift cuts words at the edge; the window's lower edge cuts the pointer.
- `see` as {"js"} or {"gone"} without `look`: result out of view, checks say ok.
- Captions cover nothing on the page, but under a full-height window stand at y 1486 to 1716, below Google's line for ads (1248).

## Changes I would make (`changes.diff`, tried in a copy; `changed tool.png`)
1. Stage [800, 860] -> **[520, 578]**: 15 px becomes 29, not 19.
2. Greatest zoom 2.2 -> **1.8**; `near` keeps the whole thing in view.
3. Move 22 -> **18 to 36 pictures by distance**: fastest 7.8 -> 5.4%.
4. Pointer's tip **3 px right of the last letter**.
5. Label right, below, above or left, **where least is covered**.
6. Opening drift 7% -> **3%**, about the middle.
7. Click without `look` -> **whole page**.
8. Check on what is looked at 22 -> **26 px**.

1, 4, 5, 6 looked right. 3 and 7 on a wide stage gave 8 moves and more overlap with the pointer (1.2 -> 1.9 s): no substitute for a narrow stage.

## Not tried
A person with a real phone (my own reading of random letters found no limit, so 26 rests on the stage pictures); dark pages; drag; typing; real voice; Shorts' own buttons.

## What the tool lacks
- Pointer waiting for the camera: they move together 0.6 to 1.3 s a film.
- A check that the change is inside the view.

## Limits of smooth.py
9% a picture and 0.6 s of rest are my guesses. A page change can count as a short shift. On nearly empty pages a picture can be misread (`many`, 6.97 s: 9 px for 102) and a scroll may pass for the camera.

## My own wrong turns
- Took scrolls for camera moves and the reverse; three repairs, about 40 minutes. Type: *a measure believed before it met a known case.* Prevent: known cases first.
- Loaded Wikipedia several times: "Too many requests"; left it. Type: *a public place used as test bench.* Prevent: own page first.
- First pointer repair took the round button for text. Type: *repaired on one example.*
