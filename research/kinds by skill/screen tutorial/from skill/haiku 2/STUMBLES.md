# STUMBLES: screen-tutorial skill, run by Haiku 5.5 on "Read a schedule code" (crontab.guru)

Counts: `map` 6 runs, `try` 11 runs, `make` 3 runs (the last two were the repairs; the film is from the third).

## Where the skill was unclear, wrong or silent
1. **`ready` is not explained.** The skill says "a name that must be there first" but gives no way to find one that is true. I tried `text=Cron`, `#expression`, `has=Crontab`, `has=expression`, then `body`. Each failure says only "never came inside the visible part" and gives no list of names. `body` worked. A name from `map` would be the natural source, but `map` only printed about ten names of 182 things, so I did not see the real page names until the picture.
2. **`map` output is short.** It lists a few names and the input (`#input`), not the page. I got the input name only from that short list. The skill does not say that `map` is a sample.
3. **Field names of steps are not all given.** The skill says `keys ("Ctrl+A")` and `type` with `words`/`enter`. I used `"keys": "Ctrl+A"` and `"words"`: both accepted. I did not know the field was `keys` until I tried; the skill's wording could be read as a description, not a field.
4. **`see` for a `click` or `keys` act.** The skill says the proof must be something "there AFTER and was not before". For a click into a box I had no page name for focus, so I used `{"js": ...}`. The first try (`activeElement.id === 'input'`) was true before the act, and the tool refused with a clear message (good). I changed the `keys` proof to a selection test; it passed.
5. **`dark: true`** is in the skill's list but I did not confirm its effect in the sheet. The page is dark and the film looks right, so it did no harm.
6. **`open.show`.** The skill says the open line's picture is the step `show`, "moving, from its act on". The try sheet does not show the open line at all (it shows steps only). I saw it only in the make sheet. Which step `show` means is clear enough once I counted.
7. **Captions cut mid-line.** In the try sheet, step 3's line "Click the box, to write in it." shows as "to write in it." for its last frames. The fault list says nothing; this may be the caption splitting, not a bug. I did not repair it.

## Errors I got and whether they helped
- `ORDER WRONG: ... ready ... never came inside the visible part` (x3). Did not help with the name; `body` fixed it.
- `ORDER WRONG: step 5 ... the mark [...] is outside the visible page (x 153, y 608); ... name the cells themselves, as a list`. Helped: I moved the box to `#input`.
- `ORDER WRONG: step 4 (keys) "see" is true before anything was done`. Helped: I chose a proof that only exists after the act.
- `FAULT length 28.3 s`. Helped: I added steps and words to reach 45 s.
- `FAULT step 9: 5.3 s, the line 3.4 s: too long without words`. Helped: I lengthened the line.
- `FAULT longest time in which nothing on the page moves: 8.0 s` and `darkened for 8.3 s`. Partly helped: the message says "take words out of the line, give it a box on a later word, or do something there". I first added a box on `hour` with `spot: false`; the darkening stayed. Then I added `spot: false` to the other boxes; the quiet stretch got to 4.4 s. Then `step 7: the box "Monday to Friday" stands only 0.4 s`. The box on a late word did not last. Splitting the line into two look steps fixed it. The fix was the one the message named, but it took four tries to find which word to use.
- `FAULT darkened 4.3 s until 10.3 s` after `spot: false` on the first box: the message names the box only by time, so I had to find which box by guessing (it was the `read out` box of step 2).
- No fault from `make` on the last run (0 FAULT lines, 1363 pictures, silent, seconds estimated).

## Other notes
- The skill says the tool writes pictures to `C:\Users\Quan\kinds-work\screen tutorial\<name>\`, outside the app. My order's film and this folder are inside the app folder; the picture folder is not. I did not move it (the tool does not ask).
- I loaded crontab.guru about 20 times in total (map, try, make). The skill says "do not reload a public site again and again", but gives no number. No refusal or bot wall appeared.
- The skill tells you to write the words first and test them; I wrote them first, then changed lines mostly for length and dead time.
- I did not watch the film move and did not hear it (none to hear). Only the sheets and the tool's checks were read.
