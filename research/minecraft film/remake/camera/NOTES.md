# Notes on my remake (camera)

I looked at pictures (sheets), never at the video moving. 33 shots, all 1353 pictures, no repeated picture (measured).

## Good, I think
- **Sizes are worked out** (`SHOTS.md`) and built to the pixel: button 1.65 m, cake 1.80 m, boat 4.0 m, shield 5.8 m, axe 7.0 m.
  The block really is cut into 84 whole buttons (checked by code); the scraps are enough for the 85th, in his hand.
- **The figure acts.** I built it from six boxes with joints, half a slab for a head: it carries, chops, sits, rows, is thrown over.
- Each size changes on its word. Every claim has a joke: the old boat drops into the new one, seven people follow, the axe
  crashes into the house and the shield falls on him.

## Weak, and why
- **The figure has no face**, so its feeling is only in arms and head.
- **The boat is made of planks**, not the game's own boat: the game cannot make its boat bigger.
- "Tiny bit bigger" is shown as twice as long. The sum says so and I read his words as a joke. If he meant it, I am wrong.
- The small shield and axe are shown first, the giant ones only at the end, so "a shield" and "a stone axe" have no big answer
  on their own word.
- The other people stand in the boat; you see mostly heads.
- At the end of shot 28 the second stick has left the picture. In shot 33 the shield's grip looks like a black box.
- In many shots the lower third is only ground. The axe leaves no hole in the roof.

## What the tool could not do
- Bend a player's arms: hence my own figure. Shadows under built things: only a round spot.
- It shows 1.1 times the `fov` asked for (measured).

## What helped most
- `sketch.py` draws a shot as plain boxes in a second, without the game. Most framing faults were found there.
- Filming at 1080 x 1920 and shrinking gives quieter edges.

## With twice the time
A broken roof, a face, real seats for the people, motion blur on the falls, and closer hands.

## Run it again
`world.py` (the places) · `all.py everything big` (film) · `judge.py` (numbers) · `timing.py finish` (subtitles).
