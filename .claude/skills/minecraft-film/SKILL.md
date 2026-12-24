---
name: minecraft-film
description: How to film a video's picture inside Minecraft (Java 26.4.1) by code, with nobody playing - a film mod takes a list of frames and saves the pictures. Use when a video, shot or test clip has to be filmed in Minecraft or repaired. Picture only, never sound.
---

# Filming in Minecraft by code

Run scripts from the app's folder, with relative paths (accents in the full path break tools). Below, `MF` = `research/minecraft film`.

Helpers are named by folder: tests in `MF/tests/<name>/`, a 45-second video each in `MF/remake/<name>/`. "New mod" = repaired at 08:39 on 23 December 2026.

## 1. The tool
- **Is a game open?** `C:\Users\Quan\mc-film\mod\run\film\status.txt` says `ready` or `done N` (an old file can too). If others share the game, never start or stop it.
- **Start:** set `JAVA_HOME` to `C:\Users\Quan\mc-film\jdk\jdk-25.0.5.1+2`, then `.\gradlew.bat runClient` in `C:\Users\Quan\mc-film\mod`, in the background.
- **A job** is a list of frames: `cmd` (no slash), `cam` `[x,y,z,yaw,pitch]`, `fov` (whole), `settle` (ticks to wait), `file` (left out = no picture).
- **Several games side by side:** one game films one job at a time, about 4 pictures a second. For work that runs side by side, give each worker a game: copies of the mod's folder lie in `mod2` to `mod5` (own world, own log, own line; start each like the first). Send a job there with `run(..., game="mod3")`. Five games fit in this PC's 32 GB, not six. A game that is not running leaves its jobs waiting for ever: check its `status.txt` first.
- **Log:** `C:\Users\Quan\mc-film\<mod folder>\run\logs\latest.log`. `done N` does not mean the commands worked.

```python
import sys; sys.path.insert(0, "tools")
import mc_film
word = mc_film.run(frames, out, size=(720, 1280), name="clock-s01") # or "error: ..."
mc_film.video(out, "x.mp4") # f00001.png ..., 30 a second
mc_film.sheet(out, "x.png", [1, 20, 40])
```
Ground: first free layer y = -60; a block's middle is +0.5. Yaw: 0 south, 90 west, 180 north, -90 east.

## 2. The way of working
1. **Sums first.** Before any shot. The remakes' rule: times bigger = cube root of (volume in / the thing's own volume); 1 block = 1 m = 16 pixels.
2. **Shot plan** (`SHOTS.md`): frames from-to, words, what is seen, camera, label. The change falls on its word. No hole between shots.
3. **Build the place once**; look at stills of it.
4. **Cheap draft.** Ways that worked:
   - first, boxes without the game (camera `sketch.py`, sets `preview.py`);
   - a few stills of every shot in one job (figure `shots.py look`);
   - every 9th picture (clock `shots.py draft`) or 10th (items `shots.py 10 s08`).
5. **Film**, one job a shot, under 300 frames, numbered as in the whole video, one folder.
6. **Look** at a sheet of every shot (6 to 8 pictures), then one picture a second of the finished video. Read the log.
7. **Measure**: missing pictures, repeats, jumps (`smooth.py`).
8. **Repair** only the bad shot, whole.

**Where the five differ:** items, figure and camera filmed with the clock running, settle 2. Clock and sets froze it and stepped (3b). Camera and figure report no repeated picture. Advice: run for displays only; freeze for water, particles, a mannequin.

## 3. Proven recipes

### Start of every job
```python
["tick unfreeze", "tick rate 20", "gamemode spectator @a", "gamerule spawn_mobs false",
 "gamerule advance_time false", "gamerule advance_weather false", "weather clear", "time set 6000"]
```
Then kill your old tags, build, settle 30+. Last frame: kill your tags, `tick unfreeze`, `tick rate 20`, `time set noon`.

### 3a. A figure that acts
**Use the skinned figure first** (proved 23 December 2026, after the owner said of five remakes: "The problem I see in every video is the skin itself"): the game's real player body in our own stone-grey skin with a half-slab head, eyes and four faces. `MF/tests/skin/FINDINGS.md` has the exact lines; `MF/tests/skin/figure.py` gives the commands (summon, pose, walk, hold, scale 0.5 to 3) and `Twin` (boxes cut from the same skin) for what the body cannot do: falling, lying, free limb angles. Its resource pack must be put into each game once, with the game stopped: `python "research/minecraft film/tests/skin/make_pack.py" mod`. No whole video has used it yet. The table below is what was known before it.

| Kind | For |
|---|---|
| **Own figure of boxes** (six displays or more) | any limb angle, sitting, falling, any size. All five remakes used one: `man()`, `Fig`, `pose()` |
| **Mannequin** | a player's body: walks, nods, swings, wears, holds |
| Armor stand | a held arm angle; wooden |
| Villager with AI | a walk; unreliable |

