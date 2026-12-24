"""3. The figure does things: swings a pickaxe at a block that breaks, looks round, crouches, changes what it holds.
   The clock is frozen and moves one tick per picture, so a swing of 9 ticks is 9 pictures (0.3 s at 30 a second)."""
from common import *
M = "@e[tag=fig_m,limit=1]"
man = (f'summon mannequin {X+.5} {G} 0.5 {{Rotation:[-60f,20f],Tags:["fig_m"],hide_description:1b,'
       f'profile:{{texture:"entity/player/wide/steve",model:"wide"}},equipment:{{mainhand:{{id:"minecraft:diamond_pickaxe"}}}}}}')
cam = mc_film.look((X + .6, G + 1.9, 4.6), (X + 1.2, G + .95, .8))          # from his right side: the tool hand is seen
fr = setup([man, f"setblock {X+2} {G+1} 1 diamond_ore", f"setblock {X+2} {G} 1 stone"]) + [
    {"cam": cam, "fov": 60, "settle": 20}, {"cmd": ["tick freeze"], "settle": 5}]
N = 150
for i in range(N):
    c = []
    if i in (10, 20, 30, 40):
        c.append(f"swing {M} mainhand whack 9t")
    if 10 <= i < 46 and i % 4 == 0:
        c.append(f"particle block{{block_state:\"minecraft:diamond_ore\"}} {X+1.95} {G+1.5} 1.5 0.05 0.2 0.2 0 4 force")
    if i == 46:
        c += [f"setblock {X+2} {G+1} 1 air", f"item replace entity {M} weapon.mainhand with diamond"]
    if 50 <= i < 80:                                    # the head goes up to the camera, then back
        t = min(1, (i - 50) / 14); t = t * t * (3 - 2 * t)
        c.append(f"rotate {M} {-60 + 65 * t:.2f} {20 - 20 * t:.2f}")
    if i == 85:
        c.append(f"data merge entity {M} {{pose:\"crouching\"}}")
    if i == 100:
        c.append(f"data merge entity {M} {{pose:\"standing\"}}")
    if i == 112:
        c.append(f"swing {M} offhand whack 14t")
    if i == 130:
        c.append(f"data merge entity {M} {{pose:\"sleeping\"}}")
    if i == 140:
        c.append(f"data merge entity {M} {{pose:\"swimming\"}}")
    fr.append({"cmd": c + ["tick step 1"], "settle": 4, "file": f"f{i+1:05d}.png"})
fr.append(END)
shoot("t3_do", fr, picks=[5, 14, 17, 34, 49, 58, 75, 95, 110, 119, 138, 149])
