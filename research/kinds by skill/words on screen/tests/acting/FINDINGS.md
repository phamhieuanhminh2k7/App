# Words that act their meaning
Judged from picture strips and numbers; nobody has seen it move. All word times are guessed, and I added pauses (`|0.8` in `scores.py`).
`python build.py` writes the scores; `python strip.py fold.json out.png "1:two-7" 20 1` shows a movement picture by picture. Clips: `<name>.mp4`.

## Works (complete lines in `scores.py`)
Copy `moves.py` beside the score, `"code": "moves.py"`. Wishes go into the screen's `note`. Hide a word the function draws itself: `{"do":"fade","of":"fold","at":"start-1","over":1}`.

1. **The hero, a sheet that folds** (`fold`; best). The next word is on the back of the flap, so something is readable again 3 frames after the crease. Fold 11 frames, start 7 before the word; the camera comes nearer meanwhile. The block at 7 folds has its true proportions.
   `"paint":"fold_sheet","note":{"faces":[["paper","start"],["2","two-7"],["4","four-7"]]}` (`first`: folds already done, to go on in a later screen)
2. **Thick** (`fold`): depth doubles on each word. `"paint":"thick_word","note":{"word":"thick","at":["as","a","finger"],"first":12}`; leave a gap of 280 below.
3. **One word becomes 256** (`double`): copies are born pale, turn accent; 7 frames each. `"paint":"double_words","note":{"word":"fold","at":["is","what","doubling","does","does+7"],"other":"paper"}`
4. **Passing** (`pass`): the hero stands still, the world runs down past it. `"paint":"climb","note":{"at":[[10,"start"],[23,"start"]],"marks":[[22.98,"TALLEST|BUILDING","line"],[41.8,"MOON","disc"]]}`. At 42 the true lead over the Moon is only 0.2 of a fold: `"near":[1500,"passed-4"]` brings the camera nearer until it is seen.
5. **Nothing, then everything** (`nothing`): the level really doubles, and fills the picture in the last 0.5 s. `"paint":"level","note":{"at":["start","nothing","nothing#2",...,"everything","everything+5"]}`. Ink on both grounds stays readable.
6. **Fights back** (`giveup`), READY acts only: HANDS falls on PAPER (`move`, ease in, 9), PAPER `press` sy .3 anchor bottom, both `shake`, then on "back" `stretch` sy 1.35 ease back 6, HANDS `lift` dy -1500 turn 70, camera shake.
7. **Gives up** (`giveup`): only HANDS falls, letter by letter; GIVE UP stays readable. `"paint":"give_up","note":{"words":["hands"],"at":"up+6","floor":1560}`. Needs 30 frames before the next screen.
8. **Small, looked at** (`nothing`), READY: `fade` the others, then `camera` zoom 4, over 34. Needs 1.5 s of silence.
9. **Nearly falls, gets up** (`giveup`): `"paint":"tip","note":{"word":"failing","at":"failing+5","up":"not#2","far":27}`; 430 free above it.
10. **Doubling pile** (`double`): clear and true up to 32. After that the camera steps back each time and only the number grows.

## Looks cheap or does not work
- Bare letters folding (`foldword`): after the fold it is a dark stump nobody can read. Use the sheet.
- `press` as a fold: it is only squeezed letters.
- `grow` 9 on EVERYTHING: one ends between two letters, on empty ground.
- Two bars side by side for "taller": a school chart (`ready2`).
- All words falling onto one pile: unreadable. Checkerboard colours while doubling: flicker.
- Words such as SIXTEEN on an upright sheet get small: use figures.

## What the tool lacks
- `lean` always turns about the middle: in `matrix`, `anchor` moves only the scaling. Put `T(*a) @ R(turn) @ S(...) @ T(-a)`.
- Two acts of one kind on a word: `fx = {a["do"]: a ...}` in `draw_word` keeps only the last (a second `repeat` wipes the first copy).
- `over: 0` on an act divides by zero in `state` (`q = (f - a["at"]) / a["over"]`), read in the code, not run.
- No way to say "paint draws this word": hiding by `fade` makes `measured` warn falsely, and also hides real gaps ("Again." is never shown in `fold`).
- No warning when an act ends after its screen.

## Not tried
The true voice, a light-ground sheet, `fold_sheet` with other fonts, the whole order in one film. `level` starts at the very bottom, where phone apps lay their buttons.

## My own wrong turns
- Acts later than their screen lasts (give up, small): seen in the strip, one round lost. Count the frames to the next word first.
- `press` at fold+8 and its undoing at "it", which came earlier: nothing moved. Compare the moments first.
- `double_pile` lost doublings when words came faster than its 9 frames (128 went back to 32). Seen in the strip; test with close moments.
- The layer lines were too dense and melted into one brown band. Seen in the strip; now 11 points apart.
- First `climb` hid all spoken words, and the checks found no fault. Seen in the strip; now they hang on the marks.
