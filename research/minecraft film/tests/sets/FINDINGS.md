# Sets: a place built and lit by commands

**Yes.** A whole outdoor place (about 1,100 commands) stands in about 1 second and looks like a real place. All of it is in `stage.py`; every function returns a list of commands:

```python
from stage import *
frames = [warm(X, Z)] + build(env("noon") + clear(X, Z) + outdoor(X, Z)) + [{"settle": 60}] + shots
```

## Works
- **Outdoor stage** `outdoor(x, z)`: hills all round hide the flat edge, five grounds, pond, path, house, flowers, lamps.
  Trees: `place feature oak 5010 -60 9` (also birch, spruce, cherry...). Good from low and from above (`stage.mp4`).
  From higher than about 20 blocks the flat land behind the hills shows.
- **Room** `room(x, z, front=False, roof=True, light="lantern")` (`room ... sheet.png`). Leave out the near wall, or stand in a corner with `fov` 80. At noon the window alone is enough.
  At midnight with no lamp it is nearly black. Then:
  - torches or lanterns: warm and clear;
  - `setblock x y z light[level=15]`: the same light with no lamp to be seen (level 8 is dim).
  - `effect give @a night_vision infinite 0 true`: works on the camera, but the night sky turns purple. After it: `effect clear @a`.
- **Time** `time set 6000` noon, `12600` sunset, `13200` dusk, `18000` night. The light is right after **2 ticks**. One
  `time set` per frame makes a day pass in 3 seconds (`village day and rain.mp4`). The red sky is only in the west: look to
  small x at 12600.
- **Weather** comes slowly: `weather rain` 100 ticks, `weather thunder` 120 more, `weather clear` 100. In a
  `snowy_plains` biome the rain is snow.
- **Biome** `fillbiome x1 y1 z1 x2 y2 z2 cherry_grove`: right after 2 ticks. Grass, leaves and the sky's colour follow.
  `pale_garden` = grey sky, `the_end` = black sky (clouds stay), desert and badlands = yellow and brown grass.
- **Nether and End** from their blocks: `nether(x, z)`, `end(x, z)`. Best at night.
- **Ready-made**: `place template village/plains/houses/plains_small_house_1 x y z 180`;
  `place structure desert_pyramid x y z` (also pillager_outpost, igloo, swamp_hut). There in the first picture (2 ticks).
  `village(x, z)` sets seven of the game's houses round a fountain; `ready_house(name, x, z, face)` sets one.
- **Speed** (measured between pictures): clear a 119 x 119 plot 1.4 s, build the stage 0.9 s, keep 0.3 s, bring back 0.4 s.
  A new set is all drawn after 10 to 20 ticks; at 2 ticks half is missing.
- **Keep a set**: `keep(x1, y1, z1, x2, y2, z2, "name")` (at most 48 each way), later `bring("name", x, y, z)`. The set
  lives only until the world is closed. `clone` copies a piece.

## Does not work / traps
- `place jigsaw village/plains/town_centers bottom 3 x y z` gave roads, fountain and villagers but **no houses**
  (twice). Why: not known. Use `village()`.
- `place template` leaves black joint blocks (jigsaw) standing; `ready_house` replaces them (list in `houses.py`).
- `place structure` does not start at your spot but at the corner of its 16-block square: look from above first.
- A structure block draws a white frame in the picture: `keep` takes it away after saving.
- The sky does not turn red in a Nether biome: it stays blue by day. Fill the picture with walls or film at night.
- Snowfall leaves snow on the ground.
- Trees are a little different at every build, and a few fail each time ("Failed to place feature", 3 in the village). For the
  same trees in two shots, `keep` the set.
- One `fill`, `clone` or `fillbiome` takes at most 32,768 blocks (known rule, not tested); `box()` cuts it.

## Not tried
- Clips of everything: two clips, the rest is proven by stills.
- `place structure village_plains`: a whole village may be wider than my plot.
- The real Nether or End, fog by command, saving a set to disk.

## What the tool lacks
- Going to another dimension (real Nether sky and fog).
- Setting fog and sky colour, and clouds off.
- `run` giving back the failed commands.
- A fixed seed for `place feature`.
