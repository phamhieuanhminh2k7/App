"""1. Which figure can stand in the scene: mannequins (poses, skins, items), armor stand, villager, zombie."""
from common import *
S = "Rotation:[180f,0f]"
row = [
 f'summon mannequin {X-4}.5 {G} 0.5 {{{S},Tags:["fig_a"],immovable:1b,hide_description:1b,profile:{{texture:"entity/player/wide/steve",model:"wide"}}}}',
 f'summon mannequin {X-2}.5 {G} 0.5 {{{S},Tags:["fig_b"],immovable:1b,hide_description:1b,pose:"crouching",profile:{{texture:"entity/player/slim/alex",model:"slim"}},equipment:{{mainhand:{{id:"minecraft:diamond_pickaxe"}}}}}}',
 f'summon mannequin {X}.5 {G} 0.5 {{{S},Tags:["fig_c"],immovable:1b,hide_description:1b,profile:{{texture:"entity/player/wide/zuri",model:"wide"}},equipment:{{mainhand:{{id:"minecraft:torch"}},head:{{id:"minecraft:golden_helmet"}},chest:{{id:"minecraft:iron_chestplate"}}}}}}',
 f'summon armor_stand {X+2}.5 {G} 0.5 {{{S},Tags:["fig_d"],ShowArms:1b,NoBasePlate:1b,Pose:{{RightArm:[-90f,0f,0f],LeftArm:[-20f,0f,-30f],Head:[15f,20f,0f]}},equipment:{{mainhand:{{id:"minecraft:iron_sword"}},chest:{{id:"minecraft:leather_chestplate"}},head:{{id:"minecraft:player_head"}}}}}}',
 f'summon villager {X+4}.5 {G} 0.5 {{{S},Tags:["fig_e"],NoAI:1b,Silent:1b,VillagerData:{{profession:"minecraft:farmer",level:2,type:"minecraft:plains"}}}}',
]
cam = mc_film.look((X + .5, G + 2.2, -8), (X + .5, G + 1, .5))
fr = setup(row) + [{"cam": cam, "fov": 60, "settle": 2, "file": "f00001.png"}]
for i, x in enumerate((-4, -2, 0, 2, 4)):
    fr.append({"cam": mc_film.look((X + x + .5 - .8, G + 1.7, -2.6), (X + x + .5, G + 1.05, .5)), "fov": 50, "settle": 6, "file": f"f{i+2:05d}.png"})
# sleeping, swimming, gliding poses
for i, p in enumerate(("swimming", "fall_flying", "sleeping")):
    fr.append({"cmd": [f'data merge entity @e[tag=fig_a,limit=1] {{pose:"{p}"}}'], "cam": mc_film.look((X - 6.5, G + 2.5, -3.5), (X - 3.5, G + .6, .5)), "settle": 12, "file": f"f{i+7:05d}.png"})
fr.append(END)
shoot("t1_stand", fr, picks=list(range(1, 10)), fps=1)          # stills, one a second
