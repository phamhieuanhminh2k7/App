---
name: words-on-screen
description: How to make a "words on screen" short (kinetic typography) - a vertical video of 30 to 50 seconds in which the narrator's words themselves are the picture, appear, move, grow and act in time with the voice, with a few simple shapes. Use when such a video has to be made or repaired: quotes, facts, short arguments. The picture is made by code from one file, the score.
---

# Words on screen

You write ONE file, the **score** (JSON). Code sets the letters, puts every word on the moment it is heard, moves it, checks it and makes the film. **You never write a second or a frame: you name a word.** Run everything from the app's folder, with relative paths.

    K="research/kinds by skill/words on screen/tool/kinetic.py"
    python "$K" check score.json                 WRONG lines must go; think about every note
    python "$K" look  score.json out.png 1,2,3   pictures of those screens, one per new word (12 screens at most in one go)
    python "$K" make  score.json out.mp4         the film with the voice, "out sheet.png" (a picture a second), and what was measured (2 to 8 minutes: run it in the background)

The word times come as a file (`times.json`, with the sound's name inside). No voice yet: `python "$K" time script.txt times.json` guesses them. Voice: `voice/make_voice.py` beside the tool's folder (once per script; its head says how); it also corrects the times: the machine that hears words puts a word after a pause up to 1.5 seconds too early.

## The way of working
1. **Read the script as thoughts.** Cut it into 16 to 26 screens; one thought = one screen, 2 to 7 words. A screen ends where the voice pauses. Never leave one short word for a screen of its own.
2. **Find the story's 2 or 3 turns.** Only there the ground changes colour (quiet ground > loud ground > dark > quiet again at the end).
3. **Choose the hero**: one word or number that comes back, bigger, and in the last screen.
4. **Give each screen its picture** from the table below: at least 6 screens must ACT their meaning. A stranger without sound should get it.
5. Write the score. `check`. `look` at EVERY screen, every word: the weak moment is when only the first word stands. Repair. `make`. Look at the sheet, and at strips of the fast places:
   `ffmpeg -v error -y -ss 12 -t 1.5 -i out.mp4 -vf "fps=10,scale=200:-1,tile=8x2" -frames:v 1 strip.png`
6. One whole round of repairs is normal. Do not change the score while its film is being made.

## The score
```json
{"title": "...", "times": "times.json",
 "look": {"font": "impact", "ground": "paper", "text": "ink", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A", "hot": "#FF5A36"}},
 "screens": [
  {"poster": true, "lines": ["Take", "a sheet of", "*paper.*"]},
  {"poster": true, "enter": "cut", "ground": "night", "text": "paper", "lines": ["Every fold", {"say": "*doubles*", "colour": "hot"}, "everything"],
   "acts": [{"do": "shake", "of": "doubles"}]},
  {"lines": [{"say": "It is nothing.", "size": 110}]}]}
```
**Every spoken word stands on one screen, once, in the voice's order**, written as in the script. `*word*` = stressed (accent colour; on a poster its line is more than twice as high). One stressed line per screen.

**`"poster": true` is the usual screen.** Every line gets the full width and the lines share the whole height; a line alone stands giant and makes room when the next comes. You give no sizes. Best with 2 to 4 lines of 1 to 3 words. Without `poster` the lines are a small pile in the middle: for the quiet moments (`size` 100 to 150, or s, m, l, xl, fill).

**A line** is a text or an object: `say` (spoken) or `show` (nobody says it; needs `at`), `colour`, `size`, `font` (impact, narrow, black, serif italic ...), `in` (pop, cut, rise, drop, slam, left, right, letters, grow, stretch), `weight` (its share of a poster's height), `align`, `gap`, `turn` and `xy` [x, y] (placed freely, only without poster). `[word]` = the word from the screen before stays and moves here (not spoken); `{word}` = the same and spoken again; both only after `clear`. `Twenty-three:=23` = the voice says the first, the picture shows the second.
Rows instead of words, `{"row": ...}`: `bar` (from, to 0-1, h, at) | `dots` (n, lit, cols, h, `at` they come, `until` the lit ones light up) | `count` (from, to, format "{:,.0f} m", h, `at`, `until` the word on which it ends) | `space` (h).

**A moment** (`at`, `until`): "fold" when that word is heard; "fold#2" the second "fold" of the screen; "fold+6" six frames later (30 frames = 1 s); "start", "end-10". Left out = when the word itself is heard.

**enter**: clear (usual) | cut (contradiction, a hit) | `{"how": "push", "to": "up"}` next step, also down, left, right | `{"how": "zoom", "from": "head"}` into a word of the old screen | `{"how": "flood", "from": "is"}` a colour takes everything (another ground) | `{"how": "wipe", "to": "up"}` something fills | turn (another ground). Vary them; push, zoom and turn need a pause of the voice.

**acts** `{"do", "of": word, list or "all", "at"}`: grow, shrink, dim, fade, colour, lift, fall, shake, punch, press, stretch, lean, split, strike, repeat (n, dy), scatter, letters, move. Also `over` (frames), `scale`, `sx`, `sy`, `dx`, `dy`, `turn`, `alpha`, `colour`, `ease` (out, in, soft, back, hard, bounce), `every`.
**marks** `{"do": underline, strike, ring or box, "of", "at", "colour"}`. **shapes**: `{"kind": rect (x, y, w, h), circle (x, y, r), ring, line, arrow (x, y, x2, y2, thick), "colour", "at", "until", "moves": [{"at", "dx", "dy", "scale", "over"}]}`, x, y = middle, picture 1080 x 1920. **camera**: `[{"do": "punch", "at": word}, {"do": "shake", "at": word}, {"at": word, "zoom": 1.5, "on": word, "over": 14}]`.
Full list, painted moves and how to write your own: `tool/CARD.md`.

## What to show when
| The words | The picture |
|---|---|
| a number that matters | poster, the number alone first and stressed, as a figure (`=`), what it means under it |
| a share ("a quarter") | `dots` with `lit`, 20 or 24 dots, `until` the word; or a `bar` |
| a growing amount | `count`, ending on its word |
| nothing, small, alone | no poster: one small line in an empty picture, after something loud |
| not, wrong, false | `strike` on the word just after it is heard |
| gives up, falls, fails | `lean` turn 9, then `fall` |
| hits, fights | `in` slam + camera shake, red ground |
| again, many, everybody | `repeat`, or `"paint": "burst", "note": {"word": "everybody"}` |
| doubles, spreads | `"paint": "double_words", "note": {"word": "fold", "at": ["is", "what", "doubling"]}`; words over it need a `box` mark |
| everything, the biggest moment | a small quiet line before it, STILL through the voice's silence; then cut or flood ON the word, poster, one word |
| but, yet | cut, the other ground |
| you, the last thought | the first screen's look comes back; end on 1 to 4 words that stay still |

Colour sets that work (ground, text, accent): paper as above; night #12131A #F2EEE6 #FF5A36; blue #1E37D8 #FFFFFF #FFD84A; black #0A0A0A #FFFFFF #FFC400; green #0E3B2E #F4EFD9 #FFB52E. On a ground of the accent colour stressed words take the text colour: give them "ink" for contrast.

## Traps
- **Judge every state, not the end of a screen.** Two words on an empty sheet for a second are a hole.
- All screens loud = shouting. After two or three posters one quiet screen.
- Give away nothing: no flood of colour before the punchline.
- An act must be over before its screen is (the check says so). Falling needs 20 frames, scattering 22.
- `grow` on a poster word pushes it over its neighbours: use `punch`.
- Words painted by a function (`painted`, `paint`) are checked by nobody: look at them.
- Contrast under 4.5 only for giant words. Words stay in x 90-950, y 288-1440.
- At most one movement at a time besides the arriving word. Move with a reason.
- Facts: write only what a source says; a wrong number is the worst fault.
- The picture reader cannot open files in the app's folder (accents in its name): write pictures to look at into `C:/Users/Quan/kinds-work/words/see/`. Write files with relative paths from the shell.

## Not proven
Nobody has watched these films move or listened to them: judged from pictures and numbers. All voices tried: two of Google's, English.
