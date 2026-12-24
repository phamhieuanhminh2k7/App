# Layout and look (helper "look")
90 stills at 270 points wide (a phone at arm's length) and two clips of 10.8 s, judged from pictures and numbers. Not watched moving; word times guessed.
Files: `templates.md` (ten layouts, ready lines), `sets.py` + `stills.py` (`python stills.py templates`), sheets `* sheet.png`, clips `poster.mp4`, `night.mp4` with `* steps.png` (every 9th frame).

## Works
**Font.** An upright picture wants NARROW letters: the same four lines, each as wide as the zone, stand 1.5 to 1.7 times taller in `impact` or `narrow` than in `black`. First `impact`, second `narrow`. One family is enough. Pairs (small + giant): `narrow`+`impact`, `light`+`narrow`, `serif italic`+`impact` (like a magazine).
**Size.** `"size": 2000`, not "fill": fill stops at 460 points, so TEN stays narrow. Lead-in words 120-130. Giant at least 2.5 times the small ones.
**Place.** `"align": "left"` when the lines differ in length; centre only for a full pile or one lonely line. `gap` 24-30 in a pile, 40 under a very big word.
**Read at 270 points:** all six fonts tried are readable at size 60, but only as small print. Spoken words 100 or more; `light` 120.
**Order.** The giant word first gives a strong picture from its first frame. A small word first: nearly empty for up to a second.

**Colours** (ground, text, accent; contrast of text / accent; the last three seen in one still each):
| | | |
|---|---|---|
| paper | #F2EEE6 #16161A #E5391C | 15.6 / 3.7 |
| night | #12131A #F2EEE6 #FF5A36 | 16.0 / 6.0 |
| black gold | #0A0A0A #FFFFFF #FFC400 | 19.8 / 12.4 |
| blue | #1E37D8 #FFFFFF #FFD84A | 8.1 / 5.9 |
| green | #0E3B2E #F4EFD9 #FFB52E | 10.8 / 7.1 |
| grey | #E4E6EA #1B2430 #1F4FE0 | 12.5 / 5.2 |

An accent under 4.5 (paper) only on giant words.

**45 seconds without falling apart** (`journey sheet.png`, stills only): font, left edge and two sizes never change; only the ground does, three times, at the turns of the story: paper (quiet) > the accent as ground, all words paper (the turn, 18 s) > night (27-38 s) > paper again (the end). Between big screens one ALONE screen.

**Best change of ground:** out of the giant word in its own colour:
`"enter": {"how": "flood", "from": "hands", "over": 7}, "ground": "accent", "text": "paper"`

## Looks cheap or does not work
- `black`, `wide`, `serif` in full piles: low, the lower half of the picture stays empty.
- All words 130: typed, not designed.
- A cropped word that loses whole letters: HANDS read AND. Cut only half of the first and last letter.
- Words across the edge of two colours; text touching the turned word (leave 50 points).
- Red ground with black accent, yellow with red, pink: accent 3.6-3.7, weak.
- `push` on the same ground: 2-3 frames almost empty.

## What the tool lacks
- `_lay`: "fill" is capped (`limit = 460 if px == 0`): make it about 900.
- `xy` is always the middle, and `size` 2000 with `xy` is not held to the zone.
- `check` calls a word cut on purpose WRONG. Way round: `"camera": [{"at": "start", "zoom": 1, "over": 0}]` turns it into a note. Wanted: `"crop": true` on the line.
- `check` does not know shapes: paper words on a red rect over a paper ground count as contrast 1.0. Way round: a dark ground, as in HORIZON.
- `picture`: 5 moments per blurred frame show as five ghosts in a fast push (`n = 5`): try 12 for pushes.
- `look` shows the END of each screen: weak middles stay hidden.

## Not tried
The whole order in one film; the tilted, growing and horizon layouts in motion; a real voice; a true phone.

## My own wrong turns
- Judged layouts only when complete. In the first clips SEVEN stood small and alone, then "Twenty-three:" for a second. Seen in the every-9th-frame sheet; both clips made twice. Prevent: look at each new word before `make`.
- First 12 stills drawn in `black` before comparing fonts: drawn again. Prevent: fonts first.
- `size` 2000 with `xy`: one letter filled the picture. Prevent: points with `xy`.
- HANDS cropped by guess three times. Prevent: aim for a width of about 1,220.
