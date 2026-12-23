"""3b. Mobs with their AI on walk by themselves: a jobless villager to a work block; a wandering trader to a given spot.
   One tick per picture."""
from common import *
vil = f'summon villager {X-3.5} {G} 0.5 {{Rotation:[-90f,0f],Tags:["fig_v"],VillagerData:{{profession:"minecraft:none",level:1,type:"minecraft:plains"}}}}'
tra = f'summon wandering_trader {X-3.5} {G} 4.5 {{Rotation:[-90f,0f],Tags:["fig_t"],DespawnDelay:0,wander_target:[I;{X+3},{G},4]}}'
cam = mc_film.look((X - .5, G + 2.6, -7.5), (X - .5, G + .8, 2))
fr = setup([]) + [{"cam": cam, "fov": 70, "settle": 20}, {"cmd": ["tick freeze"], "settle": 5},
      {"cmd": [vil, tra, f"setblock {X+3} {G} 0 lectern[facing=west]", "tick step 2"], "settle": 6}]
for i in range(130):
    c = [f"execute as @e[tag=fig_v] run data get entity @s Pos", f"execute as @e[tag=fig_t] run data get entity @s Pos"] if i % 40 == 0 else []
    fr.append({"cmd": c + ["tick step 1"], "settle": 4, "file": f"f{i+1:05d}.png"})
fr.append(END)
shoot("t3_villager", fr, picks=[1, 14, 28, 42, 56, 70, 100, 130])
