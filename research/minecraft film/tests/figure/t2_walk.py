"""2. The figure walks in, slows, turns to a chest and stops. The same scene in three ways of running the clock.
   python t2_walk.py live   : clock runs, settle 2          (teleport per picture)
   python t2_walk.py live4  : clock runs, settle 4
   python t2_walk.py step   : clock frozen, exactly one game tick per picture (`tick step 1`)
   python t2_walk.py step4  : the same, but settle 4: the tick has time to arrive before the picture"""
from common import *
way = sys.argv[1]
man = (f'summon mannequin {X-4} {G} 0.5 {{Rotation:[-90f,0f],Tags:["fig_w"],hide_description:1b,'
       f'profile:{{texture:"entity/player/wide/steve",model:"wide"}},equipment:{{mainhand:{{id:"minecraft:iron_pickaxe"}}}}}}')
chest = f"setblock {X+2} {G} 2 chest[facing=north]"
cam = mc_film.look((X - .5, G + 2.2, -6.5), (X - .5, G + 1, .5))
fr = setup([man, chest]) + [{"cam": cam, "fov": 60, "settle": 20}]
if way.startswith("step"):
    fr.append({"cmd": ["tick freeze"], "settle": 5})
N, V = 75, 4.317 / 30                       # a player walks 4.317 blocks a second
x, k = X - 4.0, 0
for i in range(N):
    v = V if i < 36 else V * max(0, 1 - (i - 36) / 8)      # slows down in 8 pictures
    x += v
    t = min(1, max(0, (i - 40) / 12)); t = t * t * (3 - 2 * t)      # turns in 12 pictures, soft start and end
    yaw, pitch = -90 + 50 * t, 25 * t                    # from east to south-east, looking down at the chest
    cmd = [f"tp @e[tag=fig_w,limit=1] {x:.4f} {G} 0.5 {yaw:.2f} {pitch:.2f}"]
    if way.startswith("step"):
        cmd.append("tick step 1")
    fr.append({"cmd": cmd, "settle": 4 if way.endswith("4") else 2, "file": f"f{i+1:05d}.png"})
fr.append(END)
shoot("t2_walk_" + way, fr, picks=[1, 8, 14, 20, 26, 34, 44, 50, 75])
