# Trial H2 (museum heist, 60 s), role-workflow version 2
Files: `jobH2 v2/` (order.txt = the whole order, checks.py, a/ b/ c/ with ledgers, draw.py). No render: nobody has seen any of it.

| way | calls | $ making | minutes | faults by code, first try | tries to zero | $ fix | s fix | $ per video minute |
|---|---|---|---|---|---|---|---|---|
| (a) one Haiku | 2 | 0.019 | 2.7 | 2 | never (2 after 1 repair) | 0.0046 (2 calls, ends 0) | 38 | 0.019 |
| (b) skill: one Haiku, red, then 4 roles | 2 + 10 | 0.049 | 7.7 | 8 (roles) | never (1 after 2 rounds) | 0.0034 (2 calls, ends 1) | 32 | 0.049 |
| (c) one Sonnet | 1 | 0.055 | 0.7 | 0 | 1 | not asked | - | 0.055 |

Shared, not in the rows: the renderer, one Sonnet call, $0.064, 35 s (steps all 601 frames of each result, no NaN, text inside).
Designer (me): about 8,000 tokens of order, checks and scripts, plus about 4,000 of report and notes, so about $0.12 at $10
per million, before what I read. It is more than all three ways together. Model calls spanned about 13 minutes; my whole time not clocked.

## Smooth?
No. No crash, but (b) needed two repair rounds, the first made 8 faults into 32 (a reply with prose after the
JSON did not parse; the skill's "keep the best" saved it), and neither Haiku way got to zero in making.

## Where one Haiku broke on a full minute
Not on length or on agreeing parts. All 13 lines, guards never in the thief's room, no two on one spot, right first time.
It broke where it needed a number that code held and the order did not give:
1. What the screen shows: could not get thief and lookout, on two sides of a door, into one view (line 11).
2. How long a walk takes: guard1 to the office by second 3, earliest possible 3.6.
Both are type "needs the code's arithmetic". Type 1 goes away if code computes the view from who the line speaks of
(it is a rule, so by section 2 it should never have been the model's). That was my design fault.

## The fix ("the painting changes hands inside the storage room"; line 11 reworded; check written before any run)
- Faults under the new check before the fix: (a) 3, (b) 2 (old ones included).
- (a): first try 1 (the old guard1 fault), second 0. Rows of other figures or the view changed: 2 (one needed, one the old fault).
- (b): owner role "heist" only. Try 1: a camera fault it caused; try 2: cured. Nothing of others changed. Left: the old guard1 fault.

## Did the split rule name the right moment?
No. "Code is still red after the one repair" fired on 2 faults that no split cures. Roles cost 2.5 times more, took 3 times
longer and ended 1 fault better, on fresh files (patching only the view of (a) was not tried). Better: split only when the faults
are of the kind a split cures (length, drawing, too much to hold); else move the choice into code, which section 7 says
but only after roles have failed.

## What I had to decide that the skill did not say
- The floor plan, spots, walk speeds, camera places: the job gives none. I made them facts for all three ways.
- Cameras: code searches a sweep that never hits the thief. Does a solver count as "code computes"? It makes that wish empty.
- Clock and word-tag seconds: written by code. View and tag words: left to the model.
- What counts as "acting" each narrator line: I wrote it per line into the order.
- After a split: keep the Haiku's file and give one role the faulty part, or write all afresh? I wrote afresh.
- Red after 2 rounds: no next step is named. I stopped, so section 8 (the look, "Only after code is green") never ran.
- How many repairs inside the change step (section 9): I gave one.
- The renderer is shared and counted apart.

## Lines that are wrong or unclear
- "Code is still red after the one repair." No word on what kind of red. See above.
- "One repair call" (0) against "At most 2 rounds" (7): which holds for (a) once split?
- "Under 200 words: seconds, sizes, colours as hex..." My sheet is 476 words and a floor plan cannot be said in 200.
- "Facts given in the job and things code can compute ... are not roles" against "A full minute with 8 or more moving
  things: 4 to 6": once code has paths, clock, cameras and view, three things are left to decide.
- "A "note" field is allowed; read it": the form in section 4 has no place for it. Mine had none, so a role wrote its note
  as prose after the JSON.
- "A kit or card already exists ... (research/kinds by skill/)": not read (trial rule); no floor-plan kit is named in the skill.
- "Each fault: second, thing, what, how much, ONE owner." Right, and I broke it: "must be walking at least 1.5 s" gave no
  "how much". Three tries of the guards never cured it.
- "no check is stricter than the order": I broke this twice (screen window sizes and camera cones were never told).
- Section 6 "known good": my known good for the fix had a camera fault and I ran anyway; (a) reaching 0 shows it is solvable.

## Wrong assumptions of Haiku
| it assumed | the order said |
|---|---|
| "all" with zoom 1.8 shows everyone | "zoom 1 (whole plan), 1.8 or 2.5"; 1.8 looks at the middle only |
| following the room "storage" (or "alley") shows both sides of its door | "every figure the line speaks of must be on screen" |
| a later "at" makes a longer walk ("walking for at least 1.5 s") | "at is the second it ARRIVES ... Code makes it set off in time" |
| a walk can be squeezed into any time | "from one room into the next takes 2 to 4 seconds" |
| what cannot be solved may be explained after the file | "answer with only this JSON" |
| the thief may wait long on one spot (roles, camera) | nothing: my hole |

Also: thinking was off, yet the single Haiku wrote 34,492 billed tokens (148 s) for an answer of under 1,000.
The roles wrote 1,600 to 9,700 each. Haiku's price and time here are mostly hidden writing.

## Not checked
How it looks, whether the story reads, drawing clipped at the screen's edge, figures over labels, words over the subtitle,
whether the clock runs ahead of the voice, sound (none made).
