# Items, recipes, words, markers: findings

Every command below comes out of `lib.py` here (`item`, `text`, `box`, `merge`, `tp`). Camera south of the stage, looking north: right of the picture = +x.

## Works
**Items (1a, 1b).** Best: `item_display:"gui"` and `Rotation:[180f,0f]`. It looks like the inventory: sword to the right, blocks tilted.
```
summon item_display 2000.5 -54 0.5 {Tags:["items_all","items_big"],item:{id:"minecraft:diamond_sword",count:1},item_display:"gui",transformation:{translation:[0f,0f,0f],scale:[2.4f,2.4f,2.4f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},Rotation:[180f,0f],brightness:{sky:15,block:15}}
```
- Without the 180 it is the back: mirrored sword, chest without its lock.
- A block that turns: `on_shelf` (stands straight, full size). In `gui` it is tilted and shows its bottom from behind.
- Grow, turn, shrink: each picture a `data merge entity @e[tag=items_big,limit=1,x=2000,y=-60,z=0,distance=..70] {transformation:{...}}` with a new scale and `left_rotation`.
- Change the item in place: merge `item:{id:"minecraft:golden_apple",count:1}`.

**Recipe (2a).** Panel and places are flat `block_display` boxes, items `gui` 0.95 big. They pop in one by one, fly in a small arc by one `tp` per picture, and a golden apple pops out with `particle end_rod`.

**Smooth or exact (2b, measured in 60 pictures).**
- Our own position every picture (`tp`, or `translation`): equal steps, 8.5 to 9 pixels. **Use this.** Any curve, and it follows the picture number.
- The game's gliding (`start_interpolation:0,interpolation_duration:180`): just as even, but it counts game ticks. One picture took 6 ticks in that job, so 180 ticks were over after 30 pictures, not 60. Straight and even speed only. `teleport_duration` is the same (59 tried).
- Late pictures (2c): on the mod after 08:39 a `tp` with settle 2, 3, 4 or 6 is in its own picture, 12 of 12. Before, displays came one picture late: clips 1b, 2a, 2b, 3a, 4 and 5 are from then (even, but one picture behind the camera).

**Words (3a, 3b).**
```
summon text_display 2000.5 -56.9 0.5 {Tags:["items_all","items_n"],text:{text:"0",color:"#ffe14d",bold:true},background:0,shadow:1b,transformation:{...scale:[7f,7f,7f]...}}
```
- `background:0` = none; otherwise one signed number for see-through + colour (`argb()` in `lib.py`). Without a background use `shadow:1b`.
- Camera 8 away, fov 60: scale 2 to 2.4 is a readable line of about 15 letters over the width; scale 7 bold is a big number of 4 figures (it fills the width).
- Counting: merge `text:{text:"575",...}` every picture. All shown whole.
- `billboard:"center"` always faces the camera; without it the words lie on the wall (0.05 in front of it) and slant as the camera goes round. `vertical` turns sideways only.

**Markers (4).** Arrow of boxes that bobs; ring of 20 small boxes that closes and turns; `Glowing:1b` with `glow_color_override:16776960` (thin clean yellow line); the others go dark (`brightness` 15 to 3) while the one grows. The last is the clearest, the arrow second. Dust particles are ragged: weakest.
- A REAL block (4b, night): a `block_display` of the same block, 1.004 big, laid over it; `brightness` 0 to 15 and `Glowing:1b` on that copy. `setblock ... redstone_lamp[lit=true]` lights the lamp and everything round it.

**Instead of the crafting screen (5).** The camera leans over a real table; items (0.2 big, lying: turned 90 degrees round x) land on its own drawn grid 0.22 apart, rise, circle, join; the pickaxe pops out. Or the panel of 2a.

## Does not work / traps
- `gui` with `billboard:"center"` shows the back (`Rotation` is ignored). Turn it: `left_rotation:[0f,1f,0f,0f]` (seen right in 4b), or use `fixed`.
- `head` sits higher; `ground` is half size; the hand settings stand edge-on.
- Colours come out darker than the block's name: a face to the south is shaded even with brightness 15. Use the lighter block.
- A block display grows from its corner: `boxtr()` moves it back to its middle.
- "That position is not loaded" and "done N" can come together: read the log. `shoot()` does, and films again.
- `brightness` and `Glowing` act on displays only, not on real blocks.

## Not tried
Own fonts or pictures (resource pack), text wider than the picture, enchanted shine, moving text letter by letter, a real crafting screen.

## What the tool lacks
- Failed commands of my job in the answer of `run`: the log is shared and long.
- A fixed number of ticks per picture: then the game's own gliding and particles could be timed.
