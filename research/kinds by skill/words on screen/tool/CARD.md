# The card: how a "words on screen" video is written
One file, the **score** (`score.json`), says everything; code sets the letters, times them on the voice, moves them, checks them.
You never write a second: you name a word, and the code knows the frame on which it is heard. Run from the app's folder; `K` = `research/kinds by skill/words on screen/tool/kinetic.py`.

    python "K" check score.json                       checks without a film; WRONG lines have to go, notes are to be thought about
    python "K" look  score.json out.png [3,4]         pictures: the end of every screen; or, for the screens named, one per new word
    python "K" make  score.json out.mp4 [--draft]     the film (1080x1920, 30/s) + "out sheet.png" (a picture a second) + what was measured in it (about 2 minutes)
    python "K" time  script.txt times.json            guessed word times, only while there is no voice

```json
{"title": "...", "times": "times.json",
 "look": {"font": "impact", "case": "upper", "colours": {"paper": "#F2EEE6", "ink": "#16161A", "accent": "#E5391C", "night": "#12131A"}, "ground": "paper", "text": "ink"},
 "screens": [
  {"lines": ["Now", {"say": "*fold*", "in": "slam"}, "it."]},
  {"enter": {"how": "push", "to": "up"}, "ground": "night", "text": "paper",
   "lines": ["Every [fold]", {"say": "*doubles*", "size": "fill"}, "everything"],
   "acts": [{"do": "repeat", "of": "doubles", "n": 1}], "marks": [{"do": "underline", "of": "everything"}]}]}
```
**look**: `font` impact (usual: narrow heavy letters fill an upright picture best), narrow, black, wide, plain, light, serif, serif italic, hand, typewriter. `case` upper, lower, as is. `gap` between lines (34). `colours`: any names. `zone` [90, 288, 950, 1440]: where words may stand.

**`"poster": true`** on a screen: every line gets the whole width, the lines share the whole height, and a line alone stands giant until the next one comes. No sizes needed (`weight` on a line = its share, 1 usual, 2.3 for a stressed line). Rows (dots, bar, count) keep their `h`.

**screens**: each needs at least one spoken word. Every word of the voice stands on one screen, once, in order. Keys: `lines`, `enter`, `ground`, `text` (colour of plain words), `align` center/left/right, `place` middle/top/bottom, `gap`, `acts`, `marks`, `shapes`, `camera`, `creep` (0.04 = slowly 4 % nearer), `paint`.

**lines**, one under the other. A text, or an object:
- `say`: spoken words. `*word*` = stressed: accent colour, and its line fills the width. `[word]` = the word from the screen before flies here and stays (not spoken again); `{word}` = the same, and the voice says it again here (it jumps when heard). Only with `enter` clear. `Twenty-three:=23` = the voice says the first, the picture shows the second.
- `show`: words nobody speaks (needs `at`, a moment).
- `size`: s 90, m 150 (usual), l 220, xl 320, fill (as wide as the zone), or points (100 at least for spoken words). `font`, `colour`, `align`, `case`, `gap` (above it), `turn` (degrees), `xy` [x, y] = outside the pile, its middle there. `crop`: true = cut by the edge on purpose. `painted`: true = the paint function draws it.
- `in`, how each word comes: pop, cut, rise, drop, slam, left, right, letters, grow, stretch.
- `row` instead of words: `space` (h) | `bar` (from, to 0-1, h, at) | `dots` (n, lit, cols, h, at = they come, until = the lit ones light up) | `circle` (h, at) | `count` (from, to, format "{:,.0f} m", h, until = the word on which it ends, over).

**A moment** (`at`, `until`): "fold" = when that word of this screen is heard; "fold#2" the second one; "fold+6" six frames later; "start"; "end-10".

**enter** (how the screen comes): clear (usual: the old words go), cut, push / wipe / turn (`to` up, down, left, right), zoom (`from` a word of the old screen: the camera dives into it), flood (`from` a word: the new ground grows out of it).

**acts** `{"do", "of": word or list or "all", "at"}`, words that act: grow, shrink, dim, fade, colour, lift, fall, shake, punch, press, stretch, lean, split, strike, repeat (n, dx, dy, every), scatter, letters, move. Also `over` (frames), `ease` (out, in, soft, back, hard, bounce, line), `scale`, `sx`, `sy`, `dx`, `dy`, `x`, `y`, `turn`, `alpha`, `colour`, `anchor` (top, bottom, left, right), `every` (frames between the words of a list).

**marks** on words: underline, strike, ring, box (`of` a word or list, `at`, `colour`, `thick`, `pad`).

**shapes**: rect (x, y, w, h, round), circle (x, y, r), ring (x, y, w, h, thick), line and arrow (x, y, x2, y2, thick). x, y = middle, in points of 1080 x 1920. `at`, `until`, `in` grow/fade/cut, `back` false = in front of the words, `moves` = list like acts without `of` (also `w`, `h` are not moved: use `sx`, `sy` with `anchor`).

**camera**: `{"at", "zoom", "on": word or [x, y], "turn", "over", "ease"}`, or `{"at", "do": "punch" or "shake", "power"}`.

**ready paints** (`"paint": "name", "note": {wishes}` on a screen; full wishes: read the head of each function in `tool/paints.py`): `fold_sheet` a sheet with a word that folds and thickens | `thick_word` letters get deep | `double_words` one word becomes 2, 4 ... 256 | `double_pile` a pile doubles | `give_up` letters let go and drop | `level` a colour rises by doubling and fills the picture | `climb` a hero passes marks | `tip` a word nearly falls and gets up | `burst` copies of a word fill the picture.

**paint** (when nothing above can do it): `"code": "moves.py"` in the score, `"paint": "name"` on the screen, and there `def name(k, f, s):` called for every picture, f = frame. `s.at("fold+6")` a moment, `s.box("fold")` x, y, w, h of a word at rest, `s.t0`, `s.t1`. Draw with `k.rect(x, y, w, h, colour, turn=0, alpha=1, round=0)`, `k.circle(x, y, r, colour, alpha)`, `k.ring(x, y, rx, ry, thick, colour, part=1)`, `k.line(x1, y1, x2, y2, thick, colour, part=1)`, `k.arrow(...)`, `k.text(words, x, y, size, colour, font=None, turn=0, alpha=1)`. It lies under the words; `"over": true` on the screen = above them.
Under `look`, `"blur": false` switches the blur of fast moves off.
