# Displays and figures by command (Java 26.4.1)

Read online, nothing run in the game. Marks: **[W]** wiki page or changelog that is current for this version; **[O]** older version, may have changed; **[G]** my guess. Commands are built from field lists, so [W] means the fields are documented, not that the line was tested. No leading slash (mc_film).

## Changed names (check first)
- Block states are now `{id:..., properties:{...}}`; old `Name`/`Properties` are gone (26.3) [W].
- Text is an SNBT object, never a JSON string: `text:{text:"Hi",color:"gold"}` (1.21.5) [W].
- Game rules are snake_case: `advance_time`, `advance_weather`, `spawn_mobs`, `send_command_feedback` (1.21.11) [W].
- `time` works on world clocks (26.1); `time set noon` still valid [W].
- Entity movement smoothing changed in 26.3 and stuttered; fixed in 26.4 [W].

## Summon displays
```
summon block_display 1000 -60 0 {Tags:["a"],block_state:{id:"minecraft:oak_stairs",properties:{facing:"east"}}}
summon item_display 1000 -59 0 {Tags:["b"],item:{id:"minecraft:diamond_sword",count:1},item_display:"fixed"}
summon text_display 1000 -58 0 {Tags:["t"],text:{text:"Hello",color:"gold",bold:true},billboard:"center",background:0,shadow:true,see_through:false,line_width:200,alignment:"center",text_opacity:-1}
```
[W]
- Pivot: block = its bottom north-west corner (centre it with translation -0.5); item = its middle; text = bottom middle [W].
- `item_display`: none, thirdperson_lefthand/righthand, firstperson_lefthand/righthand, head, gui, ground, fixed [W].
- `background` is ARGB int (alpha under 26 = invisible; 0 = none). `default_background:true` overrides it [W].
- Text has one visible side unless billboard turns it [W].

## Fields on all three [W]
```
data merge entity @e[tag=a,limit=1] {transformation:{translation:[-0.5f,0f,-0.5f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}
data merge entity @e[tag=a,limit=1] {transformation:{left_rotation:{angle:0.785f,axis:[0f,1f,0f]}, translation:[0f,0f,0f],scale:[2f,2f,2f],right_rotation:[0f,0f,0f,1f]}}
data merge entity @e[tag=a,limit=1] {brightness:{sky:15,block:15},view_range:4f,shadow_radius:0.5f,shadow_strength:1f,width:0f,height:0f}
data merge entity @e[tag=a,limit=1] {Glowing:1b,glow_color_override:16711680}
```
- All four transformation parts are required together. Order applied: right_rotation, scale, left_rotation, translation. Quaternion is [x,y,z,w]; angle is in radians. A 16-number row-major matrix also works.
- `billboard`: fixed, vertical, horizontal, center.
- `width`/`height` 0 = never culled (default). `view_range` x 64 x the entity distance setting = draw distance.
- Glow does not work on text displays (bug MC-308941).
- `shadow_radius` is the ground shadow; `shadow` (text only) is the letter shadow.
- A display is invisible for its first tick.

## Smooth movement
```
data merge entity @e[tag=a,limit=1] {start_interpolation:0,interpolation_duration:20,transformation:{translation:[0f,3f,0f],scale:[1f,1f,1f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}
data merge entity @e[tag=a,limit=1] {teleport_duration:20}
tp @e[tag=a,limit=1] 1005 -60 0 90 0
```
[W]
- Interpolated: transformation, shadow_radius, shadow_strength, background, text_opacity. Not: block, item, text, brightness, billboard.
- `start_interpolation` is a delay in ticks and is not saved; send it with every new target. The wiki also describes it as a game time: unclear.
- `teleport_duration` (0 to 59) smooths `tp` moves and turns.
- The two timers can drift apart; the wiki says set both durations to 1 to keep them in step (MC-295859).
- A turn of 180 degrees or more in one step takes the short way or is ambiguous; split it [G].
- **For filming [G]:** keep both durations 0, compute every frame's value in your script and send it, `settle` 2. A game-run tween is timed in ticks, and pictures here are not taken one per tick.

## Mannequin (player figure, 1.21.9+)
```
summon mannequin 1000 -60 0 {Tags:["m"],Rotation:[180f,0f],immovable:true,NoGravity:1b,hide_description:true,pose:"standing",main_hand:"right",profile:{texture:"entity/player/wide/steve",model:"wide"},equipment:{mainhand:{id:"minecraft:iron_sword",count:1},head:{id:"minecraft:leather_helmet",count:1}}}
data merge entity @e[tag=m,limit=1] {pose:"crouching",hidden_layers:["cape","hat"]}
data merge entity @e[tag=m,limit=1] {profile:{name:"Notch"}}
swing @e[tag=m] mainhand whack 6t
attribute @e[tag=m,limit=1] minecraft:scale base set 2
```
[W] (equipment format [O])
- `pose`: standing, crouching, swimming, fall_flying, sleeping. Nothing else.
- Skin: `name` or `id` downloads from Mojang (needs internet, takes a moment). `texture` is a path under `textures` in a resource pack (no download); also `cape`, `elytra`, `model` wide/slim. Default is slim Alex.
- A custom skin file therefore needs a resource pack, or `properties:[{name:"textures",value:"<base64>"}]`.
- Name plate: `CustomName:{text:"Bob"},CustomNameVisible:1b`. `description:{text:"..."}` is the line under it ("NPC" if omitted).
- No AI, no `NoAI` tag. It cannot pose single limbs, walk by itself or show expressions. It takes damage (`Invulnerable:1b`).
- Whether `tp` steps make its legs swing, and whether the body lags the head: not stated; test. [G: both yes]