Mannequin (proved by figure test; mod version not stated):
```
summon mannequin 1000.5 -60 0.5 {Rotation:[-90f,0f],Tags:["fig_w"],hide_description:1b,profile:{texture:"entity/player/wide/steve",model:"wide"},equipment:{mainhand:{id:"minecraft:iron_pickaxe"}}}
data merge entity @e[tag=fig_m,limit=1] {pose:"crouching"}
swing @e[tag=fig_m,limit=1] mainhand whack 9t
item replace entity @e[tag=fig_m,limit=1] weapon.mainhand with diamond
rotate @e[tag=fig_m,limit=1] <yaw> <pitch>
```
Smooth walk: `tick freeze` once, then every picture:
```python
{"cmd": [f"tp @e[tag=fig_w,limit=1] {x:.4f} -60 0.5 {yaw:.2f} {pitch:.2f}", "tick step 1"], "settle": 4, "file": ...}
```
x grows 0.144 a picture. Slow down over 8 pictures, turn over 12.

### 3b. Displays: exact places
Send your own position every picture; not the game's gliding.
```
summon block_display 1000.000 -60.000 500.000 {Tags:["me_a"],block_state:{id:"minecraft:oak_planks"},brightness:{sky:15,block:15},transformation:{translation:[0f,0f,0f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}
data merge entity @e[tag=me_a,limit=1] {transformation:{...all four parts...}}
```
- **Clock running:** changes and camera in one frame, settle 2. On the new mod a `tp` was in its own picture 12 of 12 (items test).
- **Clock frozen:** two frames a picture (sets, `t_lag.py`: 39 of 39 steps even):
```python
frames += [{"cmd": changes, "cam": cam, "settle": 1}, {"cmd": ["tick step 1"], "settle": 2, "file": name}]
```

### 3c. Items, labels, counters (items test, clips mostly old mod)
```
summon item_display 2000.5 -54 0.5 {Tags:["items_big"],item:{id:"minecraft:diamond_sword",count:1},item_display:"gui",transformation:{translation:[0f,0f,0f],scale:[2.4f,2.4f,2.4f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]},Rotation:[180f,0f],brightness:{sky:15,block:15}}
```
- The inventory look, camera in the south. Turning block: `on_shelf`. In a hand: `none` (remakes).
- Text: `text_display` with `text:{text:"0",color:"#ffe14d",bold:true},background:0,shadow:1b`, `billboard:"center"` faces the camera. Counter: a new `text` every picture.
- Camera 8 away, fov 60: scale 2 to 2.4 = 15 letters across; 7 bold = four figures.
- Measure label (line, ticks, number): `measure()` in the kits.
- Clearest marker: `Glowing:1b,glow_color_override:16776960`, the others darker.
- Recipe panel: `MF/tests/items/t2_recipe.py`.

### 3d. Camera (camera test; settle on new mod, roll on old)
```python
from paths import *      # copy tests/camera/paths.py
frames = shots(move((X+.5,G+4,-17), (X+.5,G+4,-8), mid, mid, 60, smooth))
frames = shots(orbit(mid, 13, 3, -90, 30, 60))
frames = shots(turn((X+.5,G+3,-12), 35, -35, 15, -10, 60, smooth))
```
- A cut = the next frame with another `cam`. Slow zoom: `zoom()` + `zoom_finish()`. Tilt: `roll_finish()`, film wider.
- Aim above the subtitles: `cam(eye, at, sy=560, fov=45)` (camera kit) or `aim(...)` (clock `rm.py`).
- Check: `python "research/minecraft film/tests/camera/smooth.py" <folder> [--cuts 31]`. Pace 0.90 to 1.13 good, under 0.55 a repeat, over 1.6 a skip or cut. It names wanted hits too: check by eye.
- Quieter edges: film 1080 x 1920, shrink (camera remake).

### 3e. Things that move by themselves (clock test, new mod)
1. First frame: `tick rate 5`, `tick freeze`, settle 10. Next: summon, settle 25 (a display also needs `tick step 1`).
2. Picture i = 0, 1, 2...: `tick step 1` if `i % 3` is not 0, else nothing. Settle 6. Right speed, slightly jerky: every third picture repeats.
3. If the eye follows a thing, move it yourself:
```
summon falling_block X Y Z {BlockState:{id:"minecraft:red_concrete"},Time:1,NoGravity:1b,Tags:["clock_ck"]}
tp @e[tag=clock_ck,limit=1] X Y Z
```
   Real fall, each tick: `v -= 0.04; y += v; v *= 0.98`.
4. Leave water, fire, pistons, particles, TNT (`summon tnt X Y Z {fuse:30}`) to the step.

### 3f. Sets and light (sets test; mod version not stated)
```python
from stage import *      # copy tests/sets/stage.py and houses.py
frames = [warm(X, Z)] + build(env("noon") + clear(X, Z) + outdoor(X, Z)) + [{"settle": 60}] + shots
```
- Also `room()`, `village()`, `nether()`, `end()`. Same set again: `keep(...)`, `bring(...)`, until the world closes.
- `time set` 6000 noon, 12600 sunset (red only in the west), 13200 dusk, 18000 night. Unseen light: `setblock x y z light[level=15]`.
- Weather needs 100 ticks. Biome: `fillbiome x1 y1 z1 x2 y2 z2 cherry_grove`.

