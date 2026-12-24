"""Instead of a crafting screen: the camera leans over a real table, the items lie on its grid, rise, join, the result pops out."""
import sys; sys.path.insert(0, "research/minecraft film/tests/items")
from lib import *
T = (CX, -59, .5)                                   # the middle of the table's top
g = .22
flat = quat((1, 0, 0), 90)                          # lies on its back, seen from above (the item has yaw 180)
put = {0: "diamond", 1: "diamond", 2: "diamond", 4: "stick", 7: "stick"}
at = {k: (CX + (k % 3 - 1) * g, -58.985, .5 + (k // 3 - 1) * g) for k in put}
c = [f"setblock {MX} -60 0 crafting_table", f"setblock {MX-2} -60 -1 chest[facing=south]", f"setblock {MX+2} -60 -1 furnace[facing=south]"]
c += [item(f"k{k}", it, at[k], 0, rot=flat) for k, it in put.items()] + [item("res", "diamond_pickaxe", (CX, -58.3, .5), 0)]
A, B, C = (CX, -56.6, 4.2), (CX, -57.35, 1.45), (CX, -57.7, 3.1)
def cam(i):
    if i < 90:
        t = ease(i / 30)
        return mc_film.look(mix(A, B, t), mix((CX, -59.3, .5), T, t))
    t = ease((i - 90) / 30)
    return mc_film.look(mix(B, C, t), mix(T, (CX, -58.6, .5), t))
fr = start(c, cam(0), wall="spruce_planks", floor="oak_planks")
hub = (CX, -58.3, .5)
for i in range(170):
    cmd = []
    for n, k in enumerate(put):
        a = 32 + n * 8
        if a <= i <= a + 9:
            t = ease((i - a) / 9)
            cmd += [merge(f"k{k}", tr(.2 * min(1, 3 * t), rot=flat)), tp(f"k{k}", (at[k][0], at[k][1] + .5 * (1 - t), at[k][2]))]
        if 92 <= i <= 122:
            t = ease((i - 92) / 30)
            ang = t * 2 * math.pi
            dx, dz = at[k][0] - CX, at[k][2] - .5
            r = 1 + 1.2 * math.sin(math.pi * t) - t
            p = (CX + r * (dx * math.cos(ang) - dz * math.sin(ang)), at[k][1] + (hub[1] - at[k][1]) * t, .5 + r * (dx * math.sin(ang) + dz * math.cos(ang)))
            cmd += [tp(f"k{k}", p), merge(f"k{k}", tr(.2 if i < 122 else 0, rot=quat((1, 0, 0), 90 * (1 - t))))]
    if i == 121:
        cmd += [f"particle flash{{color:[1.0,1.0,1.0,1.0]}} {CX} -58.3 0.5 0 0 0 0 1 force",
                f"particle end_rod {CX} -58.3 0.5 0.1 0.1 0.1 0.05 20 force"]
    if 119 <= i:
        cmd.append(merge("res", tr(.9 * pop((i - 119) / 12), rot=quat((0, 1, 0), 360 * ease((i - 122) / 40)))))
    fr.append({"cmd": cmd, "cam": cam(i), "settle": 2, "file": "x"})
shoot("5 crafting table", fr, [1, 20, 45, 75, 100, 112, 121, 128, 168])
