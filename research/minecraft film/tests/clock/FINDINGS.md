# The game's clock (helper `clock`, Minecraft 26.4.1)
Numbers are from the repaired mod unless marked; heights measured in the pictures by code.

## Works
- **`tick freeze`** stops falling, water, pistons, TNT, animals, particles, display turning, and also fire and water textures, smoke and clouds. Only a glow near fire still moved, by 1 or 2 shades of 255.
- While frozen, new blocks and animals show at once. A new **display or particle needs one `tick step 1`**.
- Frozen, never stepped: a display obeys `tp` and `rotate`. A new `transformation` or `block_state` shows only after a step.
- **`tick step 1` per picture** moves everything one tick. A 20-tick display turn took 20 pictures.
- **Moved by you, exact at 30 a second.** One falling block, one display: smooth on every picture, also those without a step; the block within 0.02 blocks, 0.08 near the ground.
  `summon falling_block X Y Z {BlockState:{id:"minecraft:red_concrete"},Time:1,NoGravity:1b,Tags:["clock_ck"]}` then each picture `tp @e[tag=clock_ck,limit=1] X Y Z`.
  Real falling, each tick: `v -= 0.04; y += v; v *= 0.98`.
- **TNT** (`summon tnt X Y Z {fuse:30}`): filmed at 2 ticks for 3 pictures; it goes off on tick 30.
- `tick sprint 15` while frozen jumps 15 ticks ahead at once, then stays frozen.

## Does not work / traps
- **Clock running:** 3 to 5 ticks pass per picture, unevenly. The clip is about 6 times too fast (before the repair).
- **Slower `tick rate`, not frozen:** the mod slows too. At 5: still 4 ticks a picture, 1.25 pictures a second (before the repair).
- **A thing falling by itself is sometimes shown one tick ahead**, then put right. At rate 20: 6 of 26 pictures. Likely cause (a guess): the game's server and picture halves race. A longer settle did not cure it. `tick rate 5` before the freeze, the summon in its own frame and settle 6 made it rare, not gone: two runs clean, a third slipped once for about 6 pictures. Rate 2 with settle 14: one run, clean.
- 30 pictures against 20 ticks: every third picture repeats (steps 1,1,0). Right speed, slightly jerky. In-between pictures by ffmpeg (`fall between.mp4`) smear the block.
- `tick step 10` needs settle 12 or more.
- Falling block: `BlockState:{id:...}`. `{Name:...}` or `block_state` gives sand; the second without any error in the log.
- The camera sees about 1.1 times the `fov` you ask.

## The same job twice
- Same pixels: piston, display turning, TNT before its smoke.
- Different: fire and smoke, particles, clouds, the item's spin, the animal's walk, the shape of the explosion and which blocks it breaks.

## Cost (pictures a second)
settle 2: 4.0 | settle 3: 3.3 | settle 4: 2.9 | rate 5, settle 6: 1.8 | rate 2, settle 14: 0.8.
Smallest settle proven: 3 (moved things, display turn). 2 is not proven.

## Not tried
Minecarts, weather, redstone chains, long scenes, `tp` of animals. Nobody watched the clips play: only sheets and numbers.

## What the tool lacks
- Before each picture, copy every thing's place from the server half to the picture half: would end the one-tick slip.
- A picture between two ticks (set the part-tick while frozen): true 30 a second for things that move by themselves.
- A fixed seed for particles: the same clip twice.

## The recipe: to film something that moves by itself, do this
1. First frame: `tick rate 5`, `tick freeze`, settle 10. Next frame: summon, settle 25, no picture (a display also needs `tick step 1`).
2. Each picture i = 0, 1, 2...: `tick step 1` if `i % 3` is not 0, else nothing. Settle 6. Join at 30 a second.
3. If the eye follows it (a block, an item, a prop), do not let it move alone: `NoGravity:1b` and `tp` it to its height at tick `i * 2 / 3`. If only such things move, rate 20 and settle 3 are enough.
4. Leave water, fire, pistons, particles and explosions to the step.
5. Last frame: `tick unfreeze`, `tick rate 20`.

Best clips: `fall entity right share`, `tnt`, `all step` (20 a second).
