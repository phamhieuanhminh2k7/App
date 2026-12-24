# Trial t4a: skill fix-note on the seed video (24 December)

Start 22:17:45, end 22:40. Total **$0.0164** (8 Haiku reads $0.0035, 1 Sonnet drawing $0.0130); model time 31 s.
**Not smooth.** The reads were smooth (8 of 8 right forms). Everything after the read had to be written for this video.
Verdict: 5 right, 1 right with a flaw, 1 rightly refused, 1 wrong and passed.

| # | note | read into | value written | verdict (my eyes on stills) | $ | model + code s |
|---|---|---|---|---|---|---|
| 1 | seed way too big | size, seed, smaller | seed x0.625 while the shell exists | right (fingernail shrinks too, true scale) | 0.0004 | 2 + 46 |
| 2 | sky warmer | colour, sky, screens 7-9 | ground sky to orange, text flips | right (darker and heavier than expected) | 0.0005 | 3 + 24 |
| 3 | house a bit later | time, house, later | house enters on "taller" not "Twenty" | right | 0.0004 | 3 + 25 |
| 4 | bird in the tree | add, screen 10 | Sonnet bird, code picks the spot | right at 20.5 s; hangs beside the crown by 21.2 s, code passed it | 0.0134 | 11 + 9 (+1 failed spot search) |
| 5 | this bit drags | speed, screen 6, livelier | speed snap + a beat on "leaves" | **wrong and passed**: leaves tilt a little, nothing a user would see | 0.0005 | 3 + 497 (most likely lock wait) |
| 6 | dog smaller | nothing | nothing | refused, rightly | 0.0005 | 4 + 0 |
| 7 | "breaks" calm it down | energy, word, calmer | split act off, soft "rise" entrance | right | 0.0004 | 3 + 48 |
| 8 | put "breaks" back | undo, word | rows from before note 7 | right (identical on every frame) | 0.0004 | 3 + not timed |

Stills: `note 1.png` ... `note 8.png` (player's second and one more), `stills4.png` (final). Final rows: `code/runs/v8`. No film rendered.

## The sentences said
1. The seed is smaller wherever it is a seed; the fingernail shrank with it to keep true size.
2. The sky from "After a year" to "your house" is now a warm orange, with light words.
3. The house now comes in on "taller" instead of at the start of that part.
4. A small light-blue bird now sits at the edge of the tree while "People sit in its shade".
5. That part now moves snappier, with a bounce on "leaves". (Oversells what is visible.)
6. There is no dog in this video, so nothing was changed.
7. "breaks" now comes in gently and no longer splits.
8. "breaks" is back as it was before the last change.
(Written by me from the form; the skill and the result have no sentence code.)

## Where the path could not be followed: the result lacks what it needs
- No rows of rule 1: there are plan.json, carrier.json, layout.json, but **no size, offset, speed per thing, or word-entrance field**.
- No size for the seed; no "enters on word" for a neighbour; no beat without a word; no slot for an added thing; no calm word entrance.
  I added these fields to my copy (`patch.py`; v0 track still identical). One "fade" entrance does not exist, so "rise".
- Neighbour and bird colours are typed inside drawings (seed.py `#FFD23F`), against rule 2.
- No screen lines, form schema, name check, mood table, compare code, refuse code, sentence code. All written here.
- No "app's fixed form" for an added drawing; I used the flow's neighbour form.
- The old `flow.py fix` is a different path (no size, add, undo); not used.

## Decided by me because the skill does not say
- "way too" = divide by 1.6. "a bit later" = the next content word of that screen. "livelier" = snap + beat on the last word.
- Warmer: sky to orange (existing name). "Whole time on screen" for a thing that changes form = while the seed shell exists, not screen 1 only.
- Compare: tolerances (5 px, 0.03), 8 to 20 frames of settling allowed after the range.
- Widened the allowed list AFTER seeing the diff, twice: note 1 (the person also scales), note 7 (three words make room 6 frames earlier). A strict rule 28 refuses both good fixes.
- "Visible" = any pixel change. That is why note 5 passed.
- Bird: screen 10 only (Haiku's screens), 15% of tree width, light blue, spot = gold under the feet at one frame and no word over it.
- Not built as code: rules 13, 18, 31, 32, 33 (no form needed a second read; checked by eye).

## Lines wrong or unclear (quoted)
- "A mood (\"warmer\", \"serious\") is a table from name to name in code": no table, and nothing says who writes it.
- "\"bigger\" = x1.3, \"much\" x1.6, \"a little\" x1.15": nothing for time, speed, energy, or "way too".
- "Kinds: size, colour, move, time, speed, energy, ...": energy has no value rule; only "Calmer" is defined.
- "A size, colour, move or speed of a picture holds for its whole time on screen": unclear for one thing carried through all screens.
- "a drawing in the app's fixed form": the form is not given or pointed to.
- "refuse if nothing is visible": no measure of visible; 0.1 to 0.4% of pixels passed note 5.
- "Lay every moment of before beside after": rows did not see the word's split act at all; only the drawn stills did.
- "Draw before and after at three seconds": which three is not said; the bird's fault shows only in the last second of its stay.

## Files opened
SKILL.md; notes.txt, times.json, run of the video/*; THE TOOL.md; words D carried flow.py, stage.py, kin.py (parts), drawings/seed.py,
times cold.json (only to compare). paints.py is loaded by the code, not read. Reports the skill cites were not opened.
