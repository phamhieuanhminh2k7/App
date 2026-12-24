# Trial t3b: H7, a night at a fire station. Skill role-workflow (A) against one Sonnet (B)
VERDICT: CLOSE TO SMOOTH. Both ended with nothing found by code and a sheet of stills, inside the cap. Not smooth: the drawing row
points to a skill that was not there when needed and does not say who makes the things move, so the staging (8,600 characters) was mine.
Start 22:17:42, end 22:40 (Dec 24); about 12 min of it waiting for the render lock behind other trials.
MONEY (`--sum`): A $0.19 (drawer $0.152, look $0.037, Haiku table + 1 repair $0.003). B $0.52 (whole $0.257, repair $0.265).
My own writing is not in the ledger: about $0.08 by the skill's characters/4 rule (rough, a lower bound).

## What was done
A: Sonnet drew the things (1 call); Haiku filled a 13-line night table from closed lists; my code did places, travel, camera, clock, cat.
B: one Sonnet wrote the whole page (1 call) + 1 repair. Same 13 lines, same page, subtitles and `checks.py` for both.
Faults by code: A 11 kinds (mine: paths crossing, fire out late), then 0; B 0 and 0. B's report() is written by B itself, so its 0 is weak.
Haiku's one fault: line 11 left the chief on the ground. My check ("roof or front") passed it; I tightened it, one repair fixed it.
Sonnet look on A: 3 real timing faults, all fixed in code. B's repair was told 3 faults I saw in stills.
NOT equal: A got no second repair round from its stills (skill 7b plans one); B's one repair did come from stills.

## Which looks better (stills only; nobody has seen it move; silent)
A, moderately. Better drawings (station with beds, figures, fire, bakery, cat), map whole at the top from the first try.
A's faults: bare ground low on screen, smoke over the BAKERY sign, hydrant half cut, a red helmet cut in the last still.
B after repair fills the frame better and shows hydrant, yellow helmet and hose together; but it is flatter, the map's dotted route
runs through "Mill Street", and the last still is a huge chief with most of the bakery gone. B's first version was clearly worse.

## Decided by me because the skill did not say
1. Fits two rows: "if anything must be newly drawn, take the drawing row." That row says who draws, not who moves. I took Haiku
   for the movement (the "things moving that must agree" row) and Sonnet for drawing.
2. "the drawer (skill `drawer`)": no such folder or skill when I looked. A `drawer` skill appeared in the list after my call; not opened.
   So the hand-over form, box sizes and anchor points were invented.
3. "A kit or card for this look exists ... use it": no way to tell whether "animation 2d" counts as this look. Not used.
4. A silent video with a narrator: subtitles added (nothing says to), drawn by the page for both.
5. "with the same checks" for free code: invented a report() contract both must give.
6. What the Haiku table holds (places by name, on/off, fire 0..3); cat, camera and clock left to code.
7. The intro names a Haiku reviewer; "The way, in short" has no such step. I did not run one (it might have caught line 11).
8. "Sheet (seconds, sizes, hex colours, exact names...)": my drawer order gave no hex colours.
9. Own page instead of THE FLOOR: its catalogue/plan form is another whole job to learn.
10. The four moments: 2, 24, 40, 50 s.

## Lines wrong or unclear (exact)
- "Haiku writes, code checks and computes, a Sonnet look" and "a Haiku **reviewer** holds its table": the reviewer is absent from steps 1-4.
- "Before you: ... After you: a subject to draw goes to the **drawer** (skill `drawer`": missing at the time of need.
- "one Haiku; quality OPEN" beside "Sonnet does the whole of it with a full brief": a 60 s animated story is arguably "a whole scene" too.
- "Sonnet drew 13 of 13 well in the app's form": "the app's form" is not said or pointed to.
- "When: after code is green and the look is done" is clear; I took stills before the look anyway (my slip).

## Disagreements between files
- THE FLOOR says "No word of any kind of video is in it", but floor.py imports checks from `the stage`, another agents' folder.
- The skill and THE TOOL agree. The harness's path for the app is the OneDrive twin (holds only research/ and tools/).

## Opened (log)
SKILL.md, job.txt; `workers by role/THE TOOL.md` (and the folder's names); `design to film/THE FLOOR.md`, `floor/` (floor.py head,
shot.mjs, a cut-off preview of page.js/PIECE FORM); 2 grep lines of orchestrator/SKILL.md (where is the drawer);
names in `.claude/skills` and `research/kinds by skill`; grep of engine/safe.py, tools/role_run.py, names of tools/*.mjs.
No skill, engine or other agent's file changed. No sound, no commit, no film rendered. Not checked: movement, pacing.
