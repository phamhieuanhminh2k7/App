# A real player figure with our own skin and a half-slab head

**Yes.** Looked at as sheets and stills; nobody watched it move. That the owner meant this by "the skin" is a guess.

## Works
**The pack.** `python "research/minecraft film/tests/skin/make_pack.py" mod2` (that game stopped, then start it) draws `half_slab_pack/`,
copies it to `C:\Users\Quan\mc-film\mod2\run\resourcepacks\half_slab_pack\` and sets in `run\options.txt`
`resourcePacks:["vanilla", "file/half_slab_pack"]`. 
- Skin: `assets/film/textures/entity/half_slab.png` (64 x 64, head see-through), named `film:entity/half_slab`.
- Head: a model of our own with eyes, worn on the head slot. It follows every turn and nod by itself.
```
summon mannequin 7000.500 -60.000 0.500 {Tags:["skin_a"],Rotation:[180f,0f],hide_description:1b,immovable:1b,Invulnerable:1b,profile:{texture:"film:entity/half_slab",model:"wide"}}
item replace entity @e[tag=skin_a,limit=1] armor.head with stick[item_model="film:slab_head_normal"]
```
Faces: `normal`, `blink`, `wide`, `angry`: replace the item. The eyes read from 6 blocks.

**Heads tried** (`t1_heads sheet`): slab drawn on a whole head: still a cube. Lower half only: hollow from above. `smooth_stone_slab` in
the slot: good, no face, a little low. Slab display on the neck: good, but moved by hand. **Our own model: best.**

**Proven** (clip and sheet each; walk recipe throughout):
| | |
|---|---|
| `t2_walk` | real strides, stop, turn, nod, blink |
| `t3_do` | pickaxe swings, block breaks, crouch, diamond |
| `t4_boat` | sits, hands forward, `ride ... mount`; `tp` the boat, he comes along |
| `t5_face` | four faces, 2.3 and 6 blocks |
| `t6_size` | `attribute ... minecraft:scale base set 2`; .5 to 3, grows smoothly |
| `t7_arms` | both arms forward (unseen loaded crossbow), carrying a block; `swimming`, `sleeping` |
| `t8_beside` | beside the old box figure |
| `t9_mixed` | swap to the twin for a stunt |
| `t10_turn` | body turns along |

**Size and walk:** 0.144 a picture gives a normal stride at size 1 and 2. At size 2, 0.288 gives very wide splits.

**The mixed way: the twin** (`Twin` in `figure.py`): six item displays cut from the same skin, any limb angle. On the swap only the
shadow vanished. Thrown back, lay, sat, raised both arms.

## Does not work / traps
- Mannequin: no free limb angles, no falling, no sitting without a seat.
- Turned on the spot, his body stays up to about 50 degrees behind the head. `turn()` shuffles forward and brings it along.
- `kill` on a mannequin shows a red falling body and smoke: `tp` him under the ground.
- A changed pack needs a restart of the game.
- The boat splashes at first; its oars do not row. A slow nod moves unevenly (measured, `t5_face`). The twin has no ground shadow.
- Only `t6` was filmed after the last repair in `figure.py` (`summon()` had used the last place, not the first).

## Not tried
Pack in the games `mod`, `mod3` to `mod5`; a whole video with him; the twin at another size; comparing with a real Half Slab picture
(I found none here).

## Replacement for the skill's section 3a
### 3a. A figure that acts
Use the skinned player, not grey boxes. Once per game (stopped): `python "MF/tests/skin/make_pack.py" mod2` (MF written out), then start it.
```python
sys.path.insert(0, "research/minecraft film/tests/skin")
from figure import Fig, Twin, walk, turn      # copy figure.py; its shoot() clears its own plot at x 7000 in mod2
a = Fig("my_a", (x, -60, z), yaw=90, hold="iron_pickaxe")
a.summon(); a.at(x, y, z, yaw, pitch); a.face("blink"); a.swing(9); a.pose("crouching"); a.scale(2); a.arms_out(); a.ride("my_boat")
```
Calls return commands. `tick freeze` once; every picture: commands + `tick step 1`, settle 4. `walk()` gives places, 0.144 a picture
at any size. `turn()` turns the body too. Faces: normal, blink (4 pictures), wide, angry. Eight unfilmed steps first.
Falling, lying, sitting on the ground, arms up: swap to `Twin(tag, at, face, hold)` in the same picture and `tp` the mannequin under
the ground (never `kill` in view).
