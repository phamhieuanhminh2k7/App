"""Five ways to give him a slab for a head: stills. Order in the picture, left to right (he faces north, so east is left)."""
import sys; sys.path.insert(0, "research/minecraft film/tests/skin")
from figure import *
import math
places = [X + 4.5 - 2 * i for i in range(5)]
def five(yaw, pitch):
    F = [Fig("skin_a", (places[0], G, .5), yaw, pitch, skin="film:entity/half_slab_drawn", head=None),
         Fig("skin_b", (places[1], G, .5), yaw, pitch, skin="film:entity/half_slab_cut", head=None),
         Fig("skin_c", (places[2], G, .5), yaw, pitch, head="smooth_stone_slab"),
         Fig("skin_d", (places[3], G, .5), yaw, pitch, head=None),
         Fig("skin_e", (places[4], G, .5), yaw, pitch)]
    return F
F = five(180, 0)
s = .586                                        # 10 skin pixels in blocks
disp = (f"summon block_display {places[3]:.3f} {G + 1.406:.3f} 0.500 {{Tags:[\"skin_slab\"],Rotation:[180f,0f],block_state:{{id:\"minecraft:smooth_stone_slab\"}},"
        f"transformation:{{translation:[{-s/2}f,0f,{-s/2}f],scale:[{s}f,{s}f,{s}f],left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f]}}}}")
pics = []
def all_to(yaw, pitch): return sum([f.at(*f.pos, yaw, pitch) for f in F], []) + [f"tp @e[tag=skin_slab,limit=1] {places[3]:.3f} {G+1.406:.3f} 0.5 {yaw} {pitch}"]
row = cam((X + .5, G + 1.8, -8.5), (X + .5, G + 1, .5))
for yaw, pitch in ((180, 0), (150, 25), (150, -25)):
    pics += [{"cmd": all_to(yaw, pitch), "cam": row, "fov": 50}] * 15
for x in places: pics.append({"cam": cam((x + .5, G + 1.9, -1.9), (x, G + 1.35, .5)), "fov": 50})
for x in places: pics.append({"cmd": all_to(180, 0), "cam": cam((x + .9, G + 2.6, -1.4), (x, G + 1.35, .5)), "fov": 50})
if __name__ == "__main__":
    shoot("t1_heads", sum([f.summon() for f in F], []) + [disp], pics, [15, 30, 45] + list(range(46, 56)), clip=False)
