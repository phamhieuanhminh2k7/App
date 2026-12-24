# Figures that act, with nobody playing

**Yes.** Best actor: the **mannequin** (a real player body). Best clock: **frozen, one game tick per picture, settle 4**.
All clips were looked at as sheets and single pictures; nobody watched them play. Smoothness was measured (`measure.py`).

## Works
**A player figure** (`t1_stand`)
```
summon mannequin 1000.5 -60 0.5 {Rotation:[-90f,0f],Tags:["fig_w"],hide_description:1b,profile:{texture:"entity/player/wide/steve",model:"wide"},equipment:{mainhand:{id:"minecraft:iron_pickaxe"}}}
```
- Skins seen: `wide/steve`, `slim/alex` (with `model:"slim"`), `wide/zuri`. Helmet, chestplate and hand items show.
- `hide_description:1b` is there to hide the "NPC" label (from the wiki, not tested without).
- Poses: `data merge entity @e[tag=fig_m,limit=1] {pose:"crouching"}`; also `standing`, `sleeping`, `swimming`.

| | looks | can do |
|---|---|---|
| mannequin | a player | walk with legs moving, turn, nod, swing, hold, wear, crouch, lie |
| armor stand (`ShowArms:1b`, `Pose:{RightArm:[-90f,0f,0f]}`) | wooden limbs, player head | any arm angle, held still |
| villager (`NoAI:1b`) | good, arms folded | stands; with AI it walks by itself |

**Smooth walking** (`t2_walk_step4`). Once: `tick freeze`. Then for every picture:
```python
{"cmd": [f"tp @e[tag=fig_w,limit=1] {x:.4f} -60 0.5 {yaw:.2f} {pitch:.2f}", "tick step 1"], "settle": 4, "file": ...}
```
x grows by 4.317/30 = 0.144 a picture (a player's walking speed). Last frame: `tick unfreeze`, `tick rate 20`.

| way | head moves per picture (even = about 20) | legs |
|---|---|---|
| clock runs, settle 2 | 8 to 34: jerky | nearly stiff |
| clock runs, settle 4 | 20 to 22: smooth | nearly stiff, he glides |
| one tick, settle 2 | 10 to 28: a hitch every 12 pictures | real strides |
| **one tick, settle 4** | **20 to 21: smooth** | **real strides** |

Legs swing by the distance moved per game tick (my explanation; it fits).
Slow down over 8 pictures, turn over 12. The head turns first, the body follows.

**Doing things** (`t3_do`)
- `swing @e[tag=fig_m,limit=1] mainhand whack 9t`: 9 ticks = 9 pictures. `offhand` works too.
- `item replace entity @e[tag=fig_m,limit=1] weapon.mainhand with diamond` changes what he holds.
- `rotate @e[tag=fig_m,limit=1] <yaw> <pitch>` turns him; pitch 20 looks down.
- A block "breaks": `particle block{block_state:"minecraft:diamond_ore"} x y z 0.05 0.2 0.2 0 4 force`, then `setblock ... air`.

**Walking by themselves** (`t3_villager`), also at one tick per picture:
- A jobless villager (`VillagerData:{profession:"minecraft:none",level:1,type:"minecraft:plains"}`) walks to a lectern,
  turns librarian with green sparks. About 0.11 blocks a picture.
- `summon wandering_trader ... {wander_target:[I;1003,-60,4]}` walks toward that place, stops 1 to 2 blocks short.

**Two figures** (`t4_two`): yaw -90 and 90, 1.5 apart, camera 4.7 to the side, fov 50. They nod (pitch 0 to 14) and
gesture (`swing ... 14t`). Close shot: 1.8 to 1.4 blocks from the face, fov 40. The face is sharp and fills the picture.

## Does not work / traps
- **Common tags hit other people's things.** My tag `a` changed another helper's Item Display three times (08:19:44-46).
  Use tags with your own name in front.
- A villager with AI is not an actor you can trust: in one run it stayed at the lectern, in the next it walked past the
  camera out of the picture. Film only the walk, or use a mannequin.
- `fall_flying` looked the same as `swimming` on a standing mannequin.
- `sleeping` moves the body sideways: he left my picture. Aim the camera again.
- The mouth and eyes do not move. Poses change at once, with no in-between.
- Facing south, east is on the LEFT of the picture. The tool is in the right hand: film from that side.
- One tick per picture at 30 a second plays the world at 1.5 speed: falling things, particles, mobs.

## Not tried
A real player's skin by name, a custom skin file, riding, jumping, stairs, eating, bow, a mob led by a leash, changing
`wander_target` midway, arm angles on a mannequin (I found no key for it on the wiki).

## What the tool lacks
- `mc_film.walk(tag, points, speed)`: the smooth-walk recipe in one call.
- A "one tick per picture" switch that freezes, steps, waits for the tick to arrive, and unfreezes even after an error.
- A way to try one still ahead of the line: framing mistakes cost 20 minutes each.
