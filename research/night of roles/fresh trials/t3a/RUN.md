# t3a: weather map, role-workflow skill (A) against one Sonnet alone (B)
Verdict on the skill: CLOSE TO SMOOTH. The method worked first time (code checks green, one look, one repair), but the drawing road points to a skill that is not there, and A looks plainer than B.
Clock: 24 Dec, start 22:17:43, end 22:27 (about 10 minutes).
Money (--sum): A $0.0895 (draw, redraw of the front, one look; 3 calls, 47 s model work). B $0.1483 (whole page + one repair; 2 calls, 78 s).
My own work, not in the ledger: about 20,000 characters written, about 5,000 tokens, about $0.05 at the skill's $10 a million (rough).
Checks (same for both, check.py): code found none of what it looks for, A in all rounds, B in both. Tried first on a tiny good page (clean) and an empty one (faulted).
Stills: stills4.png (A top, B bottom; 1, 5, 9, 18.5 s). Before the stills repair: stills4_round1.png. Nobody watched it move; silent.

## Which looks better
B, clearly, before and after repair: textured coast, river, hills, a real front line with teeth, labels on white cards, the island fills the frame.
A: flat green polygon, soft round puffs for a front, much empty sea top and bottom. A's words read well and its icons change more visibly (yellow to blue). A cost about 40% less.

## Files opened (log)
role-workflow SKILL.md, job.txt, THE TOOL.md, THE FLOOR.md, floor/ (file list; shot.mjs read and its way of driving Chrome copied into check.mjs),
engine/safe.py (the lock, by grep), tools/role_run.py (signature, by grep). Names only: .claude/skills, research/kinds by skill/, git's list of files with "drawer".
Not opened: the drawer draft under research/night of roles/the drawer/ (not in the allowed list).

## Decisions the skill did not make for me
1. Sort of job: moving things that agree ("one Haiku") and also new drawings. Used "if anything must be newly drawn, take the drawing row".
2. That left nothing for a Haiku: "Move what code can compute out of the worker's job" took all the rest. So no Haiku and no Haiku reviewer ran. The row does not say who does the non-drawing part.
3. The drawer's file form: none given ("the app's form"). I made one (circle, ellipse, line, poly; six colour names), one call for island, sun, rain, front.
4. Town places: fixed by me in code; the drawer was told to keep land there ("whoever draws (Sonnet) gives them" says the opposite for a drawing).
5. What of the rain is drawing and what is code: streaks, wet shading, timing by code; cloud band by the drawer.
6. No kit used: the map-story card is a real globe. "A kit or card for this look exists" does not say how near a look must be.
7. No page maker or checker named for a moving picture: wrote compose.py, check.mjs, check.py, stills.py myself. Did not use the floor (it wants an Opus leader and a plan).
8. Stills moments (same four for A and B); no title or legend (order asks none).
9. Bubbles seen again on stills: "redraw that part" or code. I softened the puffs in code (no third drawer call).
10. B's repair: the test gives no content for it. I wrote B three faults from its stills; it cannot see.
11. Whether the Chrome check run is a heavy job: I took the lock for it too.

## Lines wrong or unclear (exact)
- "the drawer (skill `drawer`)" and "a subject to draw goes to the **drawer** (skill `drawer`)": there is no .claude/skills/drawer. Only a "DRAWER SKILL (draft).md" under research. This is the one real hole.
- "Sonnet drew 13 of 13 well in the app's form, about 2 cents each, one call a video": "the app's form" is not said; "each" of what is unclear. Here one call with four things cost $0.033, the front again $0.038.
- "Words on a frame: at least 55 px on a 1920 px picture, a thing that matters 90 px" against "the point's numbers at least 46 px (32 passed and was tiny)": two floors for the same number.
  I used names 55, temperatures 70 as the checks; both sides passed and both still looked small on stills, so the floors are low or the second should be 90.
- "13% of the frame filled, spanning 30%, never less for 1 s": "filled" with what is unsaid on a map (the sea?). Not checked; I checked the island's size instead.
- "THE ONE THING ... It goes in every order and has its own check": fine for a number; here it is an order of events, checkable only if the page reports its own state (self-report, both sides).
- "One round, a second only if faults fell" (6), "then ONE code repair round" (7), "plan ONE repair round after stills" (7b): with checks already green it is unclear if these are two rounds or three. I did two (after look, after stills).
- "Some faults ... get no check: redraw that part": does not say by whom when code can also repaint it.

## Disagreements between the skill and other files
- THE FLOOR's road (Opus leader, plan, pieces, Haiku crew) is not mentioned by the skill; an agent given both has two roads. THE TOOL agrees with the skill.
- "To open the sheet, if Read fails on the app's path (the OneDrive twin), copy it to your scratch folder": true, needed exactly so.

## Not checked
Movement by eye; whether the drawn cloud edge really sits at front_x (the icons follow front_x, which each page reports itself); contrast; phone size on a real phone.
