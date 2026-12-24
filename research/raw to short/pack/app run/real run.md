# The pack, run whole in a test copy of the app (24 December 2026)
Footage in, short out, no gates, every agent Haiku 5.5. `run_in_app.py` beside this file. Films and pictures: `C:\Users\Quan\raw-work\pack\app\<name>\result\`.

| | picot | funk | fiona |
|---|---|---|---|
| Footage | a man at a webcam, wide, 4:25 | a cook, face and hands, wide, 14:43 | a woman in a cave, upright, 8:55 |
| Settings given | none | pace: tight | pace: breaths; subtitles: hand, cream |
| Eyes / Reading / What stays (credits) | 4 / 4 / 2 | 9 / 13 / 3 | 10 / 10 / 2 |
| **Credits together** | **10** | **25** | **22** |
| The short | 61.5 s, 2 stretches | 37.3 s, 3 stretches | 32.5 s, 5 stretches |
| Frame chosen | fills the phone, follows the face | picture between brown bars | upright already |
| Faults by the check | none | 1: a join takes the edge of "These" | subtitles hard to read: repaired by the run itself (dark ground); 1 left: a face goes into the dark at the end, as in the footage |

**Under 200 credits a short: yes, by far** (10 to 25). Nearly all of it is reading and looking at the WHOLE footage; the length of the footage decides the price, about 2 credits a minute.
Minutes: see `../TIMES.md`. In these runs a step waited up to half an hour for the PC's one place for heavy work (about 20 jobs of other leads stood in line).

## What was taken from before
The seeing of picot and funk was not done again: the same films had been seen by other leads that morning, and the PC was full. Their time is in `TIMES.md` as it was measured then. Fiona was seen in the run itself.

## What broke, and what was changed after the runs
1. The first start failed (two files that import each other); repaired in `run_in_app.py`.
2. picot's short was far too quiet: 34 LUFS under full, where phone apps play about 14. The pack now lifts the person's own sound (at most 20 dB) and holds its tops. Tried afterwards on the finished films, outside the app.
3. The bars left too much ground below: the picture between them is larger now (960 of 1920 high when a person is in it).
4. Subtitles were a little small: 70 instead of 64.
5. The plan now refuses a stretch that begins or ends in the middle of a run of words. None of the three had one.
6. A title lay over fiona's first seconds and the subtitle lay on it. A still is now taken at 0.6 s, the eyes say where laid-over words lie, and the subtitle keeps out of that band. Seen to work on this film.
The three shorts were made once more with these changes (`<name>\times\`; the copies for the owner are these), by the same programs but not through the app. The app's own way with them is walked by `tools/test_pack.py` with stand-in agents.

## Judged by Claude from the stills and words, not seen moving, not heard
- picot: one whole story with its last line; the best of the three. Nothing but a face for a minute.
- fiona: fear, climb, "I'm still alive", out again: a true little story in 32 seconds. The subtitles change their height 6 times, to keep off her face.
- funk: promise, the opened muffin, "you'll never go back to store-bought". It drops all the steps: right for a short, wrong for somebody who wanted the recipe.
