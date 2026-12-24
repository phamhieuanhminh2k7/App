# Trial jobH2 v9: the museum heist, by the skill `role-workflow` v10 (24 December 2026)

| way | calls | $ making | min | faults by code, first try | tries to zero | what the stills show | $ fix | s fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|---|
| (a) one Haiku alone | 1 | 0.043 | 6.1 | 0 | 1 | plain stick-block figures, lookout reads as a purple man; guards cut under the subtitle | 0.033 (2 calls) | 286 | 0.043 |
| (b) the skill's way | 4 | 0.061 | 1.4 | 0 | 1 | clearly the best figures (masked striped thief, woman in red, caps and torches, a real cat); last screen is the whole museum, the empty frame tiny | 0.002 | 15 | 0.061 |
| (c) one Sonnet alone | 2 | 0.144 | 1.5 | 2 | 2 | middling block figures, striped thief reads; best last screen (guards at the empty frame, close) | 0.062 | 35 | 0.144 |

(b) = Sonnet draws the six things (0.026), Haiku says who walks when to which room and what the camera shows (0.005), Sonnet look (0.028), one Haiku round on the look (0.002). Code walks through doors, hides the thief, keeps people apart, films, runs the clock.
The fix for all three: "the painting hangs in the Archive now, not the Gallery". First call: a 1 fault (thief 2 px into the subtitle band, repaired), b 0, c 0. Old files against the new wish: a 5, c 5, b 1.
What the fix touched: (a) and (c) two walks and 3 view rows, drawings unchanged; (b) 2 of 17 move rows. No stills after the fix (not seen). "Code found none" means only: nothing it looks for.

**My check was wrong once.** Line 13 asks for the EMPTY frame; my camera check followed the painting in the lookout's hands. It rejected a right camera, the lone Haiku obeyed the repair and pointed away from the frame (seen only in the stills). Fixed, all re-scored from the first answers, repairs and fixes run again. Left out of the table: about $0.12 of calls made under the wrong check (in the ledgers). The first sheet is in `before check fix/`.

## Smooth?
The calls yes (no crash, none failed, at most one repair). The run no: the wrong check above, and a long wait for the heavy lock behind other jobs.

## Is the skill's way better looking than one Haiku alone, and against one Sonnet for the money?
Better than one Haiku: yes, plainly, in the figures; $0.018 more, 4 times faster. Against one Sonnet: by my eye as good or better (better figures, worse ending) at 42% of the price, and a fix 30 times cheaper. The gain is the Sonnet drawer ($0.026) plus my code. The look took almost half of (b)'s money and I see nothing of it in the stills (it changed who stands where).
In all three the floor, clock and subtitles are mine and fill most of the picture, rooms are large and empty, and the subtitle box lies on figures.

Fairness: same checks, floor plan, narrator and program-drawn floor, cameras, clock and subtitles for all three. But (b) has far more code on its side: walking, hiding, spacing and camera are computed, so its "0 first try" is mostly my code. (a) and (c) wrote coordinates themselves. One run each. No movement seen; no sound exists.

## My own cost (not in the ledger)
About 55,000 characters of code, orders and report = about 14,000 tokens written, about $0.14 at $10 a million, plus reading, pictures and hidden thinking, not counted. About 40 minutes, much of it waiting. The part only (b) needed (`rows.py`, about 7,000 characters) is the walker and camera.
The checks are tried on a hand-made good result (0) and an empty one (47). Writing the good one found 3 faults in my own camera code, but not the line 13 fault: the good one showed the whole building.

## Places I had to decide something the skill did not say
1. Which row: the heist is named under "one Haiku", but has new figures, so the drawing row. It offers "the whole job, or the parts"; I took parts, else (b) is (c).
2. The file form, the floor plan, camera numbers and what each line means on screen: I fixed them in the order, the same for all.
3. HOW code hides the thief. "move it into code" gives no way; I wrote a search over time and place.
4. Camera: no margin, no glide between lines, nothing on the clock box covering a thing (the painting slid under it; seen in my stills, fixed in code).
5. Section 8 "only the rows the wish may touch": which rows those are for a moved painting I ruled by hand.
6. The look said the blue guard does not "turn back". No check can be added to (b) alone without making the comparison unequal; I did not add one.
7. Whether the repair after stills counts as (b)'s own. It was code only, $0.
8. Where the order and its checks come from for the lone workers: I gave them every check in words (else no check may be stricter than the order).

## Where the skill was wrong or unclear
- "things moving that must agree (60 s: bakery, siege, heist, football) | ... | one Haiku" against "if anything must be newly drawn, take the drawing row": heist is named and then sent elsewhere. Nearly every animation draws something.
- "110 to 180 s a call and 34,000 to 44,000 billed tokens": the lone Haiku took 369 s and 86,000.
- "up to 100 s (60 s job); give a timeout of 400 s or more": 369 s nearly reached 400.
- "A kit or card for this look exists (`research/kinds by skill/`): use it": the skill does not say which kinds have one; I was not allowed to look.
- Section 4 has "clear of subtitles" but not clear of other overlays (clock, titles).
- "A wrong check sends a wrong repair, and Haiku obeys it": true, and "Try each on a tiny known good result" did not catch mine. Add: a good result that keeps each thing only just in view, and look at the flagged moment before sending a repair.
- "add a check where code can" (the look) says nothing of a comparison where every way must have the same checks (a matter for TEST JOBS more than the skill).

## Wrong assumptions of a Haiku
- Lone Haiku: obeyed a false fault without saying it was false (the skill's `note` cure was not in the lone order).
- Placer: kept the green guard standing in the sculpture room while the thief walks through it (no rule said a guard would see him; the look caught it).
- Placer: sent the blue guard onward to the archive where the line says he "turns back".
- Placer: listed the cat and both guards to be shown in line 13, which needs only the frame.
- On its first try the lone Haiku broke no wall, cone, spacing or clock rule (369 s, 86,000 billed tokens).

Files are in `trials/jobH2 v9/` (heist.py = world and checks, rows.py = (b)'s code, run_*/ledger.jsonl = the bill). Sheet: `pictures/trial jobH2 v9.png`.
