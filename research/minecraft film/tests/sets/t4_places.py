from common import *
cam, at = (X - 1.5, G + 1.4, Z - 13), (X + 0.5, G + 4, Z + 10)
f = [warm(X, Z)] + build(env("noon")) + [{"settle": 100}]
n = 0
def view(cmds, wait=100, c=cam, a=at, fov=65):
    global n; n += 1
    f.extend(build(cmds)); f.append(still(c, a, n, fov, wait))
for b in ("snowy_plains", "desert", "cherry_grove", "swamp", "badlands", "pale_garden", "nether_wastes", "crimson_forest", "the_end"):
    view(biome(X, Z, 59, b))
n1 = n
view(biome(X, Z, 59, "snowy_plains") + ["weather rain"], 200)                       # does it snow?
view(["weather clear"] + biome(X, Z, 59, "plains"), 200)
out, lines = shoot("biomes", f)
mc_film.sheet(out, HERE + "biomes sheet.png", range(1, n1 + 1), 240)
mc_film.sheet(out, HERE + "biome snowfall sheet.png", [n1 + 1, n1 + 2])
