# Movement, cuts and the clock

Clips: `changes/` (23 s, every change in one story), `life/`, `faults/`. Code: `parts.js`. Judged by stills and numbers; nobody saw it move.

## Works
**Smooth:** `ease`, `along`, `arc` with `lin`. `out`, `pop`, `spring` start at full speed (good for arriving); `pop` overshoots 12%, `spring` 14%.

**Landing on the word** (90% there as it begins): `land(t, "frost")`, or `land(t, "3:frost", "ease", .6)`. By hand, start earlier by:

| move | lasts | lead |
|---|---|---|
| pop | .4 s | .11 s |
| out | .4 | .22 |
| ease (travels) | .6 | .45 |
| into (falls) | .4 | .39 |

Travel: at most 90 points a picture: `ease` .3 s for 400 points, .5 for 700, .75 for 1080. Guesses, not compared: leaving .25-.4 s, stagger .08 s, label .5 s + .22 a word. Landing: `...squash(t, a, .25)`.

**Changes**, written after all scenes: `change(from(3), slide("right"))`

| change | when |
|---|---|
| nothing (hard cut) | the usual one; at the sentence, or .07 s before its word |
| `slide("down", .7, 0)` | the journey goes on; 0 = no seam line, only if the ground continues; else leave it |
| `wipe(draw, 420, .8, -1)` | same place, other time or town |
| `through(x, y, r)` | into the small; first `g.lens(x, y, r, g => inWindow(g, r, nextScene))` |
| `match([x,y,r], [x,y,r], .6)` | two round things that belong together |
| `split(g, k, A, B)` (inside a scene) | compare; border at y 700, so B stays above the subtitles |
| `iris(a, b)`, `page()` | time passes, new chapter; once a video |

**Life in stillness** (mean change of a picture, 0-255): dead 0; `drift` 3% a scene .28; `alive` (1.2 degrees, 1.2% breath, 3-4 s) .19; `boil` 2.5 points, 6 a second .33; all together smaller .48: use this.

**50 seconds** (a plan, not filmed; the model has about 18 places in 148 s, counted on its sheets): 9 to 11 scenes of 4 to 6 s, 2 or 3 beats in each, 3 or 4 special changes, the rest hard cuts. Rest .5-1.5 s after the turn (about 25 s) and at the end.

## The check
17 lines, 16 planted faults. **The kit finds 5:** named jump, still, words over words, bare third, wide hole. **It misses 11:** unnamed jump, half out, stone under the subtitles, face under the subtitles, stop and go, stutter, gone at once, sliding feet, late landing, things covering each other, flash. `tool/check-more.mjs` + `tool/boxes.js` find all 11 and leave the clean line alone; also thin holes at the rim, scene lengths, quiet stretches, a word said twice. Run: `node "<here>/tool/check.mjs" <folder>`. Tuned on these same clips: expect false alarms (a man before a tree counts as "over each other"). Blind to: ugly, wrong, small unnamed jumps.

## Faults of the kit
- `g.spot` draws a dark bar through its window (`spot/look.jpg`). Before `c.arc` put `c.moveTo(x + r, y);` and end the arc with `0, Math.PI * 2, true`.
- `keys` stops at every value: `glide` in parts.js passes through.
- `person({ long: true })`: the hair looks like a beard.
- Comment at `person`: a stride is .68 h.
- `g.fill` is only one picture high: a camera moving down or up shows pink.

## Does not work
`boil` on faces (now left out). `arc` with `ease` (slows in the air).

## Not tried
Real voice times; a whole 50 s video; anticipation.

## Wrong turns
1. The drop had flown before its sentence: `at("up")` meant an earlier line. Seen by looking; one round. *A name with two owners goes to the first in silence.* Prevents: `at` must warn.
2. A full path led into the twin "Tài liệu" folder; I made empty folders there. Noticed by an error; removed. *Two places look the same.* Prevents: relative paths, no `cd`.
3. The lens showed another picture than the next scene. *Two copies of one thing.* Prevents: one function for both.
4. My changes set off false alarms (names doubled). *A new part breaks a silent assumption of the checker.* Prevents: check a good clip too.
5. A thin pink line passed the kit's check; seen by luck. *Shrinking hides thin faults.* Prevents: look at the rim in full size.
