"""First look at the parts: the figure's poses, boat, shield, axe, cake, button, measure."""
from kit import *
def draw(S, k, n):
    x, z = 1000.5, 500.5
    if k in (0, 1):
        S.man("a", (x - 1.5, G, z), 180 + 30)
        S.man("b", (x, G, z), 180, aR=(90, 0), aL=(-30, 5), lL=(30, 0), lR=(-30, 0), head=(20, 15))
        S.man("c", (x + 1.5, G, z), 180, crouch=1, aR=(60, 0), slab="oak_slab")
        S.man("d", (x + .2, G - .1 , z + 2.5), 150, lL=(90, 8), lR=(90, 8), body="white_wool", limb="white_wool")
    elif k == 2:
        S.boat("b", (x - 1.6, G, z), 200, 1); S.boat("c", (x + 1.4, G, z + 1), 215, 1.98); S.man("a", (x - .2, G, z - 1), 180)
    elif k == 3:
        S.item("s", "shield", (x - 1, G + 2, z), 1, I); S.item("s2", "shield", (x + 1, G + 2, z), 1, Ry(180))
        S.box("m1", "gold_block", (x - 1, G + 2, z), .1); S.box("m2", "gold_block", (x + 1, G + 2, z), .1); S.box("m3", "red_concrete", (x - 1, G + 2.6875, z), (1, .02, .02))
        S.item("x", "stone_axe", (x, G + .8, z), 1, I); S.item("x2", "stone_axe", (x + 1.2, G + .6, z), 1, Ry(180))
    elif k == 4:
        S.box("c", "cake", (x - 1.3, G + .5, z), 1); S.box("c2", "cake", (x + .7, G + 1, z), 2); S.man("a", (x - .5, G, z + .3), 180)
        S.measure("m", (x + .7 - .875, G + 1.15, z - .95), (x + .7 + .875, G + 1.15, z - .95), "1.75 m", 1, 1)
        S.box("bt", "oak_button[face=wall,facing=north]", (x - 1.3, G + 2, z), 1); S.box("bt2", "oak_button[face=wall,facing=north]", (x + 1, G + 3, z), 4.4)
cam = lambda k, n: ((1000.5, G + 2.2, 494.5), (1000.5, G + 1.2, 500.5))
fr = job(1, 1, 5, (1000.5, G + 1, 500.5), draw, cam, fov=55)
send("try1", fr, LOOK); grid([LOOK + f"/f{i:05d}.png" for i in range(1, 6)], "try1.png", 5, 480)