## 4. Traps
**Commands and names**
- `block_state:{id:...}` for displays, `BlockState:{id:...}` for falling blocks; else sand, sometimes silently.
- `summon` with whole numbers shifts by half a block: write `1000.000`.
- One `fill`: at most 32,768 blocks (not tested); `box()` cuts it.
- "That position is not loaded" can come with `done N`: wait or `forceload`.
- `place jigsaw` villages came without houses (use `village()`); `place template` leaves black joint blocks (use `ready_house()`); `place structure` starts at a 16-block square's corner.
- Trees differ at each build; some fail. Structure blocks draw a white frame. Snow stays lying.

**The picture**
- The game shows 1.1 times the `fov` you ask. Outside 30 to 110 it silently becomes 70.
- `gui` items show their back without the 180 turn; `Rotation` is ignored with `billboard:"center"`.
- A block display grows from its corner. The shield hangs half a block off its place; tools are mirrored: use a kit's `shield()`, `axe()`.
- Place camera-facing text by `tp`, not `translation`. A bold m closes up.
- `head` sits higher, `ground` is half size, hand settings stand edge-on. Dust looks ragged.
- Faces to east and west are dark: film toward north or south. Colours come out darker than their name. Grey on grey vanishes.
- `brightness` and `Glowing` work on displays only.
- Rooms inside hills are full of earth: clear first. Mow grass before the lens.
- Chests vanish past 62 blocks, displays past 90 (`view_range:5f` helps). New land fades in: look along the camera's way first.
- From above 20 blocks the flat land shows. Nether skies stay blue: walls or night. `night_vision` turns the night sky purple.
- Zoom by `fov` alone jumps. A cut to nearly the same view may too.
- Mannequin: poses change at once, `sleeping` shifts him sideways, `fall_flying` looks like `swimming`. Facing south, east is on the picture's left.

**Upright frame and subtitles**
- Keep y = 720 to 830 (of 1280) free of what matters.
- All five got an empty lower third. Stack things in height or depth.

**The shared game**
- Your name in every tag; no bare `kill @e`; stay on your plot.
- Time, weather, `tick` are everybody's: set them in every job, put them back.
- A new game's player is no spectator: black pictures.

**Timing**
- Changes and `tick step 1` in one frame race (transformations, sets). The walk recipe (`tp`, settle 4) measured smooth.
- One tick per picture plays 1.5 times too fast; clock running, about 6 times (old mod).
- `tick step 10` needs settle 12 or more. A slow `tick rate` slows the mod.
- Clouds, smoke, particles differ each run: refilm the whole clip.

## 5. What five remakes of one video all got wrong (judged side by side)
Check your own plan against these before filming:
- **The lower third was empty** in all five. An upright picture is filled by a low camera looking up, or by things stacked in height; not by a figure and a thing side by side on the ground.
- **The subject was too small.** The remake judged best was the one whose shots were closest. Fill the picture with the comparison.
- **The raw look of the game:** flat noon light everywhere. Only one changed the light once.
- **A figure without a face** (four of five) has no character.
- **A rule of the model video was skipped by all**: no shot through the figure's eyes. Tick off the model's rules one by one against the shot plan.
- **The number was not on the word**: counters still counting when the word was said. A count ends on its word.
- **The cuts did not get shorter** towards the end.
- **"The check found no repeated picture" was taken as "it is smooth"**, and steps the check named were left untraced.

## 6. Not proven, or not possible yet
- **Nobody has watched any clip move.**
- Shaders: only read about (`MF/online/`). Own skins: not tried.
- Moving faces. The real crafting screen.
- Exact frames for things falling by themselves (sometimes one tick off).
- Motion blur, soft background, decimal `fov`, tilt in the game, real shadows of displays, the game's boat at another size.
- Sound; real word times (only estimated).

## 7. Code to copy
Copy, then change plot, tag, `OUT`, `LOG`. Never edit theirs.
- `MF/remake/figure/kit.py`: boxes, `man()`, `boat()`, `measure()`, `burst()`; `job()` turns a draw function into frames.
- `MF/remake/camera/kit.py`: figure, `fall()`, `cam()`, `project()`, `film()`.
- `MF/remake/items/kit.py`: `Shot` with figure, dust, labels; `film()` mows grass.
- `MF/remake/sets/kit.py`: things by matrices, frozen clock, `trial()` sheets.
- `MF/remake/clock/rm.py`: frozen clock; `Fig`, `Label`, `Burst`, `aim()`.
- `MF/tests/camera/paths.py`: moves, easing, zoom, roll. `smooth.py`: the check.
- `MF/tests/sets/stage.py`: places by commands (needs `houses.py`).
- `MF/tests/items/lib.py`: item, text, box commands; `shoot()` reads the log.
- `MF/tests/clock/lib.py`: pixel measures.
- `MF/remake/camera/sketch.py`, `MF/remake/sets/preview.py`: box drafts, tied to their `shots.py`.
