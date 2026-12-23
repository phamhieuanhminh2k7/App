# Card: captions.py and check.py

## Captions (made by `make.py`; nothing to run)
In `edit.json`: `"captions": true` (the look decides everything), `false`, or changes:
```json
"captions": {"place": "bottom", "avoid": [[0, 0.12, 1, 0.28], [0.2, 0.65, 0.82, 0.75, 0, 8]], "insert": "quiet", "fix": {"herter": "hair"}, "size": 66, "words": 4}
```
- `place`: `bottom` (usual), `top`, `middle`, or the height of the middle from 0 to 1. It is a wish: a face, a thing or an `avoid` box goes first.
- `avoid`: words already burnt into the raw film, as `[x0, y0, x1, y1]` from 0 to 1 of the BASE picture; two more numbers = from second, to second.
  **Look at the raw stills for such words and always give them**: the code cannot see them by itself.
- `insert`: `quiet` (smaller, low, no stress) or `away`, while a thing is the whole picture. One thing can say it for itself: `"captions": "away"` in its row.
- `fix`: a word heard wrongly -> the right one. Captions show the words as heard, mistakes too: read them once.
- Any key of the look's own `captions` can be set here. Letters never go under 48 px. `"guard": false` switches off the care for contrast (tests only).

| Look | Kind |
|---|---|
| raw | a crooked strip of torn tape, all words at once, a rough red underline drawn while the stressed word is said. `"ground": "marker"` = white on a broad marker stroke instead (written, not looked at) |
| clean | a dark card with a thin rim; words light up when said, the stressed one in the accent colour |
| playful | one or two huge bouncing words with a thick rim, a little turned; the stressed one bigger and pink |
| calm | whole phrases in serif that fade, the stressed word in italic, a soft shade only as dark as the picture needs |

Left out on purpose, and printed when the film is made: a group whose words a `number` or `words` thing shows; a group for which the face leaves no room.
Only the main face is kept free. A second person's face can be covered: the check says so.

## The check
`python check.py film.mp4 [film.places.json] [out.jpg] [--listen]` -> `film.check.txt`, `.json`, `.check.jpg`. Ends with 0 (no fault), 2 (faults), 1 (could not run).
FAULT = repair. LOOK AT = look at that still and decide. ok = measured. **ok never means that it moves well or sounds good.**

| The line says | It means | Do |
|---|---|---|
| lies on the face (n %) | the face found in the finished picture lies under the logged box | other words, another `where`, or make it an insert |
| the raw film shows a face here, the finished film does not | something covers it, or a zoom pushed it out, whatever the log says | look at the still; move the thing or make the move smaller |
| black / nearly empty | over 0.4 s. "The raw film itself is so" = nothing was broken | cut it, or put a thing there |
| stands still | no picture changes and no freeze was planned | look for a hole in the base film |
| out of the safe area | the apps' buttons lie there | change `place` |
| hard to read | light of letters against the ground round them, worst word; 4.5 is wanted | other `ground` or `edge`; `avoid` burnt-in words |
| is there for n s only | very fast speech, or a group too short | more `words` in a group; often nothing |
| NOTHING happens for n s | no move, thing, turn or cut one sees, longer than the look's `still_at_most`. Captions do not count, nor do cuts between two like pictures | put one move or thing on the strongest word in that stretch |
| too busy / too little | moves + things + turns a minute against `moves_a_minute`. An insert with its turns counts once | take away the weakest, or add |
| things at once, share of inserts | over the look's limits | move one, shorten one |
| the join cuts into the word | the voice is loud right at the join and a word ends or begins there | `hold`, or other words in the plan of the cut |
| the join is not in silence | loud there, but no word is written: street noise, breath, or a word not heard | `--listen` |
| silence, top, loudness | numbers only | - |
| heard again (`--listen`) | the film is written down once more and compared with the words | a word lost at a join = cut again |

The strip on the picture: rows of moves, things, inserts, turns, captions, joins (white = a cut one sees, grey = not seen, red = not in silence), nothing (bright red = longer than the look allows).

`python test_check.py` proves it: 3 good films without a fault and 13 broken on purpose, each caught (about four minutes; films in `raw-work\kit\test`).

## What it cannot see
- Whether a movement is pleasant, too quick, or fits the words. Whether captions repeat what a thing says.
- A thing drawn outside its logged box, as long as the face is still found. Faces in inserts. Faces turned away.
- Contrast is measured on one picture for each caption, not on all.
- Loudness of an added sound is part of the numbers; nobody has listened.
