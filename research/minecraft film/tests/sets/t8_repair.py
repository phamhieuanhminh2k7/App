from common import *
f = [warm(X, Z)] + build(env("noon") + clear(X, Z)) + [{"settle": 40}]
n = 0; cut = []
def view(cmds, c, a, wait=40, fov=65):
    global n; n += 1; f.extend(build(cmds)); f.append(still(c, a, n, fov, wait)); return n
# A the village square of ready houses
v = [view(village(X, Z), (X - 1, G + 2, Z - 27), (X, G + 3, Z + 8), 40, 70)]
v.append(view([], (X - 24, G + 26, Z - 34), (X, G, Z + 2)))
v.append(view(["time set 18000"], (X + 7, G + 2, Z - 12), (X - 6, G + 3, Z + 10), 10, 70))
# B the game's own joining, begun from a street
v.append(view(["time set 6000"] + clear(X, Z) + [f"place jigsaw village/plains/streets street 2 {X} {G} {Z}"], (X - 34, G + 34, Z - 44), (X, G, Z)))
v.append(view(clear(X, Z) + [f"place jigsaw village/plains/town_centers bottom 3 {X} {G} {Z}"], (X - 34, G + 34, Z - 44), (X, G, Z)))
# C igloo and swamp hut, framed; the ready stands start at the chunk's corner, 4992
v.append(view(clear(X, Z) + [f"place structure igloo {X} {G} {Z}"], (X - 16, G + 9, Z - 14), (X - 4, G + 1, Z + 4)))
v.append(view(clear(X, Z) + [f"place structure swamp_hut {X} {G} {Z}"], (X - 18, G + 9, Z - 14), (X - 4, G + 3, Z + 4)))
# D the room again with an empty view behind the window; closed, at noon and at midnight
RX, RZ = X, Z
eye, far = (RX - 2.5, G + 1.9, RZ + 1.3), (RX + 1.8, G + 1.0, RZ + 6)
r = []
for t in ("6000", "18000"):
    for light in ("none", "torch", "lantern"):
        r.append(view([f"time set {t}"] + box(X-8, G, Z-13, X+8, G+10, Z+12, "air", "strict") + room(RX, RZ, front=True, light=light)
                      + ([f"setblock {RX - 3} {G} {RZ + 4} furnace[facing=east,lit=false]"]), eye, far, 30, 80))
r.append(view(room(RX, RZ, front=True, light="none") + [f"setblock {RX - 3} {G} {RZ + 4} furnace[facing=east,lit=false]", "effect give @a night_vision infinite 0 true"], eye, far, 30, 80))
r.append(view(["effect clear @a"], eye, far, 30, 80))
r.append(view([f"setblock {RX} {G + 3} {RZ + 2} light[level=15]"], eye, far, 30, 80))
# E how soon a big new set is really drawn, and a changed biome
f += build(["time set 6000"] + clear(X, Z))
cam, at = (X - 1.5, G + 1.4, Z - 13), (X + 0.5, G + 4, Z + 10)
f.append({"cam": look(cam, at), "fov": 65, "settle": 40})
d = []; t = 0; cmds = outdoor(X, Z)
for w in (2, 5, 10, 20, 40, 100):
    n += 1; d.append((n, w)); f.append({"cmd": cmds if not t else [], "cam": look(cam, at), "settle": w - t, "file": pic(n)}); t = w
b = []; t = 0
for w in (2, 5, 10, 20, 40, 100):
    n += 1; b.append((n, w)); f.append({"cmd": biome(X, Z, 59, "the_end") if not t else [], "cam": look(cam, at), "settle": w - t, "file": pic(n)}); t = w
# F keep and clone, seen from above
k = [view(biome(X, Z, 59, "plains") + keep(X - 24, G - 1, Z - 10, X + 23, G + 24, Z + 37, "sets_stage")
          + [f"clone {X-6} {G-1} {Z+8} {X+6} {G+9} {Z+16} {X-26} {G-1} {Z-16}"], (X + 6, G + 26, Z - 40), (X - 8, G, Z + 2), 40)]
f += build(clear(X, Z))
out, lines = shoot("repair", f)
from PIL import Image, ImageChops
import statistics
def diff(p, q):
    o = lambda i: Image.open(out + "\\" + pic(i)).convert("L").crop((0, 560, 720, 1280)).resize((180, 180))   # ground and house, no clouds
    return round(statistics.mean(ImageChops.difference(o(p), o(q)).tobytes()), 2)
for i, w in d: print("new stage", w, "ticks, differs from the last by", diff(i, d[-1][0]))
for i, w in b: print("new biome", w, "ticks, differs from the last by", diff(i, b[-1][0]))
for name, p in (("village", v), ("room light", r), ("stage drawn", [i for i, _ in d]), ("biome drawn", [i for i, _ in b]), ("clone", k)):
    mc_film.sheet(out, HERE + name + " sheet.png", p, 280)
print([l[11:] for l in lines if re.search("nvalid|ailed|nknown|not loaded|xpected|HERE", l)][:10])
