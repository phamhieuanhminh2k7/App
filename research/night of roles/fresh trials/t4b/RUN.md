# Fresh trial t4b: the skill `fix-note` on eight notes

Start 22:17:43, end 22:43 (about 25 min; about 6 of them waiting for the PC's lock). Models: $0.033 in 11 calls.
NOT SMOOTH: the path works, but the result has no rows for places, sizes, colours or screens, so I had to write that layer myself (`path.py`).

| # | note | result | $ | model s | what was said to the user |
|---|---|---|---|---|---|
| 1 | giant 50 smaller | right | .0005 | 3.0 | Made the big 50 about a quarter smaller; the empty box beside it stayed as it was. |
| 2 | orange to teal | right (form sent back once) | .0013 | 8.1 | Took "the orange" as the colour everywhere and made it teal. |
| 3 | middle forty too fast | right, modest | .0007 | 4.7 | Took the second "middle forty" (wealth); it lasts 0.7 s longer, the video too. The piles move no slower. |
| 4 | lose little people | right | .0007 | 4.5 | Removed the row of people everywhere; the bottom fifth is now empty and the count of 100 is gone. |
| 5 | piggy bank by two coins | right | .0148 | 11.8 | Put a small piggy bank beside the 2; it arrives on the word "two". |
| 6 | pie chart bigger | refused, rightly | .0006 | 3.8 | There is no pie chart in this video, so nothing changed. |
| 7 | "ehh, don't like this" | right after my bug fix, weak | .0134 | 11.7 | Took "this" as the 8; showed it as eight coins with a smaller 8. |
| 8 | 76 only when said | right after my bug fix | .0007 | 4.6 | The 76 now appears on "seventy-six", not 0.6 s before. |

Stills: `note 1.png` to `note 8.png`, `stills4.png` (finished version, `work/v7/out/page.html`). No film was rendered; nobody watched it move.

## Wrong, then caught (my code, not the models)
- 7: the old number stayed on top of the new drawing. The comparison said "outside the list: 0". Caught by looking at the stills (`work/note 7 first try.png`).
- 8: the 76 still showed from 20.8 s. The comparison passed it too. Caught by reading the printed first-seen second.
- Both: a hide set at the same instant as the thing's own fade-in loses. I added "is it really gone" checks for these two.

## Where the path could not be followed
- Rule 1 and 2: rows hold words and settings only; places and sizes are computed in `pieces.js`, the orange is typed there.
  So: a colour change is a text swap in the built page; size, time, add, remove are extra rows applied after the pieces run.
- Rule 7: no screens or thing names exist. I built them from the floor's trace, with a hand-written table of id to plain name.
- Rule 3 and 19: nothing records what hangs on what (the empty box is sized from the 50 inside the drawing code).
- Rule 26: "a drawing in the app's fixed form" is not given in the skill. I used the floor's `KINDS` form.
- Rule 31 (cap by drawn box): not needed, not built.

## Decided by me, the skill says nothing
- "smaller" = 1/1.3; "too fast" = the sentence's seconds x1.32, the movements unchanged.
- Silent video with computed word seconds: I treated stretching them as allowed (rule 32 speaks only of a voice).
- After note 3 the later notes' seconds are stale. A named thing won over the second.
- "The middle forty part" is said twice: I kept Haiku's pick (the second).
- With a timing change, "every moment" was compared by shifted seconds, the stretched sentence left out.
- A 3-level colour tolerance in the comparison (rounding flagged two walking figures).
- The sentences in the table were written by me, not by code as rule 34 asks.
- "Teal" = #0f9a94. Piggy: nearest free box by code. New idea: follows the old number's boxes.
- "Another idea" when several things are at that second: I kept Haiku's pick (the number, not the pile).

## Lines wrong or unclear (quoted)
- Rule 18: "words that cannot mean two things (too big, slower, earlier, get rid of, a colour). A form that says otherwise goes back once."
  "Otherwise" is unclear. For "the orange" the form named one orange thing and code had nothing to test it against.
- Rule 18: "Never refuse a colour that the note mentions as the present one." I could not tell what it guards against.
- Rule 20: 'Code turns every relative wish into a number at once ("bigger" = x1.3, ...)' gives nothing for slower or too fast.
- Rule 29: 'Nothing changed = refuse.' and rule 30 'refuse if nothing is visible': both passed my two broken fixes.
  Missing: check that the asked thing happened (old one gone, not seen before the word).
- Rule 34: "the sentence in `path.py` is still rough": no folder is given for `path.py`; I did not open it.

## Files opened
The skill, the job files, `data/`, the floor's code, `THE FLOOR.md`, `PIECE FORM.md`, `THE TOOL.md`. No file the skill points to. A skill named `drawer` appeared in the list mid-run; not opened.
One slip: a typed full path put a script into OneDrive's twin folder; I removed it and the empty folders.
