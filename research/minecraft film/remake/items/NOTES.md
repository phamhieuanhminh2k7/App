# Notes on this remake (helper items)

36 shots, 1353 pictures. I looked at single pictures of every shot and at the finished video as 45 pictures. I did not watch it play.

## Good, I think
- **Every size comes from a sum** (`SHOTS.md`). 84 buttons are 84 real pieces of one block; the cake doubles; the shield is 5.79 m, the axe 7.48 m.
- **The size changes on its word**: "this" (button, cake), "tiny" (boat); on "break" an axe smashes the table.
- **The figure acts**: carries, chops, shakes its head, sinks under 50 kg, is hit by a stick, falls over with the tools. It is built from boxes, so every limb obeys.
- One place with a house, a farm, a lake and a quarry.

## Weak, and why
- **The figure is plain**: no elbows or knees, two eyes (my addition; his may have none).
- **Dust is white cubes**, not smoke.
- **All at noon, no shaders**: flat light. I tried evening: too dark.
- **The lower third is often empty**, to keep things above the subtitles. In the last three shots the small figure still stands behind them.
- The cow (s10), sugar and egg (s13, s14) are weak jokes; the cow turns its head in small jumps.
- s26 begins with several pictures of nothing happening.
- **Guesses in the sums**: hay at 150 kg a cubic metre; nothing boils away from the cake.
- `smooth.py` names 21 steps as uneven. I read them as wanted hits and things that pop in; I did not check each one.
- The word seconds are estimated: on the real voice the hits will miss a little.

## The tool could not
- Draw soft smoke, blur a fast move, light a thing from one side.
- Show the game's boat at another size: mine is built from boxes.
- Tell how big an item is drawn: the shield comes out 0.9 as big and off its middle (measured, `t_shield.py`).

## With twice the time
Elbows and knees, shaders, a different light for each place, softer dust, a shot through the figure's eyes (none now), the real voice's timing.

## To film again
`python "research/minecraft film/remake/items/shots.py" 0 s08` films one shot; `10` instead of `0` films every 10th picture into a trial folder. The place: `world.py`. Its land is still held loaded (`forceload`).
