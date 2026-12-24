# Notes of `figure`

31 shots. I looked at 8 pictures of every shot and at one a second of the finished video. Nobody watched it move.

## Good
- **The sizes are worked out** (`SHOTS.md`): button 4.4 times, cake 2, boat 2, shield 4.2, axe 6.5. The block really is cut into 85 pieces of a button's size, and the same pieces fly to the wall.
- **The figure acts**: the half-slab man is built from six boxes, so every joint is mine. He presses, chops, sits, rows, jumps back, hangs from the axe.
- Sizes change and blocks land on or close to their word. The boat grows in three tiny steps, then all at once.
- No repeated picture (`smooth.py`). The steps it names fall on hits, labels and camera shakes; I checked the last one picture by picture.

## Weak, and why
- **The lower third is often empty grass or stone.** Most shots are two things side by side; an upright picture then has nothing below. The towers (milk, planks, stones) are better.
- The figure has no face and is grey on grey in the smithy.
- "A tiny bit bigger" is shown as twice as long. I took his words as a joke; that may be wrong.
- The cake keeps all 3000 litres: nothing boils off, no air. The 50 kg bale is a guess.
- Subtitles cross the figure's body and some things (cake, boat). Labels do not.
- The button shots are brown on brown. The axe has no size label.
- No view through the figure's eyes, which the sister video has.
- Shots do not get much shorter towards the end.

## What went wrong on the way (for the next one)
- `summon` with whole numbers moves a thing by half a block: every shot was off by 0.5. Write `1000.000`.
- A text that faces the camera must be placed by `tp`, not by `translation`.
- Things facing east or west are dark: film toward north or south.
- Cheap stills of all shots in one job (about a minute) found nearly every fault before filming.

## The tool could not
Real light and shadow, blur on fast moves, telling beforehand what fits in the picture.

## With twice the time
Plan every shot upright, one shot through his eyes, faster cuts at the end.