## Armor stand
```
summon armor_stand 1000 -60 0 {Tags:["s"],NoGravity:1b,ShowArms:1b,NoBasePlate:1b,Rotation:[180f,0f],Pose:{Head:[10f,0f,0f],Body:[0f,0f,0f],LeftArm:[-10f,0f,-10f],RightArm:[-90f,0f,0f],LeftLeg:[20f,0f,0f],RightLeg:[-20f,0f,0f]}}
data merge entity @e[tag=s,limit=1] {Pose:{RightArm:[-45f,0f,0f]}}
item replace entity @e[tag=s] armor.head with minecraft:carved_pumpkin
```
[W] fields; angles in degrees; no tween, send each frame.
- `Invisible:1b` hides the stand, keeps items. `Small:1b` half size. `Marker:1b` no hitbox. Scale with `attribute` as above.
- Send the whole `Pose` each time: missing limbs may reset [G].
- Cannot: bend elbows or knees, wear a skin (only armor, heads, items).

## Mobs as actors
```
summon zombie 1000 -60 0 {Tags:["z"],NoAI:1b,Silent:1b,Invulnerable:1b,PersistenceRequired:1b,Rotation:[180f,0f]}
```
[O] Monsters cannot be summoned on Peaceful [W]. NoAI mobs do not fall or walk; move with `tp`; no posing. Zombies/skeletons burn at noon unless wearing a helmet [O].

## Figures built from displays
Each body part is its own display (block_display for boxes, item_display with a player head for a face: `item:{id:"minecraft:player_head",count:1,components:{"minecraft:profile":{name:"Notch"}}}` [O]). Summon all at one root point; place each with `translation`; give all one tag. To bend a joint, your script computes new translation + left_rotation for that part and every part below it. Any shape and pose; no help from the game. Community tools (BDEngine, Animated Java) generate such commands [O, not checked].
```
ride @e[tag=part,limit=1] mount @e[tag=root,limit=1]
ride @e[tag=part,limit=1] dismount
```
[W syntax] One rider per command. Simpler than riding: `tp @e[tag=fig] x y z yaw 0` with all parts at one point; yaw then turns the whole figure, offsets included [G].

## Per-frame commands
```
tp @e[tag=s] 1000.2 -60 0 90 0
tp @e[tag=s] 1000 -60 0 facing entity @e[tag=z,limit=1] eyes
rotate @e[tag=s,limit=1] 90 0
rotate @e[tag=s,limit=1] facing 1005 -59 0
execute as @e[tag=fig] run data merge entity @s {brightness:{sky:15,block:15}}
execute as @e[tag=fig] at @s run tp @s ~0.1 ~ ~
data modify entity @e[tag=t,limit=1] text set value {text:"2"}
data merge entity @e[tag=a,limit=1] {block_state:{id:"minecraft:gold_block"}}
item replace entity @e[tag=b] contents with minecraft:apple
```
[W syntax]
- `data` takes exactly one entity and cannot edit players. `tp` takes many. `rotate` takes one.
- `tp x y z` without rotation keeps the rotation. Yaw: 0 south, 90 west, 180 north, -90 east.
- New in 26.3: `item override`, `item fill`, `swing` with animation and time.
- Cost: defaults allow 65536 commands in one chain (`max_command_sequence_length`) [W]. Hundreds per frame should be fine; `@e` searches are the slow part, so use tags and `limit=1`; `data` costs more than `tp` [G]. Measure.
- Clean up: `execute positioned 1000 -60 0 run kill @e[type=!player,distance=..60]`.

## Not found
No display-field changes named in the 26.1 to 26.4.1 pages I searched (searched by keyword, not read in full). 26.1+ changed how block displays draw special blocks: chests, banners, skulls, beds now follow `facing`/`rotation`; a bed shows one half [W].

## Sources
- https://minecraft.wiki/w/Display
- https://minecraft.wiki/w/Entity_format/display_entity
- https://minecraft.wiki/w/Mannequin
- https://minecraft.wiki/w/Template:Components_profile
- https://minecraft.wiki/w/Armor_Stand
- https://minecraft.wiki/w/Commands/teleport , /rotate , /data , /item , /ride , /swing , /tick
- https://minecraft.wiki/w/Game_rule
- https://minecraft.wiki/w/Java_Edition_1.21.5 , 1.21.9 , 1.21.11 , 26.1 , 26.2 , 26.3 , 26.4 , 26.4.1
