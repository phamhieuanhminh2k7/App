# Notes: blocks
Judged from stills and numbers only; nobody has watched it move. The film is `film.json`, written by `make.py` + `story.py`.

**Good.** One rule carries the story: standing up = claimed, lying flat = not. So the piece is a pit in the first and last picture, each side's map is seen as a block, and the hot potato is a real thrown block. Ten slices show "ten times".

**Weak.**
- The lower 40% is empty Sudan in most shots: the piece hangs on Sudan's north edge.
- Blocks are thin: the piece is only 30 km deep, so a higher wall in front hides it. Sudan's block shows almost no wall (its south is outside the picture); only its darker colour says it stands.
- 14 to 18 s is slow: the new line waits at the corner until "dips".
- The slices are a tenth of the triangle as drawn: 0.92 of the piece, not 1.
- "Earth" shows only north-east Africa.
- Small splinters remain at the thrown block's sharp corners.

**Faults of `check` left.** About 750 are false: every step of a sinking block is counted, also outside the picture. Line tips outside: lines come in from the edge on purpose. Crown on girl, cross on flag: meant. "Sudan" 0.6 s: returns at "Simple".

**Wishes for the tool.** `raise` with a list of [height, second, seconds], so a land can sink and change colour; `height` for lines, icons and labels, so they lie on a block; walls without holes; `edge` for `carry`; no crash when a block's top is behind the camera.

**Wrong turns.**
- Sinking was made of 30 small paints a second: 1,735 things, render up to 7 minutes.
- High blocks under a close camera broke the tool; the far lands now sink before the camera arrives.
- The piece's yellow at "dips" lay under Sudan's paint: only a large still showed it.
- Whole-picture colour jumps at 8, 12 and 53 s: found by `moves.py` after the first render; colours now blend.
